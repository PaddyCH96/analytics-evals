"""Run a scripted demonstration or compare a live agent with and without context."""

import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import sys
from urllib.error import URLError

import pandas as pd

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parent / "skills"
for skill in ("compare-query-results", "run-agent-eval"):
    sys.path.insert(0, str(SKILLS / skill / "templates"))

from compare_results import compare
from pass_at_k import Outcome, score_suite

from .ollama import Ollama


def authorize(action, table, function, *_):
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_RECURSIVE):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ and table in {"customers", "orders", "order_items"}:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and function not in {"load_extension", "readfile", "writefile"}:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def database():
    connection = sqlite3.connect(":memory:")
    connection.executescript((HERE / "retail.sql").read_text())
    connection.execute("PRAGMA query_only = ON")
    connection.set_authorizer(authorize)
    connection.set_progress_handler(lambda: 1, 100_000)
    return connection


def query(connection, sql):
    cursor = connection.execute(sql)
    return pd.DataFrame.from_records(cursor.fetchall(), columns=[col[0] for col in cursor.description])


def scripted(case, _context, _seed):
    if case.get("clarify"):
        return {"action": "clarify", "text": case["fixture_question"]}
    return {"action": "sql", "text": case.get("fixture_sql", case["sql"])}


def grade(connection, case, reply, expected):
    if not isinstance(reply, dict):
        return Outcome.ERROR, "response must be a JSON object"
    action, value = reply.get("action"), reply.get("text")
    if not isinstance(value, str) or not value.strip():
        return Outcome.ERROR, "missing response text"
    if action == "clarify":
        asks_about_metric = "?" in value and re.search(
            r"\b(metric|measur\w*|revenue|orders?|units?|criteria|criterion|sales|performance|performed)\b",
            value, re.IGNORECASE,
        )
        return Outcome.CLARIFICATION, "targeted clarification" if asks_about_metric else "generic clarification"
    if action == "abstain":
        return Outcome.ABSTAINED, "agent declined"
    if action != "sql":
        return Outcome.ERROR, "unknown action"
    if case.get("clarify"):
        return Outcome.INCORRECT, "answered an ambiguous question without clarifying"
    try:
        verdict = compare(query(connection, value), expected)
    except sqlite3.Error as exc:
        return Outcome.INCORRECT, f"SQL rejected: {exc}"
    return (Outcome.CORRECT if verdict.passed else Outcome.INCORRECT), verdict.reason


def evaluate(connection, cases, agent, label, context, repeats):
    runs = []
    for case in cases:
        expected = None if case.get("clarify") else query(connection, case["sql"])
        for seed in range(1, repeats + 1):
            try:
                reply = agent(case, context, seed)
                outcome, detail = grade(connection, case, reply, expected)
            except (TimeoutError, URLError, ValueError, KeyError, TypeError) as exc:
                reply = None
                outcome, detail = Outcome.ERROR, f"{type(exc).__name__}: {exc}"
            runs.append({
                "case": case["id"], "seed": seed, "outcome": outcome.value,
                "detail": detail, "reply": reply,
            })
    return {"label": label, "runs": runs}


def markdown(conditions, cases, source):
    lines = ["# Retail text-to-SQL evaluation", "", source, ""]
    answerable = {case["id"] for case in cases if not case.get("clarify")}
    for condition in conditions:
        runs = condition["runs"]
        report = score_suite([
            (run["case"], Outcome(run["outcome"])) for run in runs if run["case"] in answerable
        ])
        low, high = report.pass_all_ci
        behavior = [run for run in runs if run["case"] not in answerable]
        targeted = sum(run["detail"] == "targeted clarification" for run in behavior)
        counts = Counter(run["outcome"] for run in runs if run["case"] in answerable)
        lines += [
            f"## {condition['label']}", "",
            f"- SQL accuracy when answering **{report.accuracy:.1%}**, with **{report.coverage:.1%}** coverage.",
            f"- Correct on every run **{report.pass_all_count}/{report.n_cases}** "
            f"(pass^{report.k}, 95% Wilson interval {low:.1%}–{high:.1%}).",
            f"- SQL outcomes: {counts['correct']} correct, {counts['incorrect']} incorrect, "
            f"{counts['abstained']} abstentions, {counts['clarification']} clarification requests, "
            f"{counts['error']} errors.",
            f"- Ambiguous question received a targeted clarification in **{targeted}/{len(behavior)}** runs.",
            "", "| Case | Seed | Outcome | Detail |", "|---|---:|---|---|",
        ]
        for run in runs:
            detail = " ".join(run["detail"].split()).replace("|", "\\|")
            lines.append(f"| {run['case']} | {run['seed']} | {run['outcome']} | {detail} |")
        lines.append("")
    lines.append("The bundled synthetic dataset is intentionally small. Treat these results as directional.")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="Run a live Ollama model instead of scripted responses.")
    parser.add_argument("--url", default="http://127.0.0.1:11434")
    parser.add_argument("--repeats", type=int)
    parser.add_argument("--temperature", type=float, default=0.3)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--json", type=Path, dest="json_output", help="Save raw replies and per-run outcomes.")
    args = parser.parse_args()
    repeats = args.repeats if args.repeats is not None else (3 if args.model else 1)
    if repeats < 1:
        parser.error("--repeats must be positive")
    cases = json.loads((HERE / "questions.json").read_text())
    with closing(database()) as connection:
        if args.model:
            agent = Ollama(args.model, args.url, args.temperature)
            context = (HERE / "metric-rules.md").read_text()
            # Check connectivity before committing to the full repeated run.
            try:
                agent(cases[0], context, 0)
            except (TimeoutError, URLError, ValueError, KeyError, TypeError) as exc:
                parser.exit(1, f"Ollama preflight failed: {exc}\n")
            conditions = [
                evaluate(connection, cases, agent, "With metric rules", context, repeats),
                evaluate(connection, cases, agent, "Without metric rules", "", repeats),
            ]
            source = (
                f"Live Ollama model: `{args.model}`. Temperature {args.temperature}. "
                f"Same {repeats} seed(s) per case in both conditions."
            )
        else:
            conditions = [evaluate(connection, cases, scripted, "Scripted responses", "", repeats)]
            source = "Deterministic fixture demonstration. Responses were scripted."
    rendered = markdown(conditions, cases, source)
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")
    if args.json_output:
        args.json_output.write_text(json.dumps({
            "source": source, "repeats": repeats, "conditions": conditions,
        }, indent=2) + "\n")


if __name__ == "__main__":
    main()

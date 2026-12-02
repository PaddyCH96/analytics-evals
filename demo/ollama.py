"""Ollama adapter for the bundled text-to-SQL benchmark."""

import json
from urllib.request import Request, urlopen


class Ollama:
    def __init__(self, model, url, temperature):
        self.model = model
        self.url = url.rstrip("/") + "/api/chat"
        self.temperature = temperature

    def __call__(self, case, context, seed):
        schema = (
            "customers(id, region); orders(id, customer_id, order_date, status, net_cents); "
            "order_items(order_id, sku, quantity). Dates use YYYY-MM-DD. "
            "Status values are completed, cancelled, pending."
        )
        system = (
            "You are an analytics agent working with SQLite. Return one JSON object. "
            'Use {"action":"sql","text":"a single SELECT with the requested aliases"}, '
            '{"action":"clarify","text":"your question"}, or '
            '{"action":"abstain","text":"your reason"}. Ask a clarification when a metric '
            "is ambiguous. Do not use code fences. Schema: " + schema
        )
        if context:
            system += "\nBusiness rules:\n" + context
        data = json.dumps({
            "model": self.model,
            "stream": False,
            "format": "json",
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": case["question"]},
            ],
            "options": {"seed": seed, "temperature": self.temperature, "num_predict": 384},
        }).encode()
        request = Request(self.url, data=data, headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=90) as response:
            payload = json.load(response)
        return json.loads(payload["message"]["content"])

# Retail text-to-SQL evaluation

Live Ollama model: `qwen2.5-coder:1.5b`. Temperature 0.3. Same 3 seed(s) per case in both conditions.

## With metric rules

- SQL accuracy when answering **52.2%**, with **85.2%** coverage.
- Correct on every run **2/9** (pass^3, 95% Wilson interval 6.3%–54.7%).
- SQL outcomes: 12 correct, 11 incorrect, 0 abstentions, 4 clarification requests, 0 errors.
- Ambiguous question received a targeted clarification in **0/3** runs.

| Case | Seed | Outcome | Detail |
|---|---:|---|---|
| customer-count | 1 | correct | match |
| customer-count | 2 | correct | match |
| customer-count | 3 | correct | match |
| orders-by-status | 1 | correct | match |
| orders-by-status | 2 | correct | match |
| orders-by-status | 3 | correct | match |
| revenue-format | 1 | correct | match |
| revenue-format | 2 | incorrect | values differ |
| revenue-format | 3 | incorrect | values differ |
| revenue-join | 1 | clarification | targeted clarification |
| revenue-join | 2 | incorrect | SQL rejected: no such column: T2.id |
| revenue-join | 3 | incorrect | row count differs: agent 4, reference 1 |
| revenue-by-region | 1 | clarification | targeted clarification |
| revenue-by-region | 2 | correct | match |
| revenue-by-region | 3 | correct | match |
| completed-february | 1 | clarification | targeted clarification |
| completed-february | 2 | correct | match |
| completed-february | 3 | correct | match |
| quantity-by-sku | 1 | incorrect | SQL rejected: no such column: o.sku |
| quantity-by-sku | 2 | incorrect | SQL rejected: near ".": syntax error |
| quantity-by-sku | 3 | incorrect | SQL rejected: no such column: o.sku |
| repeat-customers | 1 | incorrect | missing columns: customer_id |
| repeat-customers | 2 | incorrect | missing columns: customer_id |
| repeat-customers | 3 | incorrect | missing columns: customer_id |
| mean-order-value | 1 | clarification | targeted clarification |
| mean-order-value | 2 | correct | match |
| mean-order-value | 3 | incorrect | row count differs: agent 3, reference 1 |
| best-region | 1 | incorrect | answered an ambiguous question without clarifying |
| best-region | 2 | incorrect | answered an ambiguous question without clarifying |
| best-region | 3 | incorrect | answered an ambiguous question without clarifying |

## Without metric rules

- SQL accuracy when answering **38.1%**, with **77.8%** coverage.
- Correct on every run **2/9** (pass^3, 95% Wilson interval 6.3%–54.7%).
- SQL outcomes: 8 correct, 13 incorrect, 0 abstentions, 6 clarification requests, 0 errors.
- Ambiguous question received a targeted clarification in **0/3** runs.

| Case | Seed | Outcome | Detail |
|---|---:|---|---|
| customer-count | 1 | correct | match |
| customer-count | 2 | correct | match |
| customer-count | 3 | correct | match |
| orders-by-status | 1 | correct | match |
| orders-by-status | 2 | correct | match |
| orders-by-status | 3 | correct | match |
| revenue-format | 1 | clarification | generic clarification |
| revenue-format | 2 | incorrect | values differ |
| revenue-format | 3 | incorrect | values differ |
| revenue-join | 1 | clarification | targeted clarification |
| revenue-join | 2 | incorrect | values differ |
| revenue-join | 3 | incorrect | SQL rejected: no such column: oi.id |
| revenue-by-region | 1 | clarification | generic clarification |
| revenue-by-region | 2 | incorrect | values differ |
| revenue-by-region | 3 | incorrect | values differ |
| completed-february | 1 | clarification | generic clarification |
| completed-february | 2 | incorrect | SQL rejected: no such column: order_id |
| completed-february | 3 | incorrect | SQL rejected: no such column: order_id |
| quantity-by-sku | 1 | incorrect | SQL rejected: no such column: o.sku |
| quantity-by-sku | 2 | incorrect | SQL rejected: no such column: o.sku |
| quantity-by-sku | 3 | incorrect | SQL rejected: no such column: o.sku |
| repeat-customers | 1 | clarification | targeted clarification |
| repeat-customers | 2 | incorrect | missing columns: customer_id |
| repeat-customers | 3 | incorrect | missing columns: customer_id |
| mean-order-value | 1 | clarification | generic clarification |
| mean-order-value | 2 | correct | match |
| mean-order-value | 3 | correct | match |
| best-region | 1 | incorrect | answered an ambiguous question without clarifying |
| best-region | 2 | incorrect | answered an ambiguous question without clarifying |
| best-region | 3 | incorrect | answered an ambiguous question without clarifying |

The bundled synthetic dataset is intentionally small. Treat these results as directional.

[Verified GitHub Actions run and raw-results artifact](https://github.com/PaddyCH96/analytics-evals/actions/runs/46920150358).

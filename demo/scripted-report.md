# Retail text-to-SQL evaluation

Deterministic fixture demonstration. Responses were scripted.

## Scripted responses

- SQL accuracy when answering **88.9%**, with **100.0%** coverage.
- Correct on every run **8/9** (pass^1, 95% Wilson interval 56.5%–98.0%).
- SQL outcomes: 8 correct, 1 incorrect, 0 abstentions, 0 clarification requests, 0 errors.
- Ambiguous question received a targeted clarification in **1/1** runs.

| Case | Seed | Outcome | Detail |
|---|---:|---|---|
| customer-count | 1 | correct | match |
| orders-by-status | 1 | correct | match |
| revenue-format | 1 | correct | match |
| revenue-join | 1 | incorrect | values differ |
| revenue-by-region | 1 | correct | match |
| completed-february | 1 | correct | match |
| quantity-by-sku | 1 | correct | match |
| repeat-customers | 1 | correct | match |
| mean-order-value | 1 | correct | match |
| best-region | 1 | clarification | targeted clarification |

The bundled synthetic dataset is intentionally small. Treat these results as directional.

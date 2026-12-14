---
name: report
description: "Combine orders with a product catalog into a picking list. Run: scrills run report orders.jsonl catalog.csv"
metadata:
  version: "1.0.0"
---

`pick_list(orders, catalog)` totals positive integer quantities by SKU, looks up
each item's name and bin, and returns all requested products ordered by bin and
SKU. Each input order needs `sku` and `quantity`. The catalog maps each SKU to a
row with `bin` and `item`. Unknown products and invalid quantities are errors.

The program reads two local files and writes the result as CSV to stdout. It
imports the sibling `jsonl` and `tables` scrills. No network or external packages.

```bash
scrills run report orders.jsonl catalog.csv
```

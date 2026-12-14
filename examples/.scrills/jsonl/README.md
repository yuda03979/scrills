---
name: jsonl
description: Stream JSON objects from a UTF-8 JSON Lines file with line-numbered errors.
metadata:
  version: "1.0.0"
---

`records(path)` yields one dictionary per nonblank line. Iteration reads the file
to the end unless the caller stops early. A malformed line or a non-object value
raises `ValueError` with the path and line number. No writes or external dependencies.

```python
from scrills import jsonl
for order in jsonl.records("orders.jsonl"):
    print(order["sku"])
```

---
name: tables
description: Index a CSV by a unique column, or write rows as CSV to a text stream.
metadata:
  version: "1.0.0"
---

`index(path, key)` reads a complete UTF-8 CSV with a header into a dictionary of
rows keyed by the chosen column. Values stay strings. Missing columns, incomplete
rows, and empty or duplicate keys are errors. The table must fit in memory.

`write(rows, columns, stream)` writes the header and every supplied row to an open
text stream. No external dependencies or persistent state.

```python
from scrills import tables
catalog = tables.index("catalog.csv", "sku")
print(catalog["P1"]["item"])
```

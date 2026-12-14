# A picking list from two files

Run these commands **from this directory**. The three scrills live in
[`.scrills/`](.scrills/) and are discoverable here without being installed in
your user library. They use only the Python standard library.

```bash
scrills list
scrills read jsonl
scrills read tables
scrills read report
scrills run report orders.jsonl catalog.csv
```

```csv
bin,sku,item,quantity
A1,R3,Ruler,1
A2,P1,Pencil,4
B1,N2,Notebook,5
```

Two orders for notebooks become one line. Products appear in shelf order rather
than order of purchase. For just the rush orders, reuse the same functions:

```bash
scrills py <<'PY'
from scrills import jsonl, report, tables
catalog = tables.index("catalog.csv", "sku")
rush = (row for row in jsonl.records("orders.jsonl") if row["rush"])
for row in report.pick_list(rush, catalog):
    print(row["item"], row["quantity"])
PY
```

```text
Ruler 1
Notebook 2
```

You can reuse `jsonl` or `tables` alone. `report` imports both, so keep all three
together if you copy the example to another project. The input paths are relative
to your working directory, not to the Python source.

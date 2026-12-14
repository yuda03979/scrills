# Scrills: Composable Python Capabilities for AI Agents

**Yuda Mandelbaum** · Technical note · December 2026

## 1. Reusing a capability without fixing every query in advance

**Abstract.** A coding agent can read instructions, run a program, or write a short
piece of code. The results of those activities often have different lifetimes.
A manual survives the session, an executable fixes an interface, and a useful
transformation may disappear with the conversation. Scrills puts a manual and
an importable Python package under one discoverable name. An optional `main()`
makes the same package a command. This note describes the convention, the
reference implementation, and the limits of what either can guarantee.

### A change of question

A shop receives orders in a JSON Lines file. A CSV catalog maps each product
code to a name and a shelf. The first request is to produce a picking list:
combine quantities for the same product and sort by shelf.

The second request is almost identical: include only rush orders.

A command designed for the first request might need a new flag, a temporary
input file, or an extra preprocessing step. A Python function that accepts an
iterable already has a place to put the change:

```python
orders = jsonl.records("orders.jsonl")
rush = (order for order in orders if order["rush"])
rows = report.pick_list(rush, catalog)
```

The filter is new. The file parser, lookup rules, quantity checks and shelf
ordering are not. The caller can discard the filter without losing the rest.

### The design choice

A scrill gives three audiences access to the same implementation. A person or
agent can inspect its manual and entry source. A Python caller can pass it
ordinary values. A shell user can invoke its program interface, if it has one.
A folder of notes needs no callable interface at all.

The proposal is a convention for finding and combining existing code, not a new
language or a remote invocation protocol. Its useful unit is the operation that
is likely to survive a change of question.

## 2. A name, a manual and an import

Consider a capability named `warehouse.picking`. Its minimum on-disk shape is:

```text
.scrills/
  warehouse/
    picking/
      README.md
      __init__.py
```

`warehouse` is a namespace directory. It has no initializer. The initializer in
`picking` marks a package and ends discovery down that branch. Implementation
modules, tests and data may live below it without becoming independent entries
in the inventory.

### Progressive reading

The caller first sees a short name and description. A manual can start with:

```yaml
---
name: picking
description: Combine order quantities in shelf order.
metadata:
  version: "1.0.0"
---
```

The filesystem determines the qualified name; the header uses only the final
component. The reference reader consumes a restricted set of single-line fields,
not arbitrary YAML. The body describes the inputs, returned values, dependencies,
effects and failure cases. It should explain whether an operation returns all
results or only a subset.

`scrills read warehouse.picking` shows the full README and entry source without
importing the target. A small initializer may re-export a large implementation.
In that case, reading the initializer identifies the next files to inspect; it
does not establish what the entire dependency graph will do.

### The library and program interfaces

A reusable function accepts values rather than parsing process arguments.
A separate `main()` can translate command-line arguments or standard input
into a call to that function. This division lets a caller import the function
without simulating a terminal or parsing the program's output.

For `scrills run warehouse.picking`, the launcher checks that the selected
package has a readable manual, imports it, and then looks for a callable
`main()`. A missing `main()` is a program-interface error, not a prohibition
on importing the package. Import-time code has already run by that point.

## 3. Composition in a working example

The [reference example](https://github.com/yuda03979/scrills/tree/main/examples)
contains four orders, a three-product catalog and three independent packages.
The data is synthetic. No account, service or external Python dependency is
needed. Run these commands from the clone's `examples` directory after
[installation](https://yuda03979.github.io/scrills/getting-started/).

```bash
scrills list
scrills read jsonl
scrills read tables
scrills read report
scrills run report orders.jsonl catalog.csv
```

The `jsonl` package yields one dictionary per nonblank line. The `tables`
package builds a product index, rejecting duplicate keys. The `report` package
checks each requested quantity, sums by product code, then sorts the distinct
products by shelf and code. Its program writes a CSV:

```csv
bin,sku,item,quantity
A1,R3,Ruler,1
A2,P1,Pencil,4
B1,N2,Notebook,5
```

The notebook total combines two orders for two and three units. Only the first
is marked as a rush order. A caller can ask the second question without
changing any package:

```bash
scrills py <<'PY'
from scrills import jsonl, report, tables

catalog = tables.index("catalog.csv", "sku")
orders = jsonl.records("orders.jsonl")
rush = (order for order in orders if order["rush"])
for row in report.pick_list(rush, catalog):
    print(row["item"], row["quantity"])
PY
```

The output is `Ruler 1` followed by `Notebook 2`. Neither the raw catalog nor
the intermediate orders need to pass through a model's context.

### Where the work happens

The filter consumes orders as an iterator. The catalog stays in memory, as do
the totals and sorted output. For a fixed maximum row size, memory depends on
the number of catalog entries and distinct requested products, not on the
number of orders. This is a property of these functions, not a guarantee made
by the runner. A different implementation could materialize the entire file.

## 4. Resolution, execution and trust

### Two libraries, one import decision

The reference implementation looks for the nearest project `.scrills/` and
combines it with a user library. A project can supply `warehouse.picking` while
the user supplies `warehouse.shipping`. Both can be imported in the same
interpreter. If both supply a concrete `warehouse.picking` package, the project
package wins as a unit. Its missing files are not filled in from the other copy.

The rule follows Python's [namespace package semantics](https://peps.python.org/pep-0420/).
A concrete `warehouse` package in the user library can therefore block a
project namespace directory of the same name. A flat merge of two independent
lists would give the wrong answer here. Discovery reports the collision.

The choice applies throughout the process. If a user package imports a name
overridden by a project, it receives the project implementation too. Someone
reviewing the caller must consider the active library, not only the file that
contains the import.

### A fresh process, not a sandbox

The command starts an isolated Python interpreter in a shared user environment.
It retains the caller's working directory. This lets a program read project
files without adding the project itself to the Python import path. The process
still has the user's filesystem, environment and network permissions.

A single environment makes direct imports practical. It also means incompatible
dependency versions cannot coexist in the same run. Package installation is an
explicit operation. A project that ships a scrill does not thereby ship a
reproducible execution environment.

### Output and execution are different facts

A call can finish even when a client clips its output. Conversely, a terminated
call can leave bytes behind without completing. The reference implementation
keeps ordinary stdout and stderr for later retrieval and maintains a separate
execution registry. A successful `history` read proves only that bytes were
available, not that the operation completed or can safely be repeated.

Output is returned at finalization. This suits batch work but not interactive
programs. Printed secrets persist in the saved output. The registry is not a
scheduler: a job that must outlive its caller needs an independent owner.

## 5. Scope and evaluation

### What the convention adds

An [Agent Skill](https://agentskills.io/specification) can already include
instructions and scripts. Scrills adds a specific Python entry point, qualified
names across libraries, and a shared import environment. These choices make it
possible to reuse a function without first invoking a separate program. They
also make the convention less language-neutral than an ordinary skill.

The [Model Context Protocol](https://modelcontextprotocol.io/specification/)
addresses communication between clients and servers. A server is useful when
access, deployment or interoperability belongs at a service boundary. A local
scrill can call such a service and combine its results with local data. The
folder convention does not provide authentication, remote execution or a
replacement for the service.

An ordinary Python package may be the better choice for a stable, independently
distributed library. A one-off command may be better when there is little to
reuse. The case for a scrill is strongest when discovery, readable instructions
and a callable interface are all useful to the next person or agent.

### Questions a deployment can test

The example demonstrates composition. It does not measure whether agents
discover the library, spend less time, or produce better answers. Those are
separate empirical questions. A reproducible comparison could use the following
design:

1. Give fresh sessions the same task and input data without naming any tool.
   Vary whether the library is available and whether its inventory is shown.
2. Record discovery, source inspection, calls to existing functions and newly
   written code separately. Check the output against a known result.
3. Change one requirement in a second session. Measure what was reused, what
   had to be edited, and what data was returned to the model.
4. Report failures, elapsed time, tool calls and context use alongside successes.
   Repeat trials and specify the model, client, permissions and library versions.

A capability can be easy to call and still be hard to find. Keeping those two
questions separate makes it possible to improve discovery without changing
the underlying Python API.

**Reference implementation:** [Scrills](https://github.com/yuda03979/scrills) ·
[Usage reference](https://yuda03979.github.io/scrills/reference/usage-reference/) ·
[Apache License 2.0](https://github.com/yuda03979/scrills/blob/main/LICENSE)

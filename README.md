# Scrills

**Skills you can read, import and run.**

[![DOI: 10.5281/zenodo.25213032](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25213032-blue)](https://doi.org/10.5281/zenodo.25213032)

A scrill is a folder with a `README.md` and a Python `__init__.py`. The README
explains what it does. Import its functions to compose them, run its `main()`
from a shell, or just read the notes. The same folder works across coding agents
and terminal sessions. No server, build step or registration.

[Documentation](https://yuda03979.github.io/scrills/) · [Technical note](https://yuda03979.github.io/scrills/design/) · [Getting started](https://yuda03979.github.io/scrills/getting-started/) · [Examples](https://github.com/yuda03979/scrills/tree/main/examples) · [Usage reference](https://yuda03979.github.io/scrills/reference/usage-reference/)

## Try it with real files

A shop has a stream of orders and a CSV catalog. A picker needs **one line per
product, in shelf order**. Three small scrills do the work: `jsonl` reads the
orders, `tables` indexes the catalog, and `report` combines them.

You'll need macOS or Linux, a shell, Git and `python3` **3.13 or newer** on PATH.
On Debian/Ubuntu, install the matching `venv` package too.

```bash
git clone https://github.com/yuda03979/scrills.git
cd scrills
./install.sh
export PATH="$HOME/.local/bin:$PATH"
cd examples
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

Now suppose you only want **rush orders**. No new command or `--rush` flag is
needed. From the same directory, pass a filtered iterator to the same report:

```bash
scrills py <<'PY'
from scrills import jsonl, report, tables

catalog = tables.index("catalog.csv", "sku")
rush = (order for order in jsonl.records("orders.jsonl") if order["rush"])
for row in report.pick_list(rush, catalog):
    print(row["item"], row["quantity"])
PY
```

```text
Ruler 1
Notebook 2
```

The examples are local to `examples/`. Nothing is copied into your personal
library. Leave that directory and the three examples drop out of discovery.

## How it works

```text
.scrills/
  notes/
    README.md
    __init__.py
  reports/                 # namespace group: no __init__.py
    daily/
      README.md
      __init__.py
      lib/
```

- `scrills list` shows names and descriptions. `scrills read reports.daily`
  prints both files in full. Neither imports the scrill.
- `scrills py` runs Python from stdin, with top-level `await` and a last-expression
  echo. Use `from scrills.reports import daily` in a snippet or another scrill.
- `scrills run reports.daily` imports the package and calls `main()` with no
  arguments. The program reads `sys.argv` and stdin and can return an exit code.
- A knowledge-only scrill can have just a docstring in its `__init__.py`.
  `README.md` is the manual and sole metadata source, not a per-scrill `SKILL.md`.

Scrills uses the nearest `.scrills/` above or at the working directory, plus
`~/.scrills/` (or `$SCRILLS_HOME`). Namespace groups merge. Matching project
packages win as a whole, including for imports made by other scrills. As in
Python, a concrete package or module can block a namespace group in **either**
layer. Scrills reports conflicts rather than silently renaming things.

See [Write your first scrill](https://yuda03979.github.io/scrills/getting-started/#write-your-first-scrill)
for a complete two-file example.

## Install and update

The [installer](https://github.com/yuda03979/scrills/blob/main/install.sh) links
the command to `~/.local/bin` and offers the teaching skill to detected Claude Code
and Pi installations. Use `./install.sh --no-skill` for just the command. For other
agents, see [agent setup](https://yuda03979.github.io/scrills/agents/).

Alternatively, after reviewing the installer, clone and link in one step:

```bash
curl -fsSL https://raw.githubusercontent.com/yuda03979/scrills/main/install.sh | sh
```

This uses `~/.local/share/scrills` as the clone directory. Update with `git pull`
in the clone. If you move it, rerun `./install.sh` to refresh the links. The
installer prints the links to remove for uninstall.

The first execution creates a shared Python environment in the user library.
`scrills where` shows the paths. `scrills install <package>` forwards arguments to
that environment's pip. Nothing installs dependencies on a scrill's behalf.

## What runs and what stays

Review unfamiliar code before executing it. Start with `scrills read`, then
follow relevant imports. Python imports execute top-level code. The runtime
isolates imports from the working directory and `PYTHONPATH`, but **it is not
a security sandbox**. Scrills can access files, the network and environment
variables with the caller's permissions.

Each call starts a fresh process. Ordinary stdout and stderr are saved **without
redaction** under the user library and returned at finalization, not streamed.
Avoid printing secrets. History persists until you remove it.

- `scrills history --here` finds recent responses from this directory and below.
- `scrills history <id> --offset 8192` retrieves the next page of saved stdout
  without rerunning the operation. Large responses include the ID and byte counts.
- `scrills ps` reports execution separately, including running calls and failures.

There is no scheduler or daemon. Interactive prompts and live progress aren't supported.

## Where it fits

Use a plain script for a one-off, a skill for instructions, and a scrill when you
want instructions and reusable code to travel together. An MCP service can expose
tools across clients; a scrill can call such a service alongside local functions
and return only the final result. These approaches can coexist.

## Citation and license

To cite Scrills as a project, use [CITATION.cff](https://github.com/yuda03979/scrills/blob/main/CITATION.cff)
or the [Zenodo DOI for all versions](https://doi.org/10.5281/zenodo.25213032).
For reproducible work, cite the specific version DOI listed in the
[release notes](https://github.com/yuda03979/scrills/releases).

[Apache-2.0](https://github.com/yuda03979/scrills/blob/main/LICENSE).
Copyright 2026 Yuda Mandelbaum.

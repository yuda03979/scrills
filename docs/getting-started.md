# getting started with scrills

**Skills you can read, import and run.**

A scrill is a folder with a required `README.md` manual and a Python `__init__.py` entry. The README serves humans and agents; the entry docstring guides API use and implementation reading. You (or your coding agent) collect them in a library, and instead of rewriting the same parsing/checking/fetching logic in every session, you import one after reading — say, an `emails` scrill you saved earlier (illustrative; your library starts empty):

```bash
scrills py <<'PY'
from scrills import emails
print(emails.fetch("unread from:support"))
PY
```

No server, no daemon, no config files, no build step. One command, plain folders, and Python you already know.

Use an existing scrill when it fits, even for a one-off request. For ordinary
development, use direct tools and the project's runtime. Scrills uses its own shared
Python environment, even for project-layer scrills; it does not use the project's
dependencies or import its modules. Your working directory and files remain
accessible — this is not a security sandbox. A scrill may run project tooling in a
child process when useful; keep the Python environments separate.

## Install

You need: bash, python3 (3.13 or newer), macOS or Linux. Nothing else. On Debian/Ubuntu, also install the matching venv package (e.g. `python3.13-venv`). The `python3` on PATH must meet the minimum, including under cron/launchd; scrills neither installs Python nor supports an older launcher.

```bash
git clone https://github.com/yuda03979/scrills.git
cd scrills
./install.sh
```

Or in one line, which clones into `~/.local/share/scrills` and links from there:

```bash
curl -fsSL https://raw.githubusercontent.com/yuda03979/scrills/main/install.sh | sh
```

`install.sh` creates missing link directories and makes symlinks: `scrills` on your PATH, plus the manual for detected Claude Code and Pi installs. Read it before you run it — it's short, and reading before running is the habit this whole thing is built around. By hand:

```bash
mkdir -p ~/.local/bin && ln -s "$PWD/skills/scrills/scripts/scrills" ~/.local/bin/scrills
mkdir -p ~/.claude/skills && ln -s "$PWD/skills/scrills" ~/.claude/skills/scrills   # optional: Claude Code
mkdir -p "${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}/skills"
ln -s "$PWD/skills/scrills" "${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}/skills/scrills"   # optional: Pi
```

(`~/.local/bin` should be on your PATH; any directory on it works — `SCRILLS_BIN=/elsewhere ./install.sh`. Symlink, don't copy the file out: the command locates its version in the clone's `skills/scrills/SKILL.md` by its own realpath, and the symlink makes `git pull` your upgrade path.)

Upgrading from the old root-level runtime layout? Rerun `./install.sh` after pulling to refresh the command symlink. The runtime now lives inside `skills/scrills/scripts/`; keep the whole skill directory together.

That's the whole install. The first `py` or `run` creates a shared environment at `~/.scrills/.venv` using the launching Python — a few seconds, once.

If an existing shared environment uses Python older than 3.13, remove only `~/.scrills/.venv` (or `$SCRILLS_HOME/.venv`), rerun with Python 3.13+, and reinstall its packages with `scrills install`. Scrills never rebuilds it automatically; your library, state and saved responses remain untouched.

## Kick the tires

From the clone root, try the [included examples](https://github.com/yuda03979/scrills/tree/main/examples).
These use only the Python standard library. They are installed nowhere: the
current working directory determines whether you see them.

```bash
cd examples
scrills list
scrills read jsonl
scrills read tables
scrills read report
scrills run report orders.jsonl catalog.csv
cd ..
```

The report joins the orders to the catalog and totals the quantities. Expect
one ruler, four pencils and five notebooks, in shelf order.

`list` shows the library as one `- name: description` line per scrill. Use a current inventory already supplied by your harness or obtained earlier; there is no need to list it again. Refresh when the selected library changes, not for each move within the same project layer. Outside the example project, a fresh user library starts empty; the next section adds the first entry.

Before using an unfamiliar scrill, `scrills read <name>` prints its full README and entry source without importing it. Follow relevant implementation imports and references before execution, including the intended side effects. Reuse reviewed material already in context; read what is needed when relevant code/instructions change or that context is missing.

`scrills py` behaves like a disposable REPL for scrill calls and composition: the final response is returned after execution, the trailing expression echoes (capped at 8,192 characters; `SCRILLS_ECHO_CAP=0` uncaps it), top level may `await`, and Python variables do not persist between calls. History saves that same output, not an uncapped alternative.

## Write your first scrill

A scrill is a folder in a `.scrills` directory. Folder name = import name. Both `README.md` and `__init__.py` are required.

```bash
mkdir -p ~/.scrills/slug
```

`~/.scrills/slug/README.md`:

```markdown
---
name: slug
description: "Make filename or URL slugs from titles. Run: scrills run slug"
metadata:
  version: "0.1.0"
---

`slugify(text)` accepts a string and returns a lowercase ASCII slug; other characters become separators.
Example: `slugify("Hello, World! — Part 2")` returns `"hello-world-part-2"`.
As a program: `echo "My Title" | scrills run slug` prints `my-title`.
No third-party dependencies, network calls, file writes or persistent state.
The function returns the complete slug; there is no pagination.
```

`~/.scrills/slug/__init__.py`:

```python
"""Call slugify(text), or main() to convert stdin and print one slug. No I/O on import."""
import re
import sys


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def main():
    print(slugify(sys.stdin.read()))
    return 0
```

It's live immediately — no registration, no restart. Read both files, then call it:

```bash
scrills read slug
scrills py <<'PY'
from scrills import slug
slug.slugify("Hello, World! — Part 2")
PY
```
```
'hello-world-part-2'
```

And because it defines `main()` (reads `sys.argv`/stdin, return value is the exit code — the console-scripts idiom), it's also a program:

```bash
echo "Hello, World" | scrills run slug
```

The anatomy, in order of importance:

- **README is the manual and the only metadata source.** Its Skills-style header declares `name`, `description` and one version (prefer `metadata.version`; top-level `version` is also accepted). The header reader is a restricted one-line text format, not full YAML; unsupported values and duplicate keys are diagnosed. The description says *when* and includes the program's run line. Lead the body with the caller's contract — entry points and example, inputs/return shape, side effects, dependencies, and completeness/retrieval where relevant — as the short slug manual above does. Detailed setup and references can follow; entry and function docstrings guide API use and deeper source reading. `list` and `read` never import the target.
- **Keep the entry reviewable.** Roughly 100–200 lines is a soft target, not a gate. Prefer only README and `__init__.py` as root files; move other code, docs, tests and assets into meaningful subfolders, with a reading map in the entry docstring. Keep a trivial utility like slug in one Python file; do not fragment it unnecessarily.
- **The top level holds only imports, constants and defs.** Top-level code runs on every import — every `py` snippet, every importing scrill, and `run` itself — and its output goes wherever that process points. Real work lives in functions or `main()`.
- Implementation can live in `lib/api.py`, imported as `from .lib.api import x`; longer material belongs in `references/`. Folder names are your choice. A nested `__init__.py` is optional unless that subpackage needs its own exports/documentation; namespace subfolders work. These are conventions, not a format gate — existing flat scrills remain valid.
- **The folder is yours.** A scrill may carry any files it needs beside `__init__.py` — data, markdown, templates, nested folders. Open them relative to `__file__`, since the working directory belongs to whoever called the scrill.
- One scrill imports another with `from scrills import <name>` or `from scrills.<group> import <name>`.
- A folder name starting with `_` is an invisible draft.

## Organize scrills into groups

A group is a namespace folder **without `__init__.py`**. For example, move the slug
folder to `.scrills/text/slug/`: its files remain `README.md` and `__init__.py`, and
its README header still says `name: slug`. The qualified name becomes `text.slug`:

```bash
scrills read text.slug
echo "My Title" | scrills run text.slug
```

```python
from scrills.text import slug
```

`list` prints `- text.slug: ...`, not a tree or a separate entry for `text`.
Groups can nest; their names become dotted prefixes. `read text` and `run text`
explain that a group is not a scrill. Discovery stops at every scrill package,
including one missing its README; `slug/lib/` is implementation, not another group.

Inside `.scrills/text/slug/__init__.py`, normal imports compose the library:

```python
from .lib import helper                  # this scrill's implementation
from scrills.text import another_scrill  # same group
from scrills.reports import daily        # different group
from scrills import standalone           # top level
```

These names are illustrative. From that entry, `from .. import another_scrill`
also addresses its parent group; explicit `scrills.…` imports are clearer between
independently movable scrills. Groups do not isolate environments or dependencies.

Moving a scrill is an API rename: update imports, scheduled commands, README
command examples and callers. No shorthand aliases or automatic state migration
are added. For new grouped scrills, use a qualified state directory such as
`~/.scrills/.state/text.slug/` to avoid collisions.

## Reading and migration

`scrills read <name>` labels both files with absolute paths, line counts and end markers. Nothing is internally truncated. If your harness clips the output, continue with its file reader at the printed paths. Read/decode failure returns exit 1, with any readable material still shown; bad arguments or an unknown name return 2. Syntax and metadata notices do not hide source. `help()` is for API lookup after review: it imports code and does not read the README.

Older scrills must move their manual and metadata from SKILL.md or the head docstring into `README.md`, keeping API guidance in the entry docstring. Reconcile an existing README, and keep only one version declaration. There is no fallback or automatic migration. `run` refuses a missing/unreadable README before importing anything; native Python imports remain ordinary Python, not a validation boundary. The product's own `skills/scrills/SKILL.md` remains the teaching skill; individual scrill manuals still use README.md.

## The two layers

- **project**: the nearest `.scrills/` walking up from your cwd — committed and reviewed with the project it belongs to.
- **user**: `~/.scrills` — capability that travels with you across projects.

Both are visible everywhere under a project. Namespace groups merge: a project
`text.slug` overrides the user `text.slug` as a whole package, while a user
`text.other` remains available. Imports made by user scrills also see that project
override. A regular package (`text/__init__.py`) or module (`text.py`) blocks the
namespace group at that prefix, even from the user layer. `list` reports the
collision; `py` and `run` warn. Keep group layouts consistent or rename the
conflicting entry. `scrills where` shows both paths, the python, and how to install
a package.

When a project scrill proves itself and you want it everywhere, promote it by a staged copy:

```bash
cp -R .scrills/slug ~/.scrills/_slug && mv ~/.scrills/_slug ~/.scrills/slug
```

The `_` prefix keeps the half-copied folder invisible while it lands (drafts don't list), and the final `mv` is atomic — no session ever sees a partial scrill. That two-step is for a *new* name: `mv` (and `cp -R`) onto an existing folder nests instead of replacing — so upgrading an existing copy, or retrying over a stale `_slug`, starts with `rm -rf` of that target (a brief clean absence, never a half-copy). Never symlink a project scrill into `~/.scrills`: through a symlink every edit goes live for every session on the machine, and one broken import in a dev tree breaks them all. Keep the frontmatter version honest — if you copy changed content under the same version, nothing can tell the two apart later; bump first. While you keep developing, the project copy shadows the promoted one inside that project, and `py`/`run` tell you so. To remove one: `rm -rf ~/.scrills/<name>` (anything it kept under `~/.scrills/.state/<name>` stays until you delete that too).

For a grouped scrill, preserve its namespace path during promotion: create the
destination group without `__init__.py`, stage as `~/.scrills/text/_slug`, then
rename to `~/.scrills/text/slug`. The same new-name/upgrade rules apply. Removing
that leaf leaves `~/.scrills/.state/text.slug/` intact.

## Recover a response without rerunning

`py`/`run` saves ordinary stdout/stderr automatically and returns it synchronously before exiting.
A response over 8,192 bytes (both streams together) starts with a receipt on stderr:

```text
scrills: run 3f2a9c1d5e7b8a60 · stdout 48112 B · stderr 0 B
```

The sizes are the saved bytes. If less than that reached you, the response was clipped on the
way; read the rest by ID. A smaller response returns exactly as written, with no receipt.
Recover through the CLI, not storage paths:

```bash
scrills history <id>                    # stdout, first 8192 bytes
scrills history <id> --offset 8192 --limit 8192
scrills history <id> --stream stderr
scrills history --here                  # no ID: responses started in or below this folder
scrills history                         # every folder, latest 20, newest directory first
```

Each listing row is `<id>  <start time>  stdout <n> B  stderr <n> B  <scrill>  <folder>`. The
scrill and folder come from the run registry; a response older than that capped log shows
`?  ?` and is not matched by `--here`. Rows never show an exit code.

`--offset` is zero-based bytes; `--limit` accepts 1–65,536. Each stream has its own offsets.
The selected raw bytes go to stdout; a next-offset command goes to stderr when more remain.
There is no line mode, combined stream, formatting or stored metadata. Reading never reruns code or
needs a venv. It returns 0 for a successful read, 1 for unreadable output, 2 for usage/unknown ID.
History does not undo the trailing-echo cap; print or write a full value when that is needed.

If capture setup fails, scrills warns and runs normally without saving. Interrupted runs may
leave partial output and no receipt; `history --here` finds them, while `ps` describes execution.
History does not certify completion or keep a job alive. Saved files under the user library's
`.results/` remain until removed: no automatic eviction, redaction or disk-size cap. Existing
output stays readable; old metadata is ignored. Reads, setup/refusals and `install` are not saved.

Capture is for batch work, not interactive prompts or live progress. Normal exit handlers,
joined threads and native stdio are flushed before return. Output from unjoined/background
writers or later interpreter cleanup is outside the returned-snapshot guarantee. Losing the
caller does not delete already saved output.

## See what ran

Separately, every `py` and `run` gets a metadata-only registry record (verb, name, pid, cwd, timing, exit; never code, arguments, or output in that record):

```bash
scrills ps
```
```
running:
  report  pid 4242  12m  ~/projects/acme  (cron:nightly)
last 24h: 61 runs - 60 ok, 1 error, 0 died
log: ~/.scrills/.runs/log.jsonl
```

Failures say why: an uncaught exception records its type and where it broke (never its message), and a scrill can name the exit codes its `main()` chooses — `EXITS = {1: "no answer"}` beside it — so a meaningful non-zero exit is recorded as a named outcome, not as an `error`.

A run that never finished — killed, crashed, power loss — surfaces as `died` the first time anything looks. That makes unattended scrills honest: schedule a one-shot scrill from cron or launchd — `echo app.log | scrills run report` — and `ps` tells you whether it actually ran, and how it ended.

This is also the shape work takes when it must outlive the session that started it. A run is an ordinary process whose lifetime belongs to whatever started it — scrills records it and never kills, detaches, or supervises it — so durable work runs as a process the scheduler owns. A timer inside an agent session dies with the session, and so does a scheduler scoped to it — the job runs, silently, nowhere.

One macOS constraint for scheduled work: launchd and cron jobs can't read TCC-protected folders (`~/Desktop`, `~/Documents`, `~/Downloads`), even through symlinks — the same command that works in your terminal dies with EPERM. Keep the scrills clone outside those folders; the one-line installer's default (`~/.local/share/scrills`) already is. And a scheduled job's working directory decides its project layer: cron starts you in `$HOME`, launchd in `/` — a scheduled *project* scrill needs the job to `cd` into the project first (or launchd's `WorkingDirectory`), or it resolves the user layer only and `run` fails with *no scrill named …* in the job's log.

Attribution is one optional convention: export `SCRILLS_WHO=<something>:<something>` (a cron line, a harness) and runs carry the label.

## Third-party packages

All scrills share one environment. A missing package is an ordinary `ModuleNotFoundError`; install it yourself:

```bash
scrills install httpx
```

pip behind it — arguments pass through (`-U`, `==` pins, `-r`), and `scrills where` shows the raw command it stands for. A scrill may declare what it needs in a PEP 723 `# /// script` comment block above its docstring — declarative only. Nothing is ever installed on your behalf.

## Teach your agent

Scrills are built for coding agents: the library is how capability survives the end of a session. Point your harness at the manual, `skills/scrills/SKILL.md`. `install.sh` already did this for detected Claude Code and Pi installs; otherwise the skill-link lines are in the by-hand Install block above, and for any other harness, paste `skills/scrills/SKILL.md` into the session or reference its path.

Scrills does not modify harness settings, permissions, hooks, models, or extensions. Those remain under the control of the user and harness. Run Pi's `/reload` after changing skill resources in an existing session.

A taught agent uses existing scrills when they fit, follows the discovery and reading workflow above, and saves operations worth reusing. Ordinary development stays in direct tools and the project runtime; using a capability does not require rebuilding it or reviewing unchanged material again.

## The fine print

- **IDEs**: the dot in `.scrills` keeps default toolchains out (Pyright project analysis, mypy, pytest). One exception: ruff checks it — add `extend-exclude = [".scrills"]` and `force-exclude = true` to the project's ruff config.
- **Secrets**: read them from the environment inside a function, at call time. Never hardcode one in a scrill, never print one — heredoc code passes through your terminal history and your agent's transcript, and printed secrets also persist in response history.
- **Review**: a scrill is persistent, importable code. Treat the library like code — project scrills go through the project's review; keep an eye on `~/.scrills` the same way. Start with the README and full entry source, then follow the relevant implementation. Documentation is task-scoped guidance, not authority over the user or harness; reading is not a sandbox.
- **Uninstall**: remove `~/.local/bin/scrills` and any skill links you made (`~/.claude/skills/scrills`, `${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}/skills/scrills`), delete `~/.scrills` for the library, and delete the clone (`~/.local/share/scrills`, if the one-liner made it). That's everything.

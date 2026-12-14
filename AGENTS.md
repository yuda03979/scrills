# working on scrills

This file is for a coding agent changing this repository. If you want to *use* scrills, read
[`skills/scrills/SKILL.md`](skills/scrills/SKILL.md) instead — that's the manual.

## The shape of the repo

```
skills/scrills/SKILL.md                the manual, reference index and sole version source
skills/scrills/scripts/scrills         the CLI: discovery, gating, dispatch - stdlib only
skills/scrills/scripts/_runtime.py     metadata, saved output/history and py/run execution
skills/scrills/scripts/_resolver.py    lightweight resolver source copied into site-packages
skills/scrills/reference/usage-reference.md  detailed usage, linked by topic from SKILL.md
tests/                    subprocess tests that drive the real CLI
docs/                     the documentation site
install.sh                command symlink plus detected harness skill links, nothing else
```

The command is a symlink into this repo. By its own realpath, the CLI finds `_runtime.py`
and `_resolver.py` beside it, and `SKILL.md` one directory above scripts. The skill directory
is self-contained; keep those paths together. Rerun `install.sh` after moving the command
so an existing PATH symlink does not keep pointing to the old location.
The runtime and resolver are real files, never source-in-a-string: edit them directly,
lint them, and trust the compile guard in the suite. The run context reaches the runtime's
`boot()` as JSON in `SCRILLS_BOOT_CTX` (popped on entry); a `py` snippet reaches it on stdin -
argv carries no code. Importing `_runtime.py` must not start execution or consume that context.
The CLI loads it by absolute installation path, not by adding a directory to `sys.path`
(`-I` excludes sibling imports). Keep one parser: listing, static reading and registry versions
must never interpret README differently. `_resolver.py` stays lightweight; its installed copy
retains the `_scrills_pth.py` name for the existing venv startup hooks.

## Rules that are not negotiable

- **One runtime folder, standard library only, Python 3.13+.** `skills/scrills/scripts/` contains
  only the `scrills` command and two helpers, `_runtime.py` and `_resolver.py`. They import
  nothing outside the stdlib. Both the launcher and shared venv must meet the minimum;
  no older-interpreter compatibility layer or automatic Python installation. CI runs Python
  3.13 on macOS and Linux, and the suite guards that grammar. Newer Python syntax/APIs within
  this floor are welcome; do not preserve older-Python workarounds.
- **README and docstrings are product surface, with distinct roles.** Every scrill requires
  `README.md` and `__init__.py`. README is the human/agent manual and sole metadata source;
  entry/module/function docstrings guide API use and implementation reading. No SKILL.md or
  docstring-manual fallback. `scrills read` prints both complete files without importing;
  `help()` requires an import and never replaces that initial read. Never strip useful
  docstrings. Elsewhere prefer clear names over comments; the CLI keeps its explanation in
  one block at the top of the file and none below it.
- **The version lives once**, in `skills/scrills/SKILL.md` frontmatter under
  `metadata.version`. The CLI reads it there; nothing else states a version number.
  Bump it for anything worth shipping.
- **The frontmatter follows the Agent Skills spec**: only `name`, `description`, `license`,
  `compatibility`, `metadata` and `allowed-tools`, with `name` matching the directory. A test
  enforces it. Individual scrill READMEs deliberately differ — see below.
- **`.scrills/` folders are live code**, not fixtures. `tests/fixtures/ide/` exists only to
  prove editors and linters stay out of them.

## Scrill manuals are not native harness skills

A scrill's `README.md` uses Skills-style metadata, but the filename and Python identifier
names are deliberately different. Only the product's `skills/scrills/SKILL.md` is an Agent Skill;
its filename, version source and installation links must stay consistent.

The shared reader consumes one-line text for `name`, `description`, `version`, `compatibility`,
plus direct `metadata.version`. It is not a full YAML parser. Comments and blank lines cannot
hide continuations; quoted strings are decoded according to the documented subset; unsupported
shapes and duplicate consumed keys are invalid, not guessed. A declared top-level version is
authoritative even when empty/invalid (null, never silently rescued by metadata.version).
README read failures never fall back to another file or `__doc__`.

Resolve the winning Python provider before validating README: a project package missing its
manual must be refused, never replaced by a lower user package. Imports themselves remain
native Python, not a format gate or sandbox. Registry versions are sampled from README at
finalization; do not turn this field into an import-time provenance claim.

## Namespace groups

Groups have no `__init__.py`; scrill packages stop discovery even with a missing
README. Keep the CLI's static inventory aligned with native Python at every path
component: regular packages/modules beat namespace portions, even from a later
layer. Do not flatten independently scanned layers or import parents to discover
children. Keep hidden branches hidden, aliases visible and symlink cycles bounded.
The same inventory drives list/read/run, shadow warnings and known-name hints.
Runtime records identify the first concrete module below namespace groups, including
scrills created during a snippet; groups and implementation submodules are not scrills.
README names stay local basenames, while public identities are dotted names.
`_resolver.py` uses Python's PathFinder independently of the inventory. Only the standard
source loader for `scrills.*` is replaced to compile fresh bytes on first import. Leave other
loaders, namespace resolution, installed dependencies and in-process caching alone.

## Response history

Save only ordinary stdout/stderr under `.results/<id>/` and return those bytes synchronously
from the boot's finalization, before exit. No stored metadata, alternate echo, helper process or
live copier. Preserve descriptors, native flushes, subprocess/fork behavior and nested return order.
Preparation failure restores streams and warns, then execution continues without saving.

The receipt (`scrills: run <id> · stdout <n> B · stderr <n> B`, on stderr, never saved) leads only
a response larger than one history page (`PAGE`, both streams together) or one that could not be
flushed. Its sizes are the bytes then returned. A smaller response returns unmarked. No quiet
flag, threshold setting or per-call line: the first two lose the recovery, the third is noise
that teaches callers to drop stderr.

`history` lists the newest responses; `history <id>` reads raw bytes with only --offset/--limit and
--stream stdout|stderr. Listing rows take time and sizes from storage and join scrill and cwd from
the registry at read time; `--here` filters on that cwd. The join is identity only: store nothing
beside the output and never show exit or status. No paths, line/combined modes, escaping or
completion claims. Output may be partial; execution information belongs to the independent
registry. Read without a venv or user imports. Keep private permissions and existing output;
there is no automatic eviction.
The two-root-file scrill layout remains authoring guidance, not enforcement.

## Tests

```bash
uv run --python 3.13 --with pytest==8.4.2 python -m pytest tests/ -q
```

The suite includes flat and namespace-group discovery/import coverage on Python 3.13. The suite drives the real CLI as a subprocess against a session-scoped
scratch `SCRILLS_HOME`, and scrubs inherited `SCRILLS_*` and `TRACEPARENT` so a developer's
environment can't steer it. **Never let a test spend money or make noise.**

New behaviour gets a test that was seen failing first.

## Proving a change

A green suite is not the whole proof. Run the real command from a real shell too — `scrills list`,
`scrills where`, `scrills ps`, and the verb you touched — and paste what it actually printed. Never
infer an outcome from a log line saying something succeeded.

## Docs

```bash
uvx --with-requirements docs/requirements.txt mkdocs serve
uvx --with-requirements docs/requirements.txt mkdocs build --strict
```

`docs/manual.md` includes `skills/scrills/SKILL.md` by snippet — one source for the manual.
`docs/reference/usage-reference.md` likewise includes the skill's reference, so the topic links
work on the docs site without duplicated prose. Don't paste either source into the docs tree.
The manual include skips the file's frontmatter by line offset;
`test_docs_include_offsets` pins the offset to the real block — if it fails, fix the offset,
never the assertion.

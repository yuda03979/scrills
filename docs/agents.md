# Agent setup

Scrills needs a shell and a way to show the agent a short manual. The CLI itself
does not configure permissions, install hooks or send the contents of a library
to an agent.

## Give an agent a first task

Start in `examples/` inside the clone. Use this prompt with any shell-capable agent:

> Show me the rush orders as a picking list, sorted by shelf. Use the existing
> scrills if they fit. Read their source first. Leave the input files unchanged.

The expected answer is one ruler and two notebooks. The [worked example](https://github.com/yuda03979/scrills/tree/main/examples)
shows how to do it directly from a terminal.

## Make the library discoverable

A skill describing Scrills is different from an inventory of the current project's
scrills. If an agent knows the command but keeps rewriting existing functions, give
it this optional project instruction:

```text
When a task might use an existing capability, check the current scrills list.
Read a relevant unfamiliar scrill and follow its imports before using it.
Run a program with scrills run, or compose functions with scrills py.
Suggest saving a new scrill only when the operation is worth repeating.
```

- **Claude Code:** `install.sh` links the teaching skill when it detects the
  configuration directory. For project-specific guidance, put the short instruction
  in the project's `CLAUDE.md` or paste it into the conversation.
- **Pi:** the installer links the same skill when it detects the agent directory.
  Reload the skill resources or start a new session. Paste the instruction if the
  project needs it.
- **Codex:** place the instruction and a link to the [teaching skill](manual.md)
  in the project's `AGENTS.md`, or provide them directly in the task.
- **Other shell-capable agents:** supply the [manual](manual.md) and the output
  of `scrills list` from the project directory. No plugin is required.

If a client supports startup context, it can run `scrills list` in the project
directory and supply the resulting names and descriptions once. Refresh when
the library or project layer changes. Check what the client will send to a
remote model: even a name or description may contain sensitive information.

## Check the agent's environment

Ask the agent to run `scrills where` in the intended project directory. If the
command is missing, check the agent's PATH for the command and a supported
`python3`. If the project layer is missing, check the working directory. A
successful `scrills list` does not authorize execution; review code and use the
same permissions you would for any other local program.

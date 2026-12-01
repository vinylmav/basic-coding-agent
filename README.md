# basic-coding-agent

A minimal coding agent built from first principles — a hand-rolled agentic loop on top of the raw OpenAI Chat Completions API, with no agent framework in between.

```
Python 3.10+ · OpenAI tool calling · ~200 LOC · zero agent frameworks
```

---

## Why this exists

Frameworks like LangChain and LangGraph make it easy to build an agent without ever seeing how one works. I wanted the opposite: to know exactly what happens between a user message and a file being edited, so I rebuilt that loop myself.

The result is a terminal agent that can explore a directory, read files, and edit them — driven entirely by a ~40-line `while` loop I wrote and can explain line by line. Every design decision in this repo exists because I hit the problem it solves.

It is deliberately small. Small enough to read in one sitting, small enough that there is nowhere for the interesting logic to hide.

---

## How it works

There is no planner, no graph, no state machine. There is a message list and a loop:

```
You ──▶ messages[] ──▶ chat.completions.create(model="gpt-5-mini", tools=[...])
                             │
                 ┌───────────┴────────────┐
           no tool_calls             tool_calls[]
                 │                        │
         print the reply,          run_tool() for each call
         hand control back         append role="tool" results
         to the user                      │
                 ▲                        │
                 └────── loop again ◀──────┘
```

The outer loop is the conversation. The inner loop is the agent turn: the model asks for tools, the tools run, the results go back into `messages`, and the model is called again — until it answers without asking for a tool.

That inner loop is the whole idea of an agent. Everything else in this repo is about making it survive contact with reality.

---

## Design decisions

### 1. Errors are data, not exceptions

The single most important decision in the codebase. A model will eventually call a tool with a path that doesn't exist, malformed JSON, or a `old_str` that isn't in the file. If any of those raise out of the loop, the whole session dies and the user's context is lost.

So every tool failure is converted into a string and handed back to the model as the tool's result:

```python
def run_tool(tool_call) -> str:
    """Run one tool call and always return a string, even on failure."""
    name = tool_call.function.name
    fn = available_functions.get(name)
    if fn is None:
        return f"Error: unknown tool '{name}'"
    try:
        args = json.loads(tool_call.function.arguments)
        return fn(**args)
    except Exception as e:
        return f"Error running {name}: {e}"
```

This does two things at once. The session never crashes, and the model gets to see its own mistake and correct it on the next turn — which it reliably does. An agent that can recover from a bad tool call is worth more than one that can't.

The tool implementations still raise proper typed exceptions (`FileNotFoundError`, `PermissionError`, `ValueError`). They stay honest about failure; only the loop boundary converts failure into feedback.

### 2. Multi-tool turns are handled properly

Models frequently request several tools in one response — "list the files, then read the readme" arrives as two tool calls in a single message. Each result must be appended as its own `role="tool"` message carrying the matching `tool_call_id`, or the next request is rejected by the API.

The loop appends the assistant message first, then every tool result, then continues. Getting this ordering wrong is a common and confusing failure; getting it right is what makes parallel tool use actually work.

### 3. One file = one tool, schema included

Each tool is a self-contained module exporting an implementation and its JSON schema side by side:

```python
# read_file_tool.py
def read_file(path): ...

read_file_schema: ChatCompletionToolUnionParam = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "read the file at a given path and returns the content",
        "parameters": {...},
    },
}
```

Adding a capability means adding one file and two lines to `chat.py`. The schema lives next to the function it describes, so they can't drift apart — a class of bug that bites hard once there are twenty tools.

### 4. The directory walker prunes

`list_files` skips `.venv`, `.git`, `__pycache__` and `node_modules`, and returns paths relative to the requested root.

This matters more than it looks. An unpruned walk of a Python project buries the four files the model actually needs under thousands of lines of virtualenv noise — wasting context, tokens, and the model's attention. Returning relative paths keeps the output stable regardless of where the agent is invoked from.

### 5. Edits are explicit and verifiable

`edit_file(path, old_str, new_str)` is the agent's only write path, and it is deliberately narrow:

- Replaces `old_str` with `new_str`; refuses silently useless edits where `old_str == new_str`.
- Creates a file only when `old_str` is empty and the file doesn't exist — a create is always explicit.
- Raises `ValueError("old_str not found in file")` when the match is missing, instead of quietly rewriting a file with unchanged content.

That last check is a guardrail against the most common agent editing failure: the model believes it changed something, nothing changed, and it proceeds confidently on a false assumption. Failing loudly lets it re-read the file and try again.

### 6. Typed against the SDK

Messages and tool schemas are annotated with the OpenAI SDK's own types (`ChatCompletionMessageParam`, `ChatCompletionToolUnionParam`), with a single documented `cast` where the SDK's `model_dump()` output is reinserted into the history. Types here are cheap and catch real mistakes — a malformed tool schema is otherwise only discovered at request time.

---

## Tools

| Tool | Purpose | Notable behaviour |
|---|---|---|
| `read_file` | Read a file's contents | Typed errors for missing files and permission failures |
| `list_files` | List a directory tree | Prunes `.venv`, `.git`, `__pycache__`, `node_modules`; returns JSON with relative paths |
| `edit_file` | Replace text in a file, or create one | Rejects no-op edits and missing matches; create requires an empty `old_str` |

---

## Quickstart

```bash
git clone https://github.com/vinylmav/basic-coding-agent.git
cd basic-coding-agent

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env      # then add your OpenAI API key
python chat.py
```

Then talk to it:

```
You: list the files in this directory, then read top_quotes.txt
     and add a quote from The Martian to the end of it
```

Type `exit`, `quit` or `q` to leave. The agent operates on the current working directory, so run it inside whichever project you want it to work on.

**Requirements:** Python 3.10+, an OpenAI API key.

---

## Repository layout

```
chat.py             the agent loop: message history, model calls, tool dispatch
read_file_tool.py   read_file  + read_file_schema
list_file_tool.py   list_files + list_files_schema
edit_file.py        edit_file  + edit_file_schema
top_quotes.txt      scratch file for trying edits
```

---

## What this doesn't do yet

Being clear about the boundaries is more useful than pretending there aren't any:

- **No path sandboxing.** Tools accept any path the process can reach. Fine for a personal agent, not fine for a multi-user one.
- **No approval gate.** Writes happen as soon as the model asks. There's no diff-and-confirm step before a file changes.
- **Replace-all, not anchored patches.** `edit_file` replaces every occurrence of `old_str`. Uniqueness isn't enforced, so an ambiguous string can change more than intended.
- **No tests.** The tool functions are pure enough to be unit-tested; they aren't yet.
- **No context budget.** History grows unbounded — long sessions will eventually hit the context limit rather than summarise or truncate.
- **No retries or streaming.** A transient API error ends the session, and output appears only when a turn completes.
- **Single provider, single model.** `gpt-5-mini` is hardcoded in `chat.py`.

---

## What I'd build next

Roughly in the order I'd ship it:

1. **Path confinement** — resolve every path against an allowed workspace root and refuse anything that escapes it. The first thing any real deployment needs.
2. **Approval gate with diffs** — show the proposed change and require confirmation before writing. Turns a demo into something you'd let near a real repo.
3. **Anchored patch edits** — require `old_str` to match exactly once, and fail with surrounding context when it doesn't.
4. **A `run_tests` tool** — let the agent close its own loop: edit, run the suite, read the failure, fix, repeat. This is the step that turns a file editor into a coding agent.
5. **Trace logging** — persist every turn, tool call and result to JSONL. Without a trace you cannot debug an agent; you can only guess at it.
6. **Context management** — summarise or truncate history as the window fills.
7. **An eval harness** — a set of tasks with known-good outcomes, so changes can be measured instead of vibes-checked.

---

## Notes

Built as a deliberate exercise in understanding agent internals before reaching for a framework. If you want to see how tool calling actually works — the message shapes, the ordering rules, the failure modes — this repo is the shortest path I know of.

MIT licensed. Issues and questions welcome.

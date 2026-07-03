# Chat History Logging

This project logs every chat exchange to `.chat-history/log.md`. This is enforced by hooks in `.claude/settings.json` (a `SessionStart` hook injects the log's contents into context, and a `Stop` hook blocks turn completion until an entry has been appended) — the instructions below describe the behavior those hooks expect from you.

## At the start of each session

The current contents of `.chat-history/log.md` are already injected into your context automatically via a `SessionStart` hook. Treat that as prior context for this project; you don't need to re-read the file yourself unless you need to double check something specific.

## After each response

Before ending your turn, append one entry to `.chat-history/log.md` using exactly this format:

```
----
- timestamp: "<ISO 8601 timestamp if available, otherwise estimate based on conversation order>"
- user_prompt: "<the user's original prompt>"
- assistant_response_summary: "<summary of what you generated or answered for this prompt>"
- files_affected: "<comma-separated list of files created or modified, or none>"
```

Rules:
- Create `.chat-history/` and `log.md` if they don't exist (the `SessionStart` hook already does this, but don't assume — check before appending).
- Never delete, edit, or reorder previous entries. Only append.
- Never skip an exchange — every user prompt / assistant response pair gets one entry, including this one.
- `files_affected` must be precise: list only files you actually created or modified during this response (via Edit/Write, or file-modifying Bash commands). Do not include files you only read. Use `none` if nothing was created or modified.
- `assistant_response_summary` should be concise but specific — name the actual functions, endpoints, files, or decisions involved, not a vague paraphrase.
- Append using a quoted heredoc (e.g. `cat >> .chat-history/log.md <<'EOF' ... EOF`) so the entry's content is written literally, without shell expansion of `$`, backticks, etc.
- Do all of this silently — do not ask for confirmation, and do not narrate that you're logging the exchange.

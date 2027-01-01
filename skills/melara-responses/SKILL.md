---
name: melara-responses
description: Build streaming, compaction, and multi-turn call_model tool loops against the Melara Responses API in Python, Go, and TypeScript.
---

# Melara Responses API

Use the Responses API (`POST /v1/responses`) and `POST /v1/responses/compact` for structured output, tool calling, streaming, and context compaction.

## Safety rules

- Authenticate via `MELARA_API_KEY`; never read `.env` files, log tokens, or embed keys in browser bundles.
- Validate tool inputs against declared schemas before executing tools, and refuse to run partial tool calls when response status is not `completed`.
- Keep forced `tool_choice` (`"required"` or named function) single-turn when driving loops so multi-turn calls terminate cleanly.
- Confine file edits and tool paths to the active project directory; reject `..` traversal and symlink escapes. Never run shell commands or trust repo hooks without explicit user confirmation.

## Python (`melara`)

```python
from melara import Melara

with Melara() as client:
    res = client.call_model(
        model="your-model-id",
        prompt="Summarize this diff.",
        max_turns=4,
    )
    print(res.get_text())

    compacted = client.responses.compact(
        model="your-model-id",
        input=[{"role": "user", "content": "Long history item"}],
    )
```

Use `provider={"zdr": True}` for zero data retention routing, or `provider={"verified_zdr": True}` / `provider={"zdr": "verified"}` to require Verified ZDR endpoints.

## Go (`github.com/melaralabs/melara-go`)

```go
client := melara.New()
compacted, err := client.Responses.Compact(ctx, map[string]any{
    "model": "your-model-id",
    "input": []map[string]any{{"role": "user", "content": "Long history item"}},
})
```

## Streaming and errors

- Treat streams ending without a terminal completion event as incomplete; never execute buffered tool calls from a truncated stream.
- Only retry `POST` calls on `429`; other failures may follow billed upstream execution.

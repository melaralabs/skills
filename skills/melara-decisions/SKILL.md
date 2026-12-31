---
name: melara-decisions
description: Use Melara /v1/decisions, /v1/systemone, and /v1/extractions endpoints with strict input and asset validation.
---

# Melara Decisions and Extractions

Melara exposes three distinct non-streaming evaluation endpoints:

- `POST /v1/decisions`: `model`, `input`, and `questions` list (`predicate`, `choice`, `score`, `box`).
- `POST /v1/systemone`: `model`, `state`, and `questions` map (`noul`, `choice`, `score`, `box`). Streaming is not supported.
- `POST /v1/extractions`: `model`, `fields` map (1 to 128 entries), and `state` or `assets` (max 8 raw base64 assets). Rejects `questions`.

## Safety rules

- Authenticate via `MELARA_API_KEY`; never read or print `.env` files, keys, or private credentials.
- Validate `assets` strictly: each asset requires `format` (`png`, `jpg`, `jpeg`, `webp`, or `pdf`) and `data_base64` containing raw base64 only (no `data:` URL prefix and no whitespace), at most 4 MiB per asset and 8 MiB total.
- Validate `reference_date` as a real calendar date in `YYYY-MM-DD` format.
- Confine any local file reading to the active project directory and reject traversal paths (`..`). Never run shell commands or trust repo configs/hooks without explicit user confirmation.

## TypeScript (`@melara/sdk`)

```ts
import { Melara } from "@melara/sdk";

const client = new Melara();

const decision = await client.decisions.create({
  model: "your-decision-model",
  input: "Order total is 42 USD.",
  questions: [{ type: "predicate", prompt: "Is the total under 100 USD?" }],
});

const systemOne = await client.decisions.systemOne({
  model: "your-decision-model",
  state: { status: "open" },
  questions: { safe: { type: "noul" } },
});

const extraction = await client.extractions.create({
  model: "your-extraction-model",
  fields: { total: { type: "number" } },
  state: "Invoice total: 42.00",
  reference_date: "2026-12-31",
});
```

## Python (`melara`)

```python
from melara import Melara

with Melara() as client:
    decision = client.decisions.create(
        model="your-decision-model",
        input="Order total is 42 USD.",
        questions=[{"type": "predicate", "prompt": "Is the total under 100 USD?"}],
    )
    system_one = client.decisions.systemone(
        model="your-decision-model",
        state={"status": "open"},
        questions={"safe": {"type": "noul"}},
    )
    extraction = client.extractions.create(
        model="your-extraction-model",
        fields={"total": {"type": "number"}},
        state="Invoice total: 42.00",
        reference_date="2026-12-31",
    )
```

## Go (`github.com/melaralabs/melara-go`)

```go
decision, err := client.Decisions.Create(ctx, melara.DecisionsRequest{
    Model:     "your-decision-model",
    Input:     "Order total is 42 USD.",
    Questions: []map[string]any{{"type": "predicate", "prompt": "Is the total under 100 USD?"}},
})
extraction, err := client.Extractions.Create(ctx, melara.ExtractionsRequest{
    Model:  "your-extraction-model",
    Fields: map[string]any{"total": map[string]any{"type": "number"}},
    State:  melara.String("Invoice total: 42.00"),
})
```

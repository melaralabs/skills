---
name: melara-ai-sdk
description: Integrate @melara/ai-sdk-provider with AI SDK 7 for chat, responses, embeddings, images, speech, transcription, guardrails, ZDR, and offline tests.
---

# Melara AI SDK (`@melara/ai-sdk-provider`)

Use `@melara/ai-sdk-provider` with AI SDK 7 on Node.js 22+ to call Melara models with typed errors, guardrails, ZDR routing, and deterministic offline tests.

## Install

```bash
npm install @melara/ai-sdk-provider ai
```

## Safety rules

- Read API keys from `MELARA_API_KEY` at runtime. Never read or print `.env` files or embed keys in client code.
- Confine edits to the active project directory and reject path traversal (`..`). Do not run shell commands or load untrusted config/hooks from arbitrary repositories without explicit user confirmation.
- Map `MelaraAPIError` codes (`no_credits`, `guardrail_blocked`, `rate_limit_exceeded`) to localized user messages; never render raw error payloads to end users.

## Quick start

```ts
import { createMelara, melara } from "@melara/ai-sdk-provider";
import { embed, generateImage, generateText } from "ai";

const provider = createMelara({
  appName: "Example app",
  appUrl: "https://example.com",
});

const answer = await generateText({
  model: provider("your-chat-model-id"),
  prompt: "Hello",
});

const vector = await embed({
  model: melara.textEmbeddingModel("your-embedding-model-id"),
  value: "Hello",
});

const image = await generateImage({
  model: provider.imageModel("your-image-model-id"),
  prompt: "A minimal landscape",
});
```

Use `MELARA_BASE_URL` (including `/v1`) when targeting another gateway origin.

## Models and routing

- Chat completions: `provider(modelId)` or `provider.chat(modelId)`.
- Responses API: `provider.responses(modelId)` (`store: false` by default).
- Speech and transcription: `provider.speechModel(modelId)` and `provider.transcriptionModel(modelId)`.
- Zero data retention: pass `{ provider: { zdr: true } }` for ZDR endpoints, `{ provider: { verified_zdr: true } }` or `{ provider: { zdr: "verified" } }` to require Verified ZDR endpoints (never dropped when combined with `extraBody` or `providerOptions`).
- Guardrails: pass workspace guardrail names in `providerOptions.melara.guardrails`; per-call rules add on top of key and workspace guardrails.

## Error handling and offline tests

```ts
import { MelaraAPIError } from "@melara/ai-sdk-provider";
import { createMockMelara } from "@melara/ai-sdk-provider/testing";

const mock = createMockMelara({
  turns: [{ text: "Deterministic reply", usage: { inputTokens: 8, outputTokens: 4 } }],
});

try {
  await generateText({ model: mock("test-model"), prompt: "Hi" });
} catch (error) {
  if (error instanceof MelaraAPIError && error.code === "no_credits") {
    throw error;
  }
}
```

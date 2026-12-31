# Melara Skills

English | [Русский](https://github.com/melaralabs/skills/blob/main/README.ru.md)

Agent skills for building with Melara SDKs (`@melara/auth`, `@melara/ai-sdk-provider`, `@melara/sdk`, `melara`, and `melara-go`).

## Install

Using the skills CLI:

```bash
npx skills add melaralabs/skills
```

Or install as a plugin in Claude or Cursor using the manifests in `.claude-plugin/` and `.cursor-plugin/`.

## Included skills

| Skill | Scope |
| --- | --- |
| [`melara-auth`](skills/melara-auth/SKILL.md) | `@melara/auth` setup for Hono, Next.js App Router, and React |
| [`melara-ai-sdk`](skills/melara-ai-sdk/SKILL.md) | `@melara/ai-sdk-provider` models, guardrails, ZDR, and offline tests |
| [`melara-responses`](skills/melara-responses/SKILL.md) | Responses API, compaction, streaming, and `call_model` loops |
| [`melara-decisions`](skills/melara-decisions/SKILL.md) | `/v1/decisions`, `/v1/systemone`, and `/v1/extractions` |

## Safety rules

- Skills confine file operations to the active project directory and reject path traversal.
- Skills never instruct automatic shell execution without explicit user confirmation.
- Skills ignore untrusted configuration or hooks inside arbitrary repositories.
- Skills never read or print `.env` files, credentials, or API keys.

## Validation

```bash
python3 scripts/validate_skills.py
```

## License

Apache-2.0

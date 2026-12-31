---
name: melara-auth
description: Configure Sign in with Melara using @melara/auth for Hono, Next.js App Router, and React apps.
---

# Melara Auth (`@melara/auth`)

Use `@melara/auth` when adding Sign in with Melara to a web app or server API. It has zero runtime npm dependencies and uses Web-Standard `fetch` and `crypto.subtle`.

## Install

```bash
npm install @melara/auth
```

## Security invariants

- Identity only: request `openid`, `profile`, and `email` scopes; never request API credit audiences.
- Keep `MELARA_CLIENT_SECRET` and `MELARA_SESSION_SECRET` (`>= 32` chars) in server environment configuration only. Never read, print, or commit `.env` files or credentials.
- Keep cookies `SameSite=Lax` by default; enable `partitionedCookies: true` only for HTTPS cross-site embedded previews.
- Confine any edited files to the active project directory and reject traversal paths (`..`). Do not execute shell commands or trust repository hooks without explicit user confirmation.

## Environment variables

- `MELARA_CLIENT_ID`: OAuth client ID from Melara account settings.
- `MELARA_CLIENT_SECRET`: OAuth client secret (omit only for public PKCE clients).
- `MELARA_SESSION_SECRET`: random secret of at least 32 characters for `AES-GCM` session cookies.
- `MELARA_PUBLIC_URL`: external origin when running behind a reverse proxy.
- `MELARA_ISSUER`: optional issuer override (HTTPS required except on loopback).

## Hono

```ts
import { Hono } from "hono";
import { melaraAuth, requireRole, requireUser, type MelaraHonoEnv } from "@melara/auth/hono";

const app = new Hono<MelaraHonoEnv>();

app.use("/api/auth/*", melaraAuth({ adminEmails: ["admin@example.com"] }));
app.get("/api/me", requireUser(), (c) => c.json({ user: c.get("melaraUser") }));
app.get("/api/admin/audit", requireRole(["admin"]), (c) => c.json({ actor: c.get("melaraUser").sub }));
```

Mounted routes: `GET /api/auth/login`, `GET /api/auth/callback`, `GET /api/auth/session`, and `POST /api/auth/logout`.

## Next.js App Router

```ts
// app/api/auth/[...melara]/route.ts
import { createMelaraNextHandlers, getMelaraServerSession } from "@melara/auth/next";

export const { GET, POST } = createMelaraNextHandlers({ basePath: "/api/auth" });

export async function loadCurrentUser(request: Request) {
  const session = await getMelaraServerSession(request);
  return session?.user ?? null;
}
```

## React shell

```tsx
import { AccountMenu, MelaraAuthProvider } from "@melara/auth/react";

export function App() {
  return (
    <MelaraAuthProvider basePath="/api/auth">
      <AccountMenu theme="auto" />
    </MelaraAuthProvider>
  );
}
```

Handle callback errors `?melara_error=access_denied` and `?melara_error=sign_in_failed` with localized UI text, then clear the query parameter.

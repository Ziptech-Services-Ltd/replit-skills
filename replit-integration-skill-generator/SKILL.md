---
name: replit-integration-skill-generator
description: Generate a reusable Replit integration SKILL.md (such as SSO, PayPal, Stripe, email, video, webhooks, or third-party APIs) from an existing Replit app or from scratch. Strips all app-specific branding and business logic, inventories all Replit Secrets and Configurations with secure user-input workflows, and adds Replit-specific runtime and deployment guidance. Excludes general non-integration skills and live tenant or deployment changes.
---

# Replit Integration Skill Generator

Create a standalone, reusable `SKILL.md` for a single external integration so it can be dropped into any Replit project. When run inside an existing Replit app, extract the real integration mechanics while stripping every project-specific term, identifier, and business workflow.

A request to generate a skill does not authorize changing a live external account, rotating credentials, calling write APIs, or publishing the app. Inspect code and configuration read-only, and never copy real secret values into the generated file.

## 1. Scope the integration and inspect the app

1. **Name the exact integration and its boundaries.** Define what the skill covers (for example, PayPal server-side checkout and webhooks, or workforce OIDC SSO) and list adjacent integrations it explicitly excludes (for example, subscriptions, client-only buttons, or customer IAM).
2. **Inspect the current Replit app** (when extracting from an existing project):
   - Locate integration code: backend clients, routes, callbacks, webhook receivers, auth/session middleware, and installed SDK versions.
   - Scan all environment references (`process.env.*`, `os.environ`, config modules, `.replit`) used by the integration.
   - Inspect configured Replit Secrets and Configurations **by key name and presence only**. Never print, log, or embed actual secret values, tokens, webhook HMACs, or account credentials.
   - Check routing, proxy, and publishing configuration to see what the integration depends on in both testing and published environments.
3. **If generating from scratch**, base the contract on the provider's official documentation and follow the same secret-classification and Replit-runtime rules below.

## 2. Strip all app-specific terms

The generated skill must read cleanly in any colleague's Replit project without referencing the source app. Apply this filter to every section, route, table, and code snippet:

| Found in source app | Action in generated `SKILL.md` |
| --- | --- |
| App or company name, branding, UI copy | Remove. Refer neutrally to "the target Replit app." |
| Real domains, preview hosts, tenant/account IDs, sender emails | Remove. Replace with runtime derivation or angle-bracket patterns such as `https://<actual-app-host>/...` and state that placeholders are patterns to replace, never values to save. |
| App-specific database tables, domain models, roles, admin allowlists, onboarding or business workflows | Remove. Instruct the implementing agent to adapt to the target app's existing framework, authentication, and data model. |
| Source-app route paths | Replace with clean neutral defaults (for example, `/api/<provider>/webhook`, `/auth/<provider>/callback`) and instruct the agent to reuse existing route conventions when present. |
| Unrelated integrations or features in the same repo | Omit completely and exclude them in the frontmatter `description`. |
| Framework-locked assumptions | Keep the procedure framework-agnostic; when showing a concrete snippet (such as Express or Python), label it as an example and tell the agent to match the target app's runtime and installed SDK major version. |

## 3. Specify all Replit Secrets and Configurations

Every environment variable the integration uses must appear in the generated skill's **Configure Replit Secrets and Configurations** section, classified into one of three buckets:

### A. User-supplied Replit Secrets (ask the user securely)

Credentials the user owns in the external provider (API keys, client secrets, client/tenant IDs, signing secrets copied from a dashboard).

Include a table with these columns:

| Secret key | Required | Value to supply | Where to find or create it |
| --- | --- | --- | --- |
| `<PROVIDER_KEY>` | Yes / Optional | Exact credential type (for example, Client Secret **Value**, not Secret ID). | Exact provider portal navigation path + official docs link. |

Include these exact collection rules in the generated skill:
- **Check presence first** without printing values; reuse valid existing entries.
- **Request only missing or invalid keys** from this exact list using Replit's native secure secret-input / Secrets creation capability (discover the available native tool; never invent a tool name).
- **Never ask for secrets in ordinary chat.** Include a short, direct prompt template naming the exact missing keys and pointing to the lookup table.
- **Manual fallback:** If no native secret-input tool is available, direct the user to **Tools → Setup → Secrets → New Secret**, enter each key and value, and confirm completion without pasting values into chat.

### B. Agent-generated or provider-returned Replit Secrets (never ask the user)

Secrets the agent can generate cryptographically (such as a session signing secret of at least 32 random bytes) or retrieve from the provider's API during setup (such as an API-generated webhook HMAC).

Include these exact rules in the generated skill:
- Mark them explicitly as **never ask the user to supply, generate, copy, paste, or approve**.
- Generate or capture the value inside a secure execution context and persist it directly to Replit Secrets without printing it to chat, shell logs, or files.
- Prefer create-if-absent behavior; preserve valid existing values rather than rotating them incidentally.
- **Capability-failure fallback:** If automated Replit secret storage is unavailable, report the limitation clearly and continue independent work—do not ask the user to invent a system secret, save a placeholder, or claim success.

### C. Replit Configurations and derived settings (non-secret)

Non-sensitive settings (such as sender mailbox, sandbox/live mode flag, webhook URL, or OAuth redirect URI).

- Store non-secret settings in Replit **Configurations** (not Secrets), or derive them automatically from Replit's trusted development/published origin.
- Never add derived URLs or non-secret configuration to the user's secret-input form.
- Never derive trusted callback or webhook URLs from an untrusted browser `Host` header.

### Mandatory Replit Secrets hygiene to include

Every generated integration skill must state:
1. **Individual updates only:** Add or update named entries individually—Replit's bulk JSON/`.env` editor replaces the entire set.
2. **Development vs. Published:** Check **Publishing → Adjust settings → Production app secrets** (and production Configurations) separately; development values do not automatically prove production readiness. Use independent generated secrets (like session keys) and matching live/sandbox credentials per environment.
3. **Zero leakage:** Keep secrets out of source code, `.replit`, committed `.env` files, frontend variables (`VITE_*`, `NEXT_PUBLIC_*`), browser storage, logs, screenshots, and handoffs.
4. **Presence-only verification:** Include a short, safe check that reports only `set` or `missing` per key name—never values.

## 4. Add Replit-specific integration guidance

Include the items below that apply to the target integration—omit sections that do not apply:

- **Server runtime requirement:** State clearly when secret-bearing API calls, OAuth token exchanges, or webhook receivers require a server-capable Replit deployment rather than a static deployment.
- **Environment origins and URLs:** Document testing (`https://<actual-development-host>/...`) and published (`https://<actual-published-or-custom-host>/...`) callback or webhook URLs, noting that login/callback cookies do not cross hosts and that dev processes must be restarted (and published apps republished only within user authorization) after secret changes.
- **Routing and SPA fallback:** Require backend integration routes (callbacks, webhooks, APIs) to be mounted ahead of any frontend catch-all so the published router does not serve SPA HTML at a callback or webhook path.
- **Reverse proxy and cookies (for auth/SSO):** Configure proxy trust for Replit's TLS termination, use `HttpOnly`, `Secure`, `SameSite=Lax` cookies for top-level GET callbacks, and require a persistent shared session store in production (warn that in-memory stores like Express `MemoryStore` lose transactions on restart and fail across instances).
- **Webhooks:** Exempt the webhook receiver from browser-session and browser-CSRF middleware while enforcing provider signature verification (constant-time comparison), bounded request sizes, and idempotent handling. When webhook side effects are optional, instruct the skill to ask the user once what should happen on delivery with a safe default (authenticate and return HTTP 200 without side effects).
- **SDK and version hygiene:** Recommend maintained official libraries and instruct the implementing agent to inspect installed major versions before writing code.

## 5. Structure the generated `SKILL.md`

Save the skill to `.agents/skills/<skill-name>/SKILL.md` (present it as an asset when working in a conversation, and offer to save it to the library when appropriate). Follow these format rules:

- **Frontmatter:**
  - `name`: lowercase letters, numbers, and hyphens only, max 64 characters, identical to the folder name (for example, `setup-paypal-checkout`).
  - `description`: max 1024 characters, naming concrete triggers and explicit exclusions. Wrap in double quotes if it contains `:` or `#`.
- **Recommended section order** (keep under 500 lines; move large schemas to `references/`):
  1. `# <Integration> for Replit` — one-paragraph goal, reusability rule, and authorization boundary.
  2. `## 1. Inspect the target app and scope` — what to check before editing, runtime requirements, and default vs. requested feature scope.
  3. `## 2. Prepare the external provider` — portal/dashboard prerequisites (permissions, webhook/callback registration, sandbox vs. live accounts) with official doc links.
  4. `## 3. Configure Replit Secrets and Configurations` — the three-bucket tables, secure user-input workflow, dev vs. production rules, and presence-only check.
  5. `## 4. Implement or verify the integration` — server-side API/protocol flow, security/validation rules, and Replit routing/session/webhook specifics.
  6. `## 5. Verify and hand off` — build/type checks, focused behavior tests (distinguishing mocked checks from live verification), a `Symptom | First checks` troubleshooting table, and a sanitized handoff checklist reporting variable names and statuses only.

## 6. Final audit before delivering the skill

Verify every item before presenting the generated `SKILL.md`:

- [ ] **Zero app-specific leaks:** No source-app brand names, custom domains, tenant/account IDs, emails, database tables, roles, or business workflows remain.
- [ ] **Zero secret values:** No real keys, tokens, passwords, or partial credentials appear anywhere in the file.
- [ ] **Complete Replit Secrets & Configurations contract:** Every env var is listed with its exact key name, Replit location (Secrets vs. Configurations), source (user-supplied, agent/provider-generated, or derived), and portal lookup instructions.
- [ ] **Secure user-input workflow:** Missing user-supplied secrets are requested via Replit's secure Secrets input (never chat), with a manual **Tools → Setup → Secrets** fallback and separate Production secrets reminder.
- [ ] **Replit-specific coverage:** Dev vs. published environments, server runtime, routing/proxy behavior, and bulk-editor warning are addressed where applicable.
- [ ] **Valid skill format:** Frontmatter `name` matches folder name, `description` names triggers and exclusions, and total length stays under 500 lines.

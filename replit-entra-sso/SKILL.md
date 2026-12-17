---
name: Setup Entra SSO
description: Set up Microsoft Entra ID single sign-on for a Replit-hosted web app, including app registration, Replit development and production secrets, server-side OIDC, sessions, login, logout, and verification. Use for workforce Entra SSO; excludes Replit workspace SSO, customer External ID, and unrelated Microsoft integrations.
---

# Entra SSO for Replit

Implement Microsoft Entra ID workforce sign-in using a confidential server-side web client, OpenID Connect authorization-code flow, PKCE S256, and an application session. Keep the work limited to SSO and the configuration required to run it. Adapt to the target application's framework, routes, and access policy; never introduce another application's branding, identifiers, domains, or business features.

## Establish the target configuration

Inspect the actual authentication code, dependency versions, session store, route mounting, and Replit publishing configuration before editing. Treat previous handoffs as context, not proof of the current implementation.

Determine the tenant, app registration, testing origin, published origin, callback path, signed-out page, and which users should have access. Reuse working conventions. For a new integration, use `/auth/login`, `/auth/callback`, `/auth/logout`, and `/api/me`, with a public `/login` page. Use a single workforce tenant unless the user explicitly requests a different account model.

Proceed with code and configuration templates while missing values are obtained. Request only missing non-secret decisions. Have the owner enter credentials directly into Replit Secrets or an available secure secret-input interface, never ordinary chat. A request to write a guide or skill does not authorize changing a live tenant or deployment.

Use a maintained OIDC library compatible with the runtime. With Node/Express, inspect the installed `openid-client` major version: v5 uses `Issuer.discover`, `Client`, and `generators`; v6 has a different API. Do not combine examples across majors or install v5 merely to reuse old code. Consult the [library's own documentation](https://github.com/panva/openid-client) for the selected version. Keep existing framework-native authentication when it already provides the required flow.

## Configure Microsoft Entra

1. In the intended tenant, open **Entra ID → App registrations**. Reuse the designated registration or create one with a neutral name chosen for this application. Select accounts in this organizational directory only for a single-tenant app. Record the **Directory (tenant) ID** and **Application (client) ID**; the app's object ID is not its client ID. See [Microsoft's registration instructions](https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-register-app).
2. Under **Authentication**, add the **Web** platform. Register each exact HTTPS callback URL the app will use, including testing and published hosts. This is a server-side confidential client even if its UI is React. Do not enable implicit grants or public-client flows for this design.
3. Under **Certificates & secrets**, create a client secret if the selected registration needs one. Put its **Value**, not its secret ID, into `ENTRA_CLIENT_SECRET`. Record its expiry for rotation; the value is displayed only when created. Preserve a working credential rather than rotating it incidentally.
4. Request `openid profile email` for sign-in. Do not add Graph `User.Read`, directory permissions, or `offline_access` solely for SSO. Additional permissions and refresh tokens require an actual application feature. Tenant consent policy may require an administrator to grant consent. See [Microsoft's scope documentation](https://learn.microsoft.com/en-us/entra/identity-platform/scopes-oidc).
5. Preserve the intended access restriction. If the organization uses **Enterprise applications → Properties → Assignment required**, ensure intended users or groups are assigned under **Users and groups**. Do not grant every tenant user application administrator access merely because sign-in succeeds.
6. If returning to the app after logout, register that exact absolute URL as an allowed redirect URI too. A **front-channel logout URL** is a separate endpoint that clears a session and returns HTTP 200; configure it only when implementing that feature, not as a substitute for the post-logout destination. See [Microsoft's logout behavior](https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols-oidc#send-a-sign-out-request).

Use the tenant-specific authority `https://login.microsoftonline.com/{ENTRA_TENANT_ID}/v2.0` and its discovery document. Do not use `common` or `organizations` for a single-tenant implementation.

## Set up Replit secrets

Keep existing variable names when integrating an established implementation; otherwise use this contract. Treat the URL examples below as patterns to replace, never working defaults.

| Variable | Required | Value and handling |
| --- | --- | --- |
| `ENTRA_TENANT_ID` | Yes | Directory tenant GUID for the workforce tenant. |
| `ENTRA_CLIENT_ID` | Yes | Application client GUID from the same registration. |
| `ENTRA_CLIENT_SECRET` | Yes for this client-secret flow | Actual secret value from that registration; server-only. |
| `ENTRA_REDIRECT_URI` | Yes | Exact callback for the running environment, e.g. `https://app.example.com/auth/callback`. |
| `SESSION_SECRET` | Yes | Independently generated cryptographically random secret containing at least 32 bytes of entropy; server-only. Keep stable across restarts and identical across instances of one environment. |
| `ENTRA_POST_LOGOUT_REDIRECT_URI` | Optional | Registered absolute HTTPS signed-out destination, e.g. `https://app.example.com/login`. Omit when unused. |
| Session-store connection variable | If needed | Reuse the app's store configuration, such as `DATABASE_URL` or `REDIS_URL`. Add only the connection actually required; treat credentials as secrets. |
| Existing access-policy variables | If used | Preserve the app's policy inputs. `ENTRA_ADMIN_EMAILS` is an application-specific legacy allowlist, not an Entra requirement or a reason to build admin management. |

In Replit, open **Tools → Setup → Secrets**, then add each credential using **New Secret**. Non-sensitive IDs and URLs can use **Configurations** in the same tool. Check **Publishing → Adjust settings → Production app secrets** separately, and use testing/published configuration overrides for environment-specific URLs. These controls and environment-variable behavior are documented in [Replit Secrets](https://docs.replit.com/core-concepts/project-editor/app-setup/secrets).

Add or update named entries individually. Replit's bulk JSON/`.env` editor replaces the existing set, so do not paste an SSO-only block over unrelated entries. Do not store secrets in `.replit`, committed `.env` files, frontend variables such as `VITE_*` or `NEXT_PUBLIC_*`, browser storage, or generated documentation. Use the existing secure mechanism to generate and save `SESSION_SECRET` without displaying its value in transcripts.

Configure the two environments deliberately:

| Environment | Callback | Checks |
| --- | --- | --- |
| Replit testing/development | `https://<actual-development-host>/auth/callback` | Register the actual development URL; begin sign-in on that same host. |
| Published app | `https://<actual-published-or-custom-host>/auth/callback` | Register the published URL; use published credentials/configuration and HTTPS cookies. |

The callback must match the Entra registration and the value sent during both authorization and code exchange, including path case and trailing slash. Start login on the callback's host: a session cookie created on a development host is not sent to a different published host. If multiple domains serve the app, choose a canonical authentication origin or explicitly configure each supported origin; do not derive a trusted callback from an arbitrary `Host` header.

Restart the development process after configuration changes. Apply the published environment settings and republish/restart within the user's deployment authorization. Do not assume changed development values are active in production. Use a server-capable deployment for this design; a purely static deployment cannot keep the client secret or run the callback exchange.

Check only presence and validity, never print environment values. For Node, this presence check is safe to run in the intended environment:

```js
const required = [
  "ENTRA_TENANT_ID", "ENTRA_CLIENT_ID", "ENTRA_CLIENT_SECRET",
  "ENTRA_REDIRECT_URI", "SESSION_SECRET",
];
for (const key of required) {
  console.log(`${key}: ${process.env[key]?.trim() ? "set" : "missing"}`);
}
```

Also validate URL scheme/origin/path and required configuration in server code. Do not use a fixed development session-secret fallback in a deployed app. A successful presence check does not validate credentials or prove sign-in works.

## Implement the sign-in flow

Use the library's verification mechanisms rather than manually decoding a JWT and trusting its contents. The protocol requirements follow [Microsoft's authorization-code flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-auth-code-flow).

1. **Login:** Navigate the browser to the local login endpoint using a full-page link or redirect. Generate fresh `state`, `nonce`, and a PKCE verifier/challenge for each attempt. Store the verifier, expected values, creation time, and safe return path in the server session. Save the session before redirecting to Entra. Request `response_type=code`, PKCE S256, and a top-level GET callback (`response_mode=query`) for the cookie design below.
2. **Callback:** Require a matching, unexpired login transaction. Exchange the code server-side using the client secret and the identical redirect URI. Validate state, nonce, PKCE, ID-token signature, issuer, audience, and expiry through the library. Reject missing transactions, replay, and wrong-tenant tokens. Consume temporary login state on success or failure; let the user restart cleanly after denial or cancellation.
3. **Identity and access:** Build identity only from validated claims. Use `(tid, oid)` for stable workforce identity across applications, or `(iss, sub)` for application-scoped identity. Email and display name may be absent or change; they are not stable authorization keys. Keep the target app's existing authorization gate and fail closed on missing required policy configuration. Do not create roles, user-management screens, or a new admin database as part of SSO. See [Microsoft's claims reference](https://learn.microsoft.com/en-us/entra/identity-platform/id-token-claims-reference).
4. **Session:** Regenerate the session identifier after successful authentication and authorization, set the minimal user identity, save the session, and only then redirect to the saved local destination. Retain an ID token server-side only if the chosen logout library needs it. Do not retain access/refresh tokens for an integration that never uses them.
5. **Protected requests:** Enforce authentication on the server for protected pages and APIs. APIs return 401 when unauthenticated and 403 when authenticated but denied by policy; a frontend redirect alone is insufficient. An identity endpoint such as `/api/me` returns only the required user fields, never tokens. Keep the login page, necessary auth endpoints, assets, and intended public routes accessible without creating a redirect loop.
6. **Logout:** Destroy the local session and clear its cookie with matching path/domain settings, then redirect to the discovered Entra end-session endpoint using the library. Supply a registered absolute `post_logout_redirect_uri` only when configured. If provider logout cannot be built, local logout still completes and uses a safe local signed-out page. Do not promise logout will force a password prompt next time.

Accept `returnTo` only as a safe same-origin path. Reject absolute URLs, protocol-relative `//` URLs, backslashes, control characters, malformed encoding, and authentication-loop destinations; resolve against the configured origin and verify it stays there. Validate again when consuming a stored return path and fall back to `/` or the app's known home page. Preserve the application's CSRF protection for state-changing requests and its logout method convention.

For an existing email/UPN allowlist, preserve exact normalized matching and deny empty or unmatched lists; do not expand it to domain-wide matching. Explain that claim changes and guest UPNs can affect matching, and do not introduce an email-based permission system into a new app. Revocation behavior follows the existing access policy; do not claim removing an entry instantly invalidates established sessions unless implemented.

## Make sessions work on Replit

For Express, configure session middleware before the authentication routes. Use `resave: false`, `saveUninitialized: false`, `httpOnly: true`, a finite session lifetime, and a host-scoped cookie with a path covering login and callback. For the GET callback above, use `sameSite: "lax"`; `strict` can lose the login cookie on the return from Microsoft. Do not switch to `form_post` without revisiting cross-site cookie requirements.

Set `secure: true` on published HTTPS apps and configure proxy trust for the actual Replit proxy topology. `app.set("trust proxy", 1)` is suitable only when one trusted proxy hop accurately describes that topology. Use a shared persistent session store for production, with appropriate expiry and the same signing secret across instances. Express MemoryStore is for local development and loses login transactions on restarts; it cannot support autoscaling. See the [Express session documentation](https://expressjs.com/en/resources/middleware/session/).

Ensure the Replit router sends the actual authentication paths and identity API to the backend on the intended public host. A SPA fallback must not turn `/auth/callback` into an HTML page. Inspect the deployed routing rather than assuming a development proxy applies in production. Test in a top-level browser tab if an embedded preview blocks Microsoft sign-in.

## Verify and hand off

Run the target project's relevant build/type checks and focused authentication tests. Test the behaviors changed rather than merely asserting that configuration strings exist:

- An unauthenticated protected API request returns 401; a permitted account completes login and can access it.
- An authenticated account denied by the access policy gets 403; a wrong-tenant token never creates a session.
- Missing or mismatched state/nonce, expired login transactions, invalid tokens, and callback replay fail without granting access.
- Malicious return paths cannot redirect off-site; a legitimate protected return path works.
- Logout removes local access, and session expiry behaves as configured.
- Development and published login each work from their own host; the published cookie and session store work across the deployment's instances.

Perform a real browser login/logout with an authorized test account when available. Never report a real sign-in, Entra portal change, or production check as completed based only on mocked tests, discovery, or local environment presence. If credentials or tenant access are unavailable, finish the code and give the exact remaining registration/secrets steps and the unverified checks.

| Symptom | First checks |
| --- | --- |
| `AADSTS50011` / redirect mismatch | Exact registered callback, environment override, actual path and trailing slash. |
| Invalid client credential | Secret **value** versus ID, expiry, matching tenant/client registration, stale published settings. |
| Missing authentication session | Login and callback hosts differ, cookie policy, proxy trust, save-before-redirect, restart, or non-shared store. |
| Callback is 404 or serves the SPA | Backend route mounting and Replit path routing. |
| Consent or assignment error | Requested scopes, tenant consent policy, enterprise-app assignments. |
| Sign-in succeeds but access is denied | Existing app authorization and validated identity; do not widen permissions to hide the error. |
| Works in testing, fails when published | Published secret/configuration values, HTTPS cookies, callback registration, production session store. |
| Logout stops on Microsoft's page | Missing or unregistered post-logout destination; distinguish it from front-channel logout. |

Log sanitized failure categories and provider error/correlation identifiers only. Exclude credentials, authorization codes, tokens, cookies, callback query strings, and full identity claims from logs and handoffs.

Finish with the implemented routes, variable **names** and presence status, registered URL list, test results, and any remaining owner action. Keep the deliverable about Entra SSO only.

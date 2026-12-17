---
name: Setup Entra External ID
description: Connect a Replit web app to an existing Microsoft Entra External ID app registration for customer sign-in and SSO. Automatically generate and store the customer session secret, request only missing user-supplied Entra values, create Replit secrets, verify user flows, and implement OIDC, sessions, and logout. Excludes workforce SSO, workforce B2B guest access, and legacy Azure AD B2C migrations.
---
# Entra External ID for Replit

Implement customer authentication using Microsoft-hosted Entra External ID pages, a confidential server-side web client, OpenID Connect authorization-code flow with PKCE S256, and an application session. Enable reuse of the External ID browser session for ordinary sign-in. Keep this skill self-contained and limited to authentication; do not copy another application's branding, tenant values, roles, onboarding journeys, or business features.

**Agent-owned configuration:** Generate and persist `CUSTOMER_SESSION_SECRET` automatically during setup when it is missing. Never ask the user to supply, generate, copy, paste, or approve a newly generated value for this key, and never include it in a secret-request form. Reuse an existing valid value. The user supplies Entra-issued credentials; the agent owns session-secret generation and storage.

**Exact user-input contract:** Request secret values only for `EXTERNAL_ID_TENANT_ID`, `EXTERNAL_ID_CLIENT_ID`, `EXTERNAL_ID_CLIENT_SECRET`, and `EXTERNAL_ID_TENANT_SUBDOMAIN`. Request only missing or invalid entries from this list. All secret forms, fallback instructions, and setup checklists must follow this boundary. Derive authority and application URLs from trusted configuration; they are not additional user-supplied secrets.

## Establish the target

Assume the user has already created the external tenant and app registration and can supply their details as Replit secret values. Start by connecting that registration; do not begin with a tenant/app creation walkthrough, create a replacement registration, or rotate its credentials. If the user later says a prerequisite is missing, explain the specific prerequisite and continue work that does not depend on it.

Inspect existing authentication code, dependency versions, route mounting, session storage, and Replit publishing configuration. Preserve working framework conventions. Identify testing and published origins, allowed customer sign-in methods, and whether customer registration is public or access is restricted. Then carry out the secret collection and creation workflow below; do not stop at handing the user an environment-variable table.

Verify that the supplied registration belongs to an **external tenant** for customer identity and access management. A workforce tenant with guest users is a different integration. Use the designated customer registration and directory. Ask only for missing decisions or values; continue code preparation while the user completes secure input.

For cross-app SSO, identify the participating apps and use the same external tenant and authentication domain consistently. Each app still owns its session, callback URLs, credentials, and access policy. Do not share application session cookies or signing secrets across apps merely to achieve SSO. Microsoft describes the identity-provider session requirements in [External ID SSO features](https://learn.microsoft.com/en-us/entra/external-id/customers/concept-supported-features-customers#single-sign-on).

Use an existing supported authentication library when possible. For Node/Express, `@azure/msal-node` with `ConfidentialClientApplication` is an appropriate starting point; a compatible OIDC library is also valid. Follow documentation for the installed version and external-tenant configuration. Do not copy a workforce authority, legacy B2C policy URLs, or a Graph integration from a sample. See [Microsoft's Node/Express integration](https://learn.microsoft.com/en-us/entra/identity-platform/tutorial-web-app-node-sign-in-sign-out).

## Verify the existing registration and user flow

1. Use the tenant and client IDs supplied through Secrets. If the user needs help finding them, direct them to their existing registration's **Overview** using the lookup table below. Verify single-tenant customer configuration from available evidence; do not claim portal settings were checked from IDs alone.
2. Confirm **Authentication → Web** contains the exact HTTPS callback for each environment. If a URI is missing, give the user the exact URL to add to that existing registration, or apply the change through an available authorized tool. The backend redeems the code even when the frontend is a SPA; do not register this secret-bearing client as a public SPA or enable implicit grants for this flow.
3. Request the existing client secret **Value**, not its ID, through secure input. A previously issued value cannot be retrieved from the portal after its initial display. If it was not saved or has expired, explain how the user can create a new client secret on the same registration; do not delete other credentials or create a new app. See [Microsoft's client-secret instructions](https://learn.microsoft.com/en-us/entra/identity-platform/howto-create-service-principal-portal#option-3-create-a-new-client-secret).
4. Check the intended sign-up/sign-in flow under **Entra ID → External Identities → User flows**, including requested methods and attributes. If absent or incomplete, identify the missing configuration and provide the relevant [user-flow setup steps](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-user-flow-sign-up-sign-in-customers). Add federated providers only when requested and configured; a customer entering a work email is not proof of federation to their employer's Microsoft 365 account.
5. Verify the existing registration appears in that flow's **Applications**. If missing, direct the user to **Add application** and select it. This association is required. An app can belong to one user flow; a flow can serve multiple apps. Record the association in the setup handoff, not as a fabricated B2C policy parameter. See [associate an application](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-user-flow-add-application).
6. Configure the identity scopes needed for sign-in, normally `openid profile email`, and satisfy tenant consent requirements. Do not add Graph profile reads/writes, user deletion permissions, or a client-credentials Graph flow for basic login. Check SDK-added scopes before claiming refresh tokens are disabled; request or retain refresh capability only when needed.
7. Verify the absolute post-logout destination is registered if the app should return to its own signed-out page; provide the exact missing URL when needed. A front-channel logout endpoint is separate: implement one only when coordinated logout is required, including the provider's validation and response requirements.

Use the supported combined sign-up/sign-in page by default. If a separate create-account entry is needed, verify the tenant and SDK's current support before using a parameter such as `prompt=create`; never rely on UI hints to authorize registration. For invitation-only apps, preserve server-side eligibility checks before granting application access even if the provider permits a directory account to be created.

## Request values and create Replit secrets

Perform this workflow when setting up the target app. Use the five secret keys below and preserve valid existing entries. Create the system-generated secret automatically, and request only the four user-supplied values. Angle-bracket values are patterns to replace, never values to save.

### System-generated secret — never ask the user

| Replit secret key | Handling |
| --- | --- |
| `CUSTOMER_SESSION_SECRET` | Generate at least 32 cryptographically random bytes and automatically persist the encoded value in Replit Secrets. Never include this key in user input. Reuse a valid existing value; keep it stable across restarts and identical across instances of this app/environment. Follow the automatic procedure below. |

### User-supplied secrets — ask for these four values only

Show the relevant rows when requesting missing values or when the user needs help. In the Entra admin center, first switch to the existing **external tenant**, then open **Entra ID → App registrations → the existing app** for the registration settings below.

| Replit secret key | Where to find or obtain the value |
| --- | --- |
| `EXTERNAL_ID_TENANT_ID` | App registration **Overview → Directory (tenant) ID**, also available in the external tenant overview. Copy the GUID. |
| `EXTERNAL_ID_CLIENT_ID` | App registration **Overview → Application (client) ID**. Copy this GUID, not the Object ID. |
| `EXTERNAL_ID_CLIENT_SECRET` | The **Value** saved when the credential was created under **Certificates & secrets → Client secrets**. If unavailable/expired, use **New client secret**, choose expiry, and copy its value immediately into secure input. The Secret ID and masked portal display are not usable values. |
| `EXTERNAL_ID_TENANT_SUBDOMAIN` | External tenant **Entra ID → Overview → Primary domain**. For `<tenant-subdomain>.onmicrosoft.com`, use only `<tenant-subdomain>`, not the tenant's display name. See [find tenant details](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-create-external-tenant-portal#get-the-external-tenant-details). |

### Derived configuration — no additional secret-value questions

- Derive the standard authority host as `<EXTERNAL_ID_TENANT_SUBDOMAIN>.ciamlogin.com`. Preserve an already configured, verified custom authentication domain when applicable.
- Derive the callback from the trusted Replit environment origin and implemented callback path, normally `https://<actual-app-host>/auth/external-id/callback`.
- Derive the post-logout destination from that origin and the app's signed-out page, normally `https://<actual-app-host>/login`.
- Keep these settings as server configuration. If existing code requires `EXTERNAL_ID_AUTHORITY_HOST`, `EXTERNAL_ID_REDIRECT_URI`, or `EXTERNAL_ID_POST_LOGOUT_REDIRECT_URI` environment entries, populate them automatically with the derived values; do not add them to the user-input list. Show the exact callback/logout URLs for registration in Entra.
- If an origin or custom-domain choice is unresolved, ask a non-secret configuration question or mark that configuration pending. Do not invent a production hostname or ask the user to supply another secret value.
- Reuse the app's existing session-store connection. If storage is missing, use an available authorized platform integration to provision it automatically or report the infrastructure prerequisite separately; do not add database/cache credentials to this skill's secret questionnaire.

### Carry out secret collection and creation

1. Inspect only required key names and presence/validity status in the target environments. Do not print values or ask the user to re-enter valid values already available. Separate user-supplied Entra values from derived settings and agent-generated secrets. Run the automatic session-secret procedure below independently of user input.
2. Discover and use the Replit environment's native Secrets creation/request capability when available. Build its field list exclusively from the missing/invalid subset of `EXTERNAL_ID_TENANT_ID`, `EXTERNAL_ID_CLIENT_ID`, `EXTERNAL_ID_CLIENT_SECRET`, and `EXTERNAL_ID_TENANT_SUBDOMAIN`. Explain where each requested value comes from. Do not include `CUSTOMER_SESSION_SECRET`, authority hosts, redirect URLs, or connection strings. Do not invent a tool name or treat a normal chat questionnaire as a secure secrets form.
3. Use this request, omitting any already-valid fields: **“Please enter these four values from your existing Entra External ID setup in the secure Replit Secrets fields: EXTERNAL_ID_TENANT_ID, EXTERNAL_ID_CLIENT_ID, EXTERNAL_ID_CLIENT_SECRET, and EXTERNAL_ID_TENANT_SUBDOMAIN. I’ll generate and save CUSTOMER_SESSION_SECRET automatically and derive the authority host and app URLs. The table explains where to find each Entra value.”** Adjust “four” to the actual missing count; skip the request entirely when all four are valid. Never ask for credentials in ordinary chat.
4. Create the missing secret entries through the native capability and save the user-supplied, derived, and generated values. If secure submission creates the entries itself, verify that result rather than creating duplicates. Stage pending fields if supported, but never save dummy credentials, masked strings, or example URLs to make configuration appear complete. Request changes only for missing/invalid values; preserve unrelated secrets and do not rotate an existing session key.
5. If no native secret-write/request capability exists, manual **Tools → Setup → Secrets → New Secret** instructions may be used for user-supplied Entra values only. Have the user enter those values there and report completion, not paste them into chat. Do not apply this fallback to `CUSTOMER_SESSION_SECRET`; follow its capability-failure handling below. Continue independent code work while waiting; do not claim entries were created until verified or explicitly mark creation as user-reported.
6. Check **Publishing → Adjust settings → Production app secrets** separately. Configure matching production credentials and production URLs, and use a separate session signing secret for testing versus production. Add/update named entries individually; Replit's bulk JSON/`.env` editor replaces the existing set. See [Replit Secrets](https://docs.replit.com/core-concepts/project-editor/app-setup/secrets).
7. After submission, verify required keys are present and structurally valid without exposing values. Report each as existing, created, updated, invalid, or still awaiting input, distinguishing testing from production and confirmed from user-reported status. Continue with discovery and login checks; presence alone does not prove the credential works.

### Automatically generate and persist the session secret

1. Check `CUSTOMER_SESSION_SECRET` in each target environment without displaying it. Preserve a valid existing secret. If one is present but invalid, report that condition rather than silently rotating it or requesting a replacement value from the user.
2. For a missing value, generate at least 32 bytes with the runtime's cryptographic generator, for example Node's `crypto.randomBytes(32).toString("hex")` or Python's `secrets.token_hex(32)`. Keep the result in the secure execution context and pass it directly to an available native Replit secret-write capability. Do not print it with a shell command, return it in chat, or write it to a tracked file.
3. Save it under `CUSTOMER_SESSION_SECRET` automatically as part of the authorized setup, with no separate user input or routine confirmation. Prefer create-if-absent behavior; if another process populated the key, preserve that value rather than overwriting it. Use independent values for testing and production, with one stable value shared by instances within each environment.
4. Verify persistence through a successful secret-store result and, where available, a presence-only check in the target runtime. A temporary environment variable or local `.env` file does not count as creating a Replit secret. Restart/reload the app within the authorized scope so it reads the stored value. Never generate a fresh key on each startup or request.
5. If the environment lacks an authorized automated secret-write path, report **“Automatic session-secret storage is unavailable in this environment; this setup step remains incomplete.”** Continue independent work. Do not replace automation with a request for the user to generate or enter the value, save a placeholder, or claim success. This is a tool-capability limitation, not missing information from the user.

Do not print secrets in chat, shell logs, screenshots, or handoffs, and do not commit them in `.env`, `.replit`, browser code, or frontend variables such as `VITE_*`/`NEXT_PUBLIC_*`. If optional post-logout configuration is omitted, omit its provider parameter and define a safe local fallback.

| Environment | Callback pattern | Required relationship |
| --- | --- | --- |
| Testing | `https://<actual-development-host>/auth/external-id/callback` | Login starts on this same host and this callback is registered. |
| Published | `https://<actual-published-or-custom-host>/auth/external-id/callback` | Published settings use this exact URL and the appropriate registration/secret. |

The application cookie cannot carry a login transaction from one app host to another. This differs from the identity provider's cookie, which can enable SSO across independent apps. Register each app's callback exactly, including path case and trailing slash; send the same redirect URI during authorization and token exchange. Never derive it from an untrusted request header.

Validate configuration at startup without echoing values: required entries present, tenant/client identifiers valid, authority hostname explicitly allowed, URLs HTTPS on Replit, callback path mounted. Report only names and set/missing/invalid status. Restart the testing process after changes; apply production values and republish/restart only within the user's deployment authorization. Development checks do not prove production configuration. This design needs a running backend, not a purely static deployment.

## Configure discovery and SSO behavior

For the standard tenant host, a tenant-qualified authority pattern is `https://<tenant-subdomain>.ciamlogin.com/<tenant-id>/`. MSAL also documents a host-only external authority form; use the form supported by the installed library and avoid accidentally appending the tenant twice. When supported, pin `knownAuthorities` to the configured hostname. Obtain metadata from trusted configuration/discovery, never a URL supplied by the login request or token.

Use the exact issuer and signing-key metadata published for this tenant. The issuer's hostname need not equal the visible login hostname. Validate tenant and audience as well; an arbitrary `*.ciamlogin.com` suffix match is not sufficient. Custom domains require explicit configuration and verification of discovery, callbacks, and issuer behavior.

Choose the request behavior deliberately:

| Intent | Behavior |
| --- | --- |
| Ordinary sign-in / SSO | Omit `prompt` so the provider can reuse its existing session or show login when necessary. Do not set `max_age=0`. |
| Explicit reauthentication | Use `prompt=login` when the user or a sensitive operation requires fresh authentication; do not make it the normal SSO default. |
| Optional silent attempt | Use `prompt=none` only with a deliberate fallback to an ordinary interactive request on `login_required`/`interaction_required`; prevent retry loops. |

Do not force `prompt=none` on first login or keep retrying silently when interaction is required. Use a full-page redirect and test in a top-level browser tab; embedded previews and third-party-cookie restrictions can interfere. A `login_hint` only prefills a choice and cannot prove identity or entitlement. Microsoft documents these [prompt semantics](https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols-oidc#send-the-sign-in-request).

SSO depends on a reusable provider session in the same browser and compatible tenant policy; MFA, session expiry, and policy may still require interaction. Do not promise automatic Microsoft 365 sign-in without the relevant federation. Do not weaken tenant policies merely to make a test appear seamless.

## Implement the application flow

Reuse existing routes. For a new implementation, suitable defaults are `GET /auth/external-id/login`, `GET /auth/external-id/callback`, `POST /auth/external-id/logout`, and `GET /api/me`, with public `/login`.

1. **Start:** Generate random state, nonce, and PKCE S256 verifier/challenge for each attempt. Save the expected values, creation time, and validated return path server-side before redirecting to the discovered authorization endpoint. Use `response_type=code` and a top-level GET callback (`response_mode=query`) for the cookie settings below. Expire temporary transactions after a short bounded period and prevent replay.
2. **Callback:** Require and consume the matching transaction, check state, handle cancellation, and exchange the code server-side using the same redirect URI and PKCE verifier. Verify nonce and ID-token signature, issuer, audience, tenant, and validity period using supported validation code. Check what the installed SDK actually validates; add a maintained OIDC/JWT validation layer for missing checks rather than assuming decoded `idTokenClaims` proves all validation happened. Never accept browser-supplied identity fields or tokens without the intended flow's validation.
3. **Identity:** Map only validated identity into the app's existing user model. Prefer `(issuer, subject)` for app-scoped identity; use `(tenant ID, object ID)` when explicitly correlating identities across app registrations and those claims are available. Do not link or grant access to accounts solely because email strings match. Missing display-name or email claims need a defined fallback or controlled failure, not a fabricated identity.
4. **Authorization:** Preserve existing customer eligibility, membership, and invitation checks. Authentication does not establish a customer role or grant administrator access. Validate any existing invitation server-side against the authenticated identity before accepting it. Do not build a new membership system, invitation workflow, profile sync, or directory lifecycle service just to implement login.
5. **Session:** Regenerate the local session identifier after successful authentication and access checks, save minimal identity and applicable authorization context, then redirect. Retain tokens only for a documented server-side need. Reject absolute, protocol-relative, backslash-containing, malformed, or off-origin `returnTo` values and auth-loop destinations; validate again when consuming the stored path.
6. **Protected access:** Enforce access on the backend, returning 401 for unauthenticated API requests and 403 for authenticated users denied by policy. Expose only required identity fields through `/api/me`, never tokens. Keep auth endpoints, login pages, required assets, and intentional public routes reachable without a login loop.
7. **Logout:** Protect app-initiated logout using the existing CSRF mechanism. Destroy the local session and clear its cookie using matching settings, then redirect to the discovered External ID end-session endpoint. Supply the configured post-logout URI and any library-required hint. Local logout must still succeed if provider logout fails. Clearing one app's cookie is not evidence that all other apps' sessions ended; coordinated logout requires implementation and testing in each participating app.

## Sessions and routing on Replit

Use a finite-lifetime, host-scoped, HttpOnly cookie with `Secure` on Replit HTTPS and `SameSite=Lax` for the GET callback. A `form_post` callback needs a deliberate cross-site cookie design and CSRF protections; do not copy the GET settings blindly. Configure proxy trust for the actual deployment so HTTPS cookies are issued behind TLS termination.

Use a persistent shared session store in production and consistent signing configuration across its instances. Express MemoryStore is for development; restarts lose transactions and instances do not share them. With Express use `resave: false` and `saveUninitialized: false`, and persist session writes before redirects. See [Express sessions](https://expressjs.com/en/resources/middleware/session/).

If staff and customer login coexist, isolate their session cookies and middleware. Do not mount two `express-session` instances indiscriminately: the second may skip initialization when the first already populated `req.session`. Route requests to the intended middleware and check the intended identity in each authorization gate. In a customer-only app, one session stack is enough.

Verify Replit routes the auth and identity endpoints to the backend on the public app origin. A frontend catch-all must not serve SPA HTML at the callback path. Do not assume development proxy routing exists in production.

## Verify and hand off

Run relevant build/type checks and focused tests of changed behavior. Include:

- Permitted customer login, access-denied behavior, and the requested registration path; directory sign-up alone must not bypass app eligibility.
- Rejection of missing/expired state, nonce mismatch, wrong issuer/tenant/audience, invalid signature, expired token, and callback replay.
- Safe return paths, cancellation/retry, protected API behavior, session expiry, and CSRF-protected logout.
- Testing and published callbacks from their respective hosts, persistent sessions across the deployment's instances, and isolation from any staff session.
- **SSO:** Sign in, then start a new authorization request in the same browser without destroying the provider session. For cross-app SSO, visit the second configured app. Confirm that provider authentication can be reused while each app establishes and checks its own session. Exercise the interactive fallback when no provider session exists.

Use an authorized test account for real browser validation when available. Discovery and mocked tests do not verify credentials, user-flow association, production settings, or real SSO. If access is missing, complete the implementable work and list the exact owner actions and unverified checks. A request to create this skill or a setup plan does not authorize changing a live tenant, issuing invitations, deleting identities, or publishing an app.

| Symptom | First checks |
| --- | --- |
| Wrong Microsoft sign-in page or tenant error | External tenant selection, configured authority, client registration and discovery. |
| Expected sign-up/sign-in flow missing | Registration associated with the intended user flow and requested method enabled. |
| Redirect mismatch (`AADSTS50011`) | Registered URL versus environment callback, path case and trailing slash. |
| Invalid client credential | Secret value versus ID, expiry, matching registration and stale published settings. |
| Missing authentication session | Login/callback host mismatch, cookie flags, proxy trust, save-before-redirect, restart or non-shared store. |
| Login requested on every visit | `prompt=login`, `max_age=0`, provider session expiry, policy or inconsistent authentication domain. |
| Silent login fails | No reusable session, policy requires interaction or browser cookie restrictions; fall back once to interactive login. |
| Sign-in succeeds but access is denied | Existing app membership/invitation policy and validated identity; do not broaden access to hide the error. |
| Callback returns HTML or 404 | Backend route mounting and Replit published path routing. |

Log sanitized error categories and provider correlation identifiers. Exclude secrets, cookies, tokens, authorization codes, callback query strings, and full identity claims. Finish with routes, secret names and creation/input status per environment, callback/logout URLs, the existing registration's user-flow association, sign-in/SSO test results, and remaining owner actions. Never present a list of secret names as evidence that the Replit entries were actually created.

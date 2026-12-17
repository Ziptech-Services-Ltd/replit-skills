---
name: Setup Daily.co Video
description: Set up Daily.co integration in a Replit project with secure API access, automatic webhook registration and HMAC storage, derived webhook configuration, and user-selected event handling. Implement requested Daily features, or room listing, room creation, and meeting-token generation when none are specified.
---

# Daily.co integration for Replit

Connect the target Replit app to the user's Daily.co account and implement usable read and action features. Adapt to the existing framework, UI, authentication, and data model. Keep this skill reusable: derive project-specific values at runtime and never carry over another project's branding, identifiers, domains, or business logic.

A request to author or explain this skill does not itself authorize a live integration. When invoked to set up an integration, carry out the steps below, including automatic webhook creation and secret storage, within the user's authorized environment.

## 1. Establish the requested behavior

Inspect the backend, existing Daily code, routes, authentication, database, deployment settings, and available Replit tools. Reuse working components. A server-capable runtime is required for secret-bearing API calls and the webhook receiver.

Resolve feature scope from the user's request and conversation:

- **If any Daily features are specified, implement those features.** Do not add the starter feature bundle merely because a requested feature is narrower or different. An explicit request for webhooks only also overrides the starter bundle.
- **Only if no Daily features are specified**, implement room listing, private-room creation, and meeting-token generation, with minimal working app controls. See section 5.
- Always set up API access and the webhook configuration described here unless the user explicitly changes that scope.

During setup, ask once, unless already answered:

> What should happen when Daily sends a webhook—for example, save recording and transcript records to your database? Default: do nothing.

Continue independent setup while awaiting an answer. If no behavior is specified, use **do nothing**: authenticate the event and acknowledge it without database writes, media downloads, notifications, or other business effects. Tell the user this default was applied. Do not make optional webhook behavior a prerequisite for finishing setup.

If persistence is requested, establish whether the user wants metadata records, downloaded media, or both. Reuse the project's database/storage conventions and clarify only missing details that affect the requested result. Subscribing to recording or transcript events does not itself enable recording or transcription.

## 2. Configure Replit Secrets and Configurations

| Name | Replit location | Source |
| --- | --- | --- |
| `DAILY_API_KEY` | Secrets | Ask the user through secure input if missing or invalid; reuse a valid existing value. |
| `DAILY_WEBHOOK_HMAC` | Secrets | Automatically obtain from Daily's webhook API and save it. Never ask the user for this value. |
| `DAILY_WEBHOOK_URL` | Configurations | Automatically derive the app's public HTTPS origin plus `/api/daily/webhook`. Never ask the user to supply it. |

Use the environment's actual native secret request/write and configuration capabilities; discover them rather than inventing tool names. Check presence without displaying values. Store secrets persistently, not only in the current process. Replit exposes both Secrets and Configurations as environment variables. See [Replit Secrets and Configurations](https://docs.replit.com/core-concepts/project-editor/app-setup/secrets).

### User-supplied API key

Request only the missing or invalid `DAILY_API_KEY` through Replit's secure secret input. If the user asks how to obtain it, direct them to [Daily Dashboard → Developers](https://dashboard.daily.co/developers), select the intended account/domain, and copy its API key into Replit Secrets. Daily documents the Developers location in its [API introduction](https://www.daily.co/blog/get-started-with-the-daily-api/).

If secure input is unavailable, have the user add **DAILY_API_KEY** through **Tools → Setup → Secrets → New Secret**, then report completion without pasting the value into chat. Do not apply this manual fallback to `DAILY_WEBHOOK_HMAC`.

Validate the key with a server-side `GET https://api.daily.co/v1/rooms` using `Authorization: Bearer <DAILY_API_KEY>`. An empty successful result is valid. Distinguish authentication failures from rate limits, network errors, and feature eligibility errors; do not request a replacement key for every failure.

### Automatically derived webhook URL

Determine the canonical origin from trusted app/deployment configuration and Replit environment metadata. Preserve a valid existing URL for this project and target environment. For production, use the configured published or custom domain. For development, use the actual development app origin exposed by Replit. Never use a browser-supplied `Host` header as configuration authority.

Normalize the origin, append `/api/daily/webhook` exactly once, and save the result as `DAILY_WEBHOOK_URL` in **Configurations**, not Secrets. Require an absolute HTTPS URL without credentials, query parameters, or fragments. Verify the route reaches the backend instead of a login redirect or SPA fallback.

If no public origin is discoverable, report that prerequisite and continue code work. Do not invent a domain, ask for the webhook URL, or claim registration succeeded. Publishing a new deployment still follows the user's deployment authorization. Keep development and production settings separate; do not register duplicate receivers across environments unless both are requested.

### Automatic HMAC storage contract

Before creating a webhook, establish that automated Replit secret storage is available. Capture the API response in a secure execution context, extract `hmac`, and pass it directly to the secret writer as `DAILY_WEBHOOK_HMAC`. Do not print the response: it contains a secret. Never ask the user to provide, generate, copy, paste, or approve the HMAC value.

Never place either secret in source, `.replit`, committed `.env` files, public frontend environment variables, browser storage, logs, screenshots, or handoff text. Do not silently rotate the API key or generate a replacement HMAC locally.

If automated secret storage is unavailable, report: **“Automatic webhook-secret storage is unavailable in this environment; webhook setup remains incomplete.”** Continue independent work. Do not register a new webhook that cannot be securely configured, save a placeholder, or claim success.

## 3. Prepare and register the webhook

Implement `POST /api/daily/webhook` and make it reachable before calling Daily. Exempt this route from browser-session and browser-CSRF requirements, while retaining signature authentication and request-size limits. Do not relax protections on other routes.

### Registration handshake

Daily sends `{"test":"test"}` before returning the generated HMAC and requires HTTP 200 within eight seconds. The receiver cannot verify that first signature using a secret it has not received. See [Daily's webhook protocol](https://docs.daily.co/reference/rest-api/webhooks).

Implement a setup exception with all these limits:

- Enable it only through the controlled setup process, while the HMAC is absent, with a fixed deadline no more than five minutes ahead. A missing secret alone must never enable it, and restarting must not renew the deadline.
- Accept only a JSON object containing exactly `{"test":"test"}`, without extra fields. Return HTTP 200 immediately and perform no business work. Do not treat a caller's `test` field as authentication for any other payload.
- Return HTTP 503 for real deliveries while the HMAC is unavailable so they can be retried. Close the exception on success, failure, or expiry. Once the HMAC is available, require signatures even on test requests.

For multiple server instances, ensure the bounded setup state and subsequent secret configuration reach the instances handling the receiver. Do not expose a public endpoint that enables setup mode.

### Reuse or create

Inspect existing webhooks using `GET https://api.daily.co/v1/webhooks` before creating one. Match the recorded webhook UUID, if available, and verify its URL belongs to this project/environment; otherwise match the exact derived URL. Preserve unrelated registrations. If multiple matches remain ambiguous, stop registration and report their non-secret identifiers instead of deleting or replacing them.

For an existing matching registration, securely recover its HMAC using `GET /v1/webhooks/:uuid`, save it automatically, and load it in the receiver before updating or reactivating the webhook. Reuse the secret; do not rotate it incidentally. Reconcile the URL, event subscriptions, and retry setting through `POST /v1/webhooks/:uuid` when necessary. Consult [Get Webhook Config](https://docs.daily.co/reference/rest-api/webhooks/get-webhook) and [Update Webhook Config](https://docs.daily.co/reference/rest-api/webhooks/update-webhook).

For a new registration, enable the bounded handshake, then send:

```http
POST https://api.daily.co/v1/webhooks
Authorization: Bearer <DAILY_API_KEY>
Content-Type: application/json
```

```json
{
  "url": "<automatically-derived-DAILY_WEBHOOK_URL>",
  "eventTypes": [
    "meeting.started",
    "participant.joined",
    "meeting.ended",
    "recording.started",
    "recording.ready-to-download",
    "recording.error",
    "transcript.started",
    "transcript.ready-to-download",
    "transcript.error"
  ],
  "retryType": "exponential"
}
```

Replace placeholders from runtime configuration; do not send the placeholder strings. Omit the `hmac` request property so Daily generates and returns it, as documented by [Create Webhook](https://docs.daily.co/reference/rest-api/webhooks/create-webhook).

Verify the response contains a nonempty valid base64 HMAC and a webhook UUID. Save the HMAC automatically, retain the UUID as non-secret integration metadata, reload/restart the target runtime as needed, and close setup mode. Confirm the saved webhook uses the intended URL, all nine event types, exponential retries, and active state. Inspect fields without logging the HMAC.

Verify the receiver with a Daily-signed test after the saved HMAC is loaded. If no signed delivery has been observed, update this same webhook with its intended URL/settings, preserving the HMAC, to trigger another verification request. A locally generated signature test alone does not demonstrate compatibility with Daily.

If a request times out or secret persistence fails after creation, reconcile with the list/detail endpoints before retrying. Recover the returned secret automatically rather than creating another webhook. Retry only after identifying and fixing a concrete cause; stop on unresolved ambiguity or persistent failure. Do not create a webhook on every server startup. If a stale local HMAC exists without a matching registration, resolve its ownership and configuration before using the new-registration flow.

Report account eligibility failures specifically; Daily currently requires a credit card on the account for webhooks. Do not alter billing. Treat unreachable endpoints and rejected handshake responses separately from credential errors.

## 4. Verify and handle deliveries

Follow the [Daily signature specification](https://docs.daily.co/reference/rest-api/webhooks#hmac): HMAC-SHA256 over `timestamp + "." + JSON.stringify(event)`, using the base64-decoded secret; compare the base64 signature with `X-Webhook-Signature`. Obtain `timestamp` from `X-Webhook-Timestamp`. For other runtimes, reproduce the documented serialization and confirm interoperability with a Daily-signed delivery.

Reject missing/malformed signature headers and invalid signatures with HTTP 401; reject malformed JSON with HTTP 400. Compare equal-length decoded signature bytes in constant time. Verify before transforming the event or invoking any business handler. Once configured, a verified test request returns HTTP 200 with no effects.

For **do nothing**, return HTTP 200 for verified events, including unhandled event types. No database or queue is required. Do not log full event payloads as a substitute for doing nothing.

For **requested processing**:

- Route only relevant event types to the requested behavior. Inspect current event schemas before mapping recording/transcript fields; do not assume the payload includes a permanent download URL or the media itself.
- Complete a short transactional write, or durably enqueue work, before acknowledging acceptance with HTTP 200. Run slow downloads and transformations in a worker. If durable acceptance fails, return a retryable error; do not acknowledge and then rely on disposable in-process work.
- Make effects idempotent. Daily may duplicate or reorder events; use event IDs for deduplication, except `participant.joined`, where the key is event type plus payload `session_id`. Do not let late status events overwrite newer completed results. See [Daily delivery behavior](https://docs.daily.co/reference/rest-api/webhooks).
- Filter events to the app's authorized resources when the account is shared: Daily subscriptions cover all rooms in the domain. Store only the fields and artifacts the user requested.
- Persist stable recording/transcript identifiers and obtain fresh access links when needed. Add download/storage work only if requested. Confirm any required recording/transcription capability separately rather than enabling it merely to test a webhook.

## 5. Implement usable Daily reads and actions

Create or reuse a server-side Daily client with base URL `https://api.daily.co/v1`, bearer authentication, JSON handling, bounded timeouts, pagination where needed, and sanitized errors. Keep authenticated requests restricted to the Daily API origin. Avoid blind retries of resource-creating calls after uncertain results.

Implement the user's named features using the current Daily API documentation. Do not expose an unrestricted HTTP proxy for arbitrary Daily methods/paths. Apply the app's authorization policy to reads, writes, and room access on the server; preserve CSRF protection for browser-triggered mutations. If the app has no access policy, resolve that prerequisite before exposing privileged controls rather than leaving them public.

### Starter features: only when none are specified

Use existing route conventions when present; otherwise use these defaults:

| App interface | Daily operation | Intended behavior |
| --- | --- | --- |
| `GET /api/daily/rooms` | `GET /rooms` | Show rooms the caller is allowed to see, with loading, empty, and error states and pagination when needed. |
| `POST /api/daily/rooms` | `POST /rooms` | Create a private room from a validated name; show its returned name and URL. |
| `POST /api/daily/meeting-tokens` | `POST /meeting-tokens` | Issue a token for an authorized room with `properties.room_name`, `properties.exp`, and `properties.is_owner: false`. |

Add minimal room-list, create-room, and generate-token controls using the app's existing UI. Set token expiry to one hour from issuance unless the app's policy specifies otherwise; use Unix seconds. Derive identity and privileges server-side. Never accept arbitrary owner privileges from the browser, issue unscoped tokens, or reveal tokens to unauthorized callers. Meeting tokens may be returned to the authorized client that needs them; the account API key and HMAC must remain server-side.

Consult [Create Room](https://docs.daily.co/reference/rest-api/rooms/create-room) and [Create Meeting Token](https://docs.daily.co/reference/rest-api/meeting-tokens/create-meeting-token). Do not add recording controls, transcription, an embedded call UI, or media storage unless requested.

## 6. Verify and hand off

Run the project's relevant checks and focused behavior tests. Distinguish mocked coverage from live evidence:

- Confirm all three settings persist in their correct Replit locations and reach the intended runtime after restart, without printing secret values. Check published environment settings separately when production is in scope.
- Perform a real authenticated Daily read; an empty room list counts as success. Exercise the implemented read/write features through the app. For the starter bundle, use an identifiable temporary private room with finite expiry to verify creation and room-scoped token generation; remove only the test room created by this run when safe.
- Verify successful registration and active configuration. Test the exact registration payload, expired/disabled setup exception, extra-field rejection, and rejection of business events before HMAC availability. Check valid signed events, missing/invalid signatures, malformed JSON, and signed test requests after setup.
- Confirm the default handler acknowledges valid events without business writes, downloads, or notifications. For requested persistence, test duplicate and out-of-order deliveries, durable-acceptance failure, and retry behavior.
- Verify unauthorized callers cannot list protected data, create rooms, or obtain tokens. Confirm the API key and HMAC are absent from frontend artifacts, responses, and logs.
- Rerun setup to verify it reuses the matching webhook and settings. Test missing secret tools, invalid API credentials, and unreachable endpoints without creating duplicate registrations.

Summarize implemented features, the selected webhook behavior, the generated webhook URL, webhook UUID/state, secret/configuration status by name only, and checks actually completed. Identify any remaining prerequisite precisely. A successful API read alone does not prove webhooks or write features work; do not claim full completion while required steps remain unverified.

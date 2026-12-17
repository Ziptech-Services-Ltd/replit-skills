---
name: Setup Microsoft Graph Email
description: Configure server-side email sending in a Replit app using an existing Microsoft Entra app registration and Microsoft Graph. Create the three mail credential secrets, configure the sender mailbox, and implement or verify app-only sending. Excludes user sign-in, inbound email, and SMTP integrations.
---

# Microsoft Graph email for Replit

Connect a Replit app to an existing Microsoft Entra app registration to send email from a Microsoft 365 mailbox. Adapt to the target app's language, framework, and existing email service. Keep examples and output free of project-specific branding, domains, identifiers, and business workflows.

A request to write documentation does not authorize changing a live tenant, deployment, or sending messages. When asked to configure an app, complete the authorized implementation and configuration work; report any unavailable access precisely.

## Inspect the app

Identify the backend, existing mail configuration, email triggers, and testing/published environments. Preserve valid settings and existing sign-in configuration. Do not assume the email registration is the same as a registration used for SSO.

This integration needs a server runtime. Keep credentials and token requests on the backend; a static frontend alone cannot perform this workflow securely.

## Prepare the Microsoft registration

Use the existing registration in the tenant containing the sender mailbox. In **Microsoft Entra admin center → Entra ID → App registrations → the intended app**:

1. Under **API permissions**, select **Add a permission → Microsoft Graph → Application permissions → Mail.Send**.
2. Have an authorized tenant administrator grant admin consent and confirm its status. Delegated permission alone does not authorize this background sending flow.
3. Confirm that the intended sender has an available Exchange Online mailbox and that the application's mailbox access permits sending from it. Preserve existing mailbox restrictions; do not broaden access to resolve an error. If the tenant uses Exchange application RBAC, follow its existing authorization model rather than adding a parallel tenant-wide grant.

Application permissions require administrator consent. See [Microsoft Graph app-only authentication](https://learn.microsoft.com/en-us/graph/auth-v2-service) and the [`sendMail` permission requirements](https://learn.microsoft.com/en-us/graph/api/user-sendmail?view=graph-rest-1.0).

## Create these three Replit secrets

Use these exact names for this integration. Request values only when missing or invalid, using Replit's secure secret input or Secrets UI. Never ask for the client secret in ordinary chat.

| Secret key | Value to supply | Where to find it |
| --- | --- | --- |
| `MAIL_TENANT_ID` | Directory (tenant) ID | App registration → **Overview → Directory (tenant) ID**. |
| `MAIL_CLIENT_ID` | Application (client) ID | App registration → **Overview → Application (client) ID**. Do not use Object ID. |
| `MAIL_CLIENT_SECRET` | Client secret **Value** | App registration → **Certificates & secrets → Client secrets**. Use the saved value, not the Secret ID. |

If the secret value is unavailable or expired, explain how to create a new credential under **New client secret** on the same registration. Copy the newly displayed value into secure input and record its expiry for future rotation. Do not delete other credentials. See [Microsoft's client secret instructions](https://learn.microsoft.com/en-us/entra/identity-platform/howto-create-service-principal-portal#option-3-create-a-new-client-secret).

In Replit, open the project editor's **Tools → Setup → Secrets**. For each key, select **New Secret**, enter the key and value, and save it. Reuse valid existing entries. If an authorized secret-management tool is available, use it; otherwise give these UI steps and continue work that does not depend on the values. Never claim to have created entries merely because their names appear in documentation.

These entries become backend environment variables. Keep them out of source code, committed environment files, frontend bundles, logs, and responses. Confirm their availability in both testing and the intended published environment; restart or republish as needed within the user's requested scope. See [Replit Secrets](https://docs.replit.com/core-concepts/project-editor/app-setup/secrets).

## Configure the sender separately

Set `MAIL_FROM_ADDRESS` to the intended mailbox's user principal name, such as `notifications@example.com`, replacing the example with the real mailbox. Use Replit's **Configurations** section or the app's established server environment configuration. This is a required non-secret setting, not a fourth credential secret. If the app already stores it in Secrets, it can remain there.

Reuse a configured sender; otherwise ask which mailbox to use. Do not invent a sender or assume an arbitrary email alias identifies a Graph user. Derive the authority and Graph scope from the settings below.

No Object ID, mailbox password, redirect URI, or session secret is required for this email flow. Administrative mailbox-access setup may separately use object identifiers; they are not runtime mail credentials.

## Implement or verify sending

Use a maintained authentication library appropriate for the backend. For Node.js, `@azure/msal-node` supports `ConfidentialClientApplication` and `acquireTokenByClientCredential`.

- Configure the client with `MAIL_CLIENT_ID`, `MAIL_CLIENT_SECRET`, and authority `https://login.microsoftonline.com/{MAIL_TENANT_ID}`.
- Acquire an app-only token for scope `https://graph.microsoft.com/.default` using the client credentials flow. Let the library cache and renew tokens. Do not introduce interactive login or refresh-token storage for sending.
- For raw HTTP implementations, POST form-encoded `client_id`, `client_secret`, `scope`, and `grant_type=client_credentials` to `https://login.microsoftonline.com/{MAIL_TENANT_ID}/oauth2/v2.0/token`. Encode values properly rather than concatenating raw credentials.

These endpoints target Microsoft's public cloud. For a sovereign-cloud tenant, consult its official endpoints before implementation. See [Microsoft's client credentials flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-client-creds-grant-flow).

Send a server-side request to:

```text
POST https://graph.microsoft.com/v1.0/users/{URL-encoded MAIL_FROM_ADDRESS}/sendMail
Authorization: Bearer <access token>
Content-Type: application/json
```

Example body, replacing the recipient and content with the application's values:

```json
{
  "message": {
    "subject": "Email configuration test",
    "body": {
      "contentType": "Text",
      "content": "This is a test of the configured email service."
    },
    "toRecipients": [
      { "emailAddress": { "address": "recipient@example.com" } }
    ]
  },
  "saveToSentItems": true
}
```

Use `/users/{mailbox}/sendMail` for app-only sending. A `202 Accepted` response means Microsoft accepted the request for processing; it does not prove inbox delivery. See [Microsoft's sendMail API](https://learn.microsoft.com/en-us/graph/api/user-sendmail?view=graph-rest-1.0).

Validate required configuration and message inputs. Keep sender selection under server control and preserve authorization on send triggers. Log sanitized status/error identifiers without tokens or secrets. Use bounded request timeouts; avoid blindly retrying a send after an ambiguous timeout because it may already have been accepted.

## Verify and hand off

Run relevant existing build/type checks and focused tests for changed sending behavior. Verify missing configuration produces a useful error without exposing values. Token acquisition alone does not prove mailbox access or delivery.

Send a real test only when the user has authorized sending and supplied or approved the test recipient. Reuse existing authorization without asking again. Check provider acceptance and, where access permits, Sent Items and recipient receipt. Do not claim delivery from a mocked response or `202` alone.

| Symptom | Check |
| --- | --- |
| Authentication fails | Matching tenant/client IDs, secret value versus Secret ID, expiry, and active environment settings. |
| Graph returns `403` | Application permission, admin consent, and mailbox access restrictions. |
| Mailbox cannot be found | Correct tenant, actual mailbox UPN, and Exchange Online mailbox availability. |
| Works in testing only | Published environment values and whether the running deployment picked up changes. |
| Accepted but not received | Sent Items, recipient address, junk filtering, and Exchange message trace where available. |

Finish with the three secret names and configuration status, sender setting, implementation changes, checks actually completed, and any remaining administrator action. Never include credential values in the handoff.

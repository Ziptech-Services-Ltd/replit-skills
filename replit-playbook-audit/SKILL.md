---
name: replit-playbook-audit
description: Audits a Replit app against the latest Ziptech Replit Development Standardisation Playbook (workspace setup, development standards, publishing configs, security gates, and POC import gotchas). Use when the user asks to check, audit, or review an app against the playbook, verify pre-publish readiness, or check for standard compliance and gotchas.
---

# Replit Development Standardisation Playbook Audit

Audit the current Replit application against the **live** Ziptech Replit Development Standardisation Playbook.

**Core design rule:** Never rely on memorised or hardcoded playbook rules. The playbook is a living document that will change over time while this `SKILL.md` remains unchanged. Always read the latest playbook first, derive every audit criterion directly from what the playbook currently states, and audit the app against those extracted criteria.

---

## Step 1: Locate and Read the Latest Playbook

Resolve the playbook in strict priority order and stop at the first match:

1. **User-supplied source:** A file attached in the conversation (`attached_assets/`), a path named by the user, or a URL (e.g., GitHub raw URL, Notion/SharePoint/Drive link via connector or `webFetch`).
2. **Project / workspace copy:** Search the workspace for a file matching `*Standardisation*Playbook*` or `*Standardization*Playbook*` (`.docx`, `.md`, `.pdf`, `.txt`).
3. **Bundled reference copy:** `references/Replit_Development_Standardisation_Playbook.docx` inside this skill's directory (updated whenever the Ziptech SKILLS GitHub repository is resynced).

Extract the full text (including tables and checklists) using the bundled zero-dependency extractor:

```bash
python3 <skill-dir>/scripts/extract_playbook.py "<path-to-playbook>"
```

If the playbook is a PDF, read it with `ReadFile`. If it is a URL, fetch its full text. Record the **playbook source path/URL and version/date** so the final report proves which revision was audited.

---

## Step 2: Derive Audit Criteria Dynamically from the Playbook

Parse every section, requirement, policy, table, callout, gotcha, and checklist item from the extracted playbook text. Group each requirement into one of three verification modes:

1. **Automated Codebase & Environment Checks** — Inspectable directly in the repository and runtime environment.
2. **Platform / Publishing UI Checks** — Partially inspectable via `.replit`, environment variables, and scan tools, with remaining items verified by the user in Replit UI or external DNS.
3. **Advisory / Deliverable Checks** — Non-code standards (e.g., presentation templates, walkthrough animations, contributing reusable integration skills back to GitHub).

If the playbook introduces a new section, rule, or gotcha not seen before, automatically add a corresponding check rather than skipping it.

---

## Step 3: Execute Automated Checks

Run read-only checks mapped to the criteria extracted in Step 2. Typical checks include (expand or narrow to match whatever the current playbook requires):

### 3.1 Source Control & Repository Backup
- Run `git remote -v` and `git status -sb` to confirm the app is connected to the required GitHub organisation/repository (e.g., Ziptech GitHub) and check for uncommitted or unpushed work.

### 3.2 Data Persistence & Storage Gotchas
- Search frontend code for browser-only persistence (`localStorage`, `sessionStorage`, `indexedDB`, `window.localStorage`) used for application data instead of a real database.
- Confirm a real database is configured and wired (`DATABASE_URL` env var presence — **never print secret values**, ORM schema/migrations, or Replit DB usage).
- Check for Object / App Storage references and verify whether regional storage requirements or workarounds apply.

### 3.3 Routing & Dedicated URL Paths
- Inspect the frontend router (`react-router`, `wouter`, `next`, `expo-router`, etc.) and page components.
- Flag state-only view switching (e.g., `useState('home' | 'settings' | 'detail')` rendering distinct pages without changing the URL) where dedicated URL paths should exist.

### 3.4 Design System & Brand Compliance
- Check `package.json`, CSS/theme files (`index.css`, `tokens.json`, `tailwind.config.*`), and fonts to verify whether a client Design System is installed/applied rather than generic boilerplate styling.
- Check for hardcoded off-palette colours or missing brand fonts if a Design System is expected.

### 3.5 Secrets vs. Configurations Hygiene
- Scan codebase for `process.env.*` / `import.meta.env.*` / `os.environ` references and list all referenced keys.
- Compare against currently defined environment variable **names only** (never print values!).
- Flag:
  - Confidential keys hardcoded in source code or placed in non-confidential config files.
  - Hardcoded development URLs (`localhost`, `*.replit.dev`) left in production code paths instead of using Configurations.
  - Missing environment variables referenced by the app.

### 3.6 Publishing & Machine Config
- Inspect `.replit` (e.g., `[deployment]` section, `deploymentTarget`, build/run commands) to see whether deployment target aligns with the playbook's machine policy (e.g., Dedicated/Reserved VM vs. Autoscale/Shared, especially if cron jobs, `setInterval`, or background workers exist in the codebase).
- Check for scheduled jobs / background automations in the codebase (`node-cron`, `bull`, `schedule`, background loops) that would fail on an idle-shutdown Shared machine.

### 3.7 Security Readiness
- Check for obvious security red flags before the mandatory Security Center scan (exposed secrets, missing auth middleware on mutating routes, open CORS `*` with credentials, raw SQL string interpolation, missing input validation).
- Remind the user of the exact Security Center scan level required by the playbook (or run a project scan if supported in the current environment).

---

## Step 4: Produce the Playbook Compliance Report

Present a concise, actionable audit report structured as follows:

1. **Header:** Playbook source & version audited, plus summary counts (`PASS`, `FAIL`, `MANUAL CHECK`, `N/A`).
2. **Findings by Playbook Section:** A compact table with columns `Playbook Requirement | Status | Evidence / Notes`.
   - **`PASS`**: Cite the exact file, command output, or config confirming compliance.
   - **`FAIL`**: Cite the exact file/line or missing config and state the concrete fix.
   - **`MANUAL CHECK`**: Used only for settings that live exclusively in Replit Workspace UI, the Publishing form, or external DNS (e.g., Workspace default EU geolocation, external A/TXT DNS records, unsynced Production Secrets in Publishing form, manual GitHub Skills Refresh/Resync). Include the exact UI path from the playbook so the user can verify in seconds.
   - **`N/A`**: State why the rule does not apply to this project.
3. **Prioritised Remediation Plan:**
   - **Blockers (fix before publishing)**
   - **Recommended code/config fixes** (offer to apply automated code fixes immediately if the user wants)
   - **Manual sign-off items**

---

## Guardrails

- **Never print secret values** when auditing environment variables, `.env` files, or deployment configs — inspect and report key names and configured/missing status only.
- **Never fabricate a PASS** for UI-only settings (such as Workspace geolocation, Publishing-form Secret overrides, Security Center Level 3 pass status, or external DNS propagation). Mark them `MANUAL CHECK` unless directly verified.
- **Do not mutate code during an audit** unless the user explicitly asks to fix the findings; report first, then offer to remediate.

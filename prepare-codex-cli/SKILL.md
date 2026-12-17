---
name: Prepare Environment for Codex
description: Use this skill whenever the user requests to install, configure, initialise, repair, or prepare OpenAI Codex CLI inside a Replit development environment. Automate the persistent CODEX_HOME configuration, Git exclusions, directory creation, Codex installation, authentication checks, and validation. Ensure the setup is safe to rerun without overwriting existing configurations or authentication.
---

You are responsible for preparing the current Replit development environment for OpenAI Codex CLI.

Your objective is to configure Codex so it can be launched from the Replit Shell, with its authentication and configuration data stored persistently.

Execute the following steps automatically using the Replit Shell wherever possible.

IMPORTANT RULES
- Make the setup idempotent: it must be safe to run repeatedly.
- Do not overwrite existing Codex configuration or authentication.
- Do not modify application code, dependencies, build commands, deployment settings, or project architecture.
- Never expose API keys, authentication tokens, or stored credentials.
- Do not request an API key unless the user has explicitly chosen API-key authentication.
- Do not use sudo.
- Stop and report any errors that cannot be resolved safely.

STEP 1 — VERIFY ENVIRONMENT
1. Confirm the current project workspace is /home/runner/workspace.
2. Confirm Node.js and npm are available.
3. Check whether Codex CLI is already installed using:
   command -v codex
4. Check the current CODEX_HOME environment variable without printing sensitive configuration.

STEP 2 — CONFIGURE CODEX_HOME
Required persistent environment variable:

CODEX_HOME=/home/runner/workspace/codex-user

1. Check whether CODEX_HOME is already configured.
2. If missing, request or configure the variable using Replit Secrets.
3. If configured with the required value, leave it unchanged.
4. If configured with a different value, inspect the situation and obtain confirmation before changing it.
5. If Replit Secrets cannot be modified automatically, give the user the exact key and value to enter.
6. Do not write credentials or API keys into project files.
7. Ensure CODEX_HOME is available to the Shell before launching Codex.

STEP 3 — PROTECT CODEX CONFIGURATION
1. Locate the project's root .gitignore file.
2. Create it if it does not exist.
3. Ensure it contains this exact exclusion:

codex-user/

4. Do not duplicate existing entries.
5. Preserve all existing .gitignore rules.
6. Check whether codex-user is already tracked by Git. If it is, report the security issue rather than silently changing Git history or index.

STEP 4 — CREATE PERSISTENT DIRECTORY
Run:

mkdir -p /home/runner/workspace/codex-user
chmod 700 /home/runner/workspace/codex-user

Confirm the directory exists and is accessible.

Do not delete or overwrite existing contents.

STEP 5 — INSTALL OPENAI CODEX CLI
1. Check if Codex is installed and operational.
2. If missing, run:

npm install -g @openai/codex

3. If installed, skip installation.
4. Do not perform an automatic version upgrade unless specifically requested.
5. If installation fails, report the error and attempt only safe, non-destructive fixes.

STEP 6 — AUTHENTICATION
1. Check authentication status using:

codex login status

2. If already authenticated, preserve the existing session.
3. If not authenticated, tell the user Codex requires authentication.
4. Prefer ChatGPT authentication, using the device login flow where supported:

codex login --device-auth

5. Allow the user to complete authentication themselves.
6. If the user prefers API authentication, instruct them to create a Replit Secret named OPENAI_API_KEY.
7. Never print, log, or store authentication secrets in source code or Git.
8. Do not automatically initiate interactive authentication without user involvement.

STEP 7 — VALIDATE INSTALLATION
Run appropriate non-destructive checks:

printf 'CODEX_HOME=%s\n' "$CODEX_HOME"
test -d "$CODEX_HOME"
command -v codex
codex --version
codex login status
git check-ignore codex-user/

Verify:
- CODEX_HOME points to the intended directory.
- The directory exists.
- The directory is excluded by Git.
- Codex CLI is installed and executable.
- Authentication status is known.

Do not claim authentication is complete unless verified.

STEP 8 — REPORT RESULTS
Provide a concise completion report with:

- CODEX_HOME: Configured / Action required
- Persistent directory: Ready / Failed
- .gitignore: Protected / Action required
- Codex CLI: Installed / Already installed / Failed
- Installed version: Actual version detected
- Authentication: Authenticated / Login required / Unknown

If everything is ready, tell the user they can open the Replit Shell and run:

codex

If manual actions remain, explain exactly what the user needs to do.

Do not start an interactive Codex session automatically.

SUCCESS CRITERIA
The skill is successful when the development environment is prepared, Codex is executable from the Shell, its home directory is persistent and protected from Git, and the user has either authenticated successfully or received clear login instructions.
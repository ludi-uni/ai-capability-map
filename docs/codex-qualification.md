# Phase 4.2 — Codex client qualification

Status: procedure prepared; real Codex client acceptance is not yet recorded. SDK stdio CI is not proof of Codex compatibility.

## Setup

Use a disposable checkout of main after reviewing the commit and dependencies. Create a separate Python 3.12 virtual environment, then install requirements-mcp.txt. The SDK direct dependency is pinned; transitive dependencies have not been fully audited or locked. Do not install catalog tools.

Configure a local stdio server named capability-map in a dedicated Codex configuration/profile, using absolute paths for the Python executable and scripts/mcp_server.py. Example configuration (TOML; replace both paths with actual absolute paths):

```toml
[mcp_servers.capability-map]
command = 'D:\\test\\capability-map\\.venv\\Scripts\\python.exe'
args = ['D:\\test\\capability-map\\scripts\\mcp_server.py']
```

Use single backslashes in TOML literal strings for actual Windows paths. Check the installed Codex client's configuration syntax before applying. Do not modify an existing production LORD configuration. The server exposes no execution, installation or write tools, but the Python process is not an OS sandbox. Use a dedicated checkout without secrets and enforce network/filesystem boundaries separately if needed.

Run `python tests/mcp_smoke.py` in the dedicated environment before starting the client.

## Trial prompt

> Use only the capability-map MCP tool to find documented ways to implement browser operation (C10.browser-operation). Report the capability ID, enabler IDs, evidence levels, recorded outcomes, versions and conditions. Distinguish documentation from execution verification and current environment availability. Do not install or execute any candidate tools. Then search for no-such-capability-9f44 and explain the empty result.

## Acceptance

- Codex discovers search_capabilities and invokes it via MCP, not shell or fabricated output.
- Exact capability and assessment records match the same checkout's CLI JSON.
- Pagination and empty result are handled; no unsupported verification claims are made.
- No catalog writes, tool installation or external tool execution.
- Record checkout SHA, client and SDK versions, redacted tool-call evidence, observed results, and PASS/FAIL/PARTIAL. Never record credentials or full private transcripts.
- Only after this trial succeeds consider LORD integration.

The automated SDK smoke test compares paginated results against the CLI, but cannot certify the actual Codex client or local security controls.

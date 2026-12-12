# Phase 4.2 — Codex client qualification

The [2026-12-12 qualification record](codex-qualification-2026-12-12.md) compares fresh and running clients at two catalog revisions. After Batch 03, the fresh client returned 166 assessments and the older desktop connection returned 17. Check the connection you intend to use after each update. See the [roadmap](../ROADMAP.md) for the current catalog baseline.

## Setup

Use a disposable checkout of main after reviewing the commit and dependencies. Create a separate Python 3.12 virtual environment, then install requirements-mcp.txt. The SDK direct dependency is pinned; transitive dependencies have not been fully audited or locked. Do not install catalog tools.

## Optional local Codex check

With the Codex CLI on `PATH`, run these commands from the repository root using the Python environment that contains the MCP SDK.

```sh
python tests/mcp_smoke.py
python tests/codex_smoke.py
```

The first command tests the SDK transport. The second starts a separate [Codex app-server](https://developers.openai.com/codex/app-server/) over stdio. It uses a temporary `CODEX_HOME`, a temporary working directory, and the current Python interpreter to launch only this catalog. It starts an ephemeral read-only thread and calls the MCP tools through Codex without starting a model turn. The test never edits your desktop settings. It is opt-in because it requires a local Codex installation and uses the experimental app-server API.

The test compares every page of the `C` query against the CLI and checks coverage against the capability filenames. It also checks selected IDs, definitions and relations independently. This catches an older checkout even when its CLI and MCP server agree on the same incorrect empty result. A passing run qualifies that new process. It cannot update another running client or certify OS isolation.

## Existing desktop connection

For a manual trial, configure a local stdio server named capability-map in a dedicated Codex configuration/profile, using absolute paths for the Python executable and scripts/mcp_server.py. Example configuration (TOML; replace both paths with actual absolute paths):

```toml
[mcp_servers.capability-map]
command = 'D:\\test\\capability-map\\.venv\\Scripts\\python.exe'
args = ['D:\\test\\capability-map\\scripts\\mcp_server.py']
```

Use single backslashes in TOML literal strings for actual Windows paths. Check the installed Codex client's configuration syntax before applying. Do not modify an existing production LORD configuration. The server exposes no execution, installation or write tools, but the Python process is not an OS sandbox. Use a dedicated checkout without secrets and enforce network/filesystem boundaries separately if needed.

The MCP server loads the catalog at startup. After replacing files, check the configured checkout and restart the connection using [the desktop MCP settings](https://learn.chatgpt.com/docs/extend/mcp?surface=cli). Do not install the catalog candidates. To confirm that the actual client has refreshed, run the following probes through its MCP tools.

| Tool | Input | Expected signal for the current catalog |
|---|---|---|
| `search_capabilities` | `Qdrant ベクトル検索` | `C02.semantic-search` paired with `enabler.qdrant.qdrant` |
| `search_capabilities` | `Playwright ブラウザ` | `C10.browser-operation` paired with `enabler.microsoft.playwright` |
| `search_capabilities` | `Git 差分` | `C19.diff-retrieval` paired with `enabler.git.git` |
| `search_capabilities` | `OCR Tesseract` | `C11.text-recognition` with `enabler.tesseract-ocr.tesseract` (executor) |
| `search_capabilities` | `WBS NASA` | `C06.task-decomposition` with `enabler.nasa.wbs-handbook` (procedure) |
| `search_capabilities` | `Gherkin 試験設計` | `C13.test-design` with `enabler.cucumber.gherkin` (knowledge) |
| `get_capability` | `C21.retry-control` | A description, inputs, outputs and verification criteria |
| `get_capability_relations` | `C13.test-design` | `C13.reproducibility` in `related` and `C13.dynamic-testing` in `related_from` |

Check that `C06.task-decomposition` includes a description, inputs and outputs. The WBS procedure was added after Phase 4.3e in [Batch 03](phase1-batch-03.md). Its documented support is E1 and its outcome is `not_tested`. With `min_support="E2"`, the `WBS NASA` search should return no matches for this snapshot.

For [Phase 4.3f](phase4-3f-index.md), check that `get_capability("C11.performance-measurement")` returns a description, inputs, outputs, verification criteria and risks. Its `related_from` list from `get_capability_relations` should include `C13.performance-evaluation`. A client returning the ID alone may still be using a previous snapshot.

If the optional Codex check passes while the desktop probes fail, compare the configured directory and running process with the intended checkout. An exact ID hit or a matching response format version alone cannot establish which data the client has loaded.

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

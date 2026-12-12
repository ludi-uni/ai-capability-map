# Capability search

Run from the repository root:

```sh
python scripts/search.py C10
python scripts/search.py ブラウザ --format json
python scripts/search.py "Qdrant ベクトル検索"
python scripts/search.py "WBS NASA" --enabler-type procedure
```

Search matches IDs, Japanese and English names, descriptions, curated aliases and linked tools. It normalizes case and character width and requires all whitespace-separated terms to match. Exact capability IDs and names rank first. Results include capabilities with no recorded assessments. The CLI prints a summary by default and uses UTF-8 for redirected output. JSON format version 0.1.0 includes the original capability, assessment, enabler and referenced evidence records.

Evidence levels describe individual claims. Outcomes record test results separately. Neither guarantees suitability for the current environment. Search requires no network access and does not install tools or write catalog data. An empty result is a successful search. Invalid input, unreadable records, duplicate JSON keys and non-JSON constants cause the CLI to exit with an error. For full schema and cross-record validation, install `requirements-dev.txt` and run `python scripts/validate.py`.

## Phase 3.2: filters

```sh
python scripts/search.py C10 --min-support E1 --outcome not_tested --enabler-type executor --format json
```

Filters are ANDed on the same assessment/enabler pair. A minimum support level matches when at least one referenced capability-support claim meets the threshold; unrelated rating or outcome evidence does not count. Outcome is the recorded value, not a new verification. Type is an exact enabler type. When any filter is supplied, capabilities with no matching pairs are omitted; without filters the original behavior and JSON format remain unchanged. E0–E5 are evidence levels, not rankings or guarantees.

In [Batch 03](phase1-batch-03.md), `OCR Tesseract` returns an executor, `WBS NASA` a procedure and `Gherkin 試験設計` a knowledge resource. The CLI text summary shows `type` alongside `support` and `outcome`. JSON and MCP responses keep the original `enabler.types` array. The browser shows the type on each capability result and lists reference material alongside software under ツール一覧.

## Phase 3.3: static browser

Build from the repository root with `python scripts/build_site.py --output dist/index.html`. Open the generated HTML in a browser. No server, external JavaScript or network is required. With no query or filters, Home shows mapped capabilities, 能力一覧 shows the full taxonomy and ツール一覧 shows all registered tools. The same assessment-level filters apply. The page exports selected capability and assessment metadata and evidence IDs, levels and subjects. Use the JSON CLI for full records. Publish only the generated output directory after CI and publication review.

## Phase 3.4: GitHub Pages publication

See [publication triggers](release-process.md#what-gets-published) for the paths that rebuild the site. Documentation-only changes appear in the GitHub repository and leave the deployed HTML unchanged.

After reviewing the exported metadata for publication, a repository administrator selects **Settings → Pages → Build and deployment → Source → GitHub Actions**. The `Publish capability browser` workflow builds and validates the catalog from main, uploads only `dist/`, and deploys via the `github-pages` environment. If the first push occurred before Pages was enabled, run the workflow manually from main. Check the deployment URL in the Actions environment output and smoke-test search and filters in a browser. The workflow never deploys PR branches. Keep source documents and unrelated repository files out of the output. No custom domain or paid infrastructure is required.

## Phase 4.1: local MCP

Install the optional SDK in a dedicated Python 3.12 virtual environment with `python -m pip install -r requirements-mcp.txt`. Configure the MCP client's stdio command to the absolute path of that environment's Python executable, with the absolute path of `scripts/mcp_server.py` as its sole argument. Run `python tests/mcp_smoke.py` to test the stdio connection. The [Codex qualification guide](codex-qualification.md) includes an optional app-server test and probes for an existing desktop connection.

The `search_capabilities` tool accepts `query`, optional `min_support`, `outcome`, `enabler_type`, and pagination (`limit` 1–50, default 10, `offset` default 0). The response includes `total`, `next_offset` and full matching records. The server loads catalog data at startup. Restart it after updates. It provides no remote listener, installation, candidate execution or catalog writes. Treat catalog evidence as untrusted reference data. The SDK is pinned directly. Its transitive dependencies are not yet locked or audited.

## Web UX 1: discovery navigation

Browse by root category or search for a capability or tool. Results appear in groups of 24. Selecting さらに表示 keeps expanded details open and focuses the first new result. The browser follows the OS color preference. The 本文へ移動 link moves focus to the main content while preserving the current record URL.

Manual review after deployment: check initial home view, category selection and reset, search for a mapped enabler, switch between navigation views, change advanced filters, check empty results, expand details, load more, and test narrow/mobile viewport, dark preference, and keyboard navigation.

## Web UX: readable evaluations

Open 能力の詳細 on a capability card to see its recorded inputs, outputs, validation criteria and risks. The criteria describe how to check a capability. Recorded outcomes belong to the individual assessments under 評価の詳細.

関連先 lists the capability's direct links. 関連元（逆引き） lists records that link to it. Prerequisites and their reverse links appear separately. An explicitly empty `requires_ids` list displays a note that no unconditional prerequisite is recorded. An omitted field leaves that section out. Only direct references create links. Unknown target IDs remain visible as text. These additional fields do not change the search vocabulary or ranking rules.

ツール一覧 includes knowledge and procedures. Evaluation details show version, date, scope, conditions, claim evidence, outcome evidence, the seven assessment axes and operational characteristics. Missing values remain unknown. The browser calculates no composite score. The guide explains E0–E5, outcomes and assessment axes in plain Japanese. The export includes links to original records and recorded sources. It omits source documents and evidence prose.

## Web UX 2: keyword discovery

Curated aliases such as Web操作, PDFを読む, OCR and RAG help users find records. An alias alone establishes no support claim. Exact IDs, names and original text matches precede alias matches in capability results. The tools view accepts tool names, descriptions and linked capability keywords. Evidence and outcome filters require a matching assessment. Empty results offer a reset action.

For [requirements and planning](phase4-3e-requirements-and-planning.md), try `要件定義` for both extracting and organizing requirements, `受け入れ基準` for defining success, `WBS` for decomposing work, or `ガントチャート` for scheduling. The CLI, MCP and Web capability views share these terms. The tools view only finds a linked tool when a mapping exists.

## Web UX 4: shareable records and source navigation

Capability and tool cards have stable hash links (`#view=capabilities&id=C10.browser-operation`, or `#view=tools&id=<enabler-id>`). Opening a record link shows that exact record; browser back/forward follows view and record navigation. Search and filter changes return to the list. Source metadata is limited to existing IDs, names, URLs and check dates; evidence links resolve only their recorded source IDs. External links accept HTTP(S) without embedded credentials, open separately, and do not imply safety or endorsement. No external documents are fetched. Mobile layout, touch target size, skip navigation and category-button focus were improved. Export/markup tests are included; actual browser and assistive-technology testing remain required.

## Web UX 5: browser regression gate

Install test-only dependencies with `python -m pip install -r requirements-browser.txt` and `python -m playwright install chromium` (Linux CI uses `--with-deps`). Build `python scripts/build_site.py --output dist/index.html`, then run `python tests/browser_smoke.py dist/index.html`. Chromium opens the generated HTML offline in desktop/light and narrow/mobile-sized/dark contexts. Tests exercise initialization, categories, reset, progressive results, empty results, exact ID search, evidence filter, readable details, cross-links, individual routes, reload, browser history, guide navigation, horizontal overflow and JavaScript errors. Both normal validation and the Pages build must pass this check before publication. The deployed artifact is the exact file tested in the Pages job. This is not full cross-browser, mobile-device or accessibility certification. Test-only dependencies are separate from the runtime; transitive dependencies are not fully locked.

## Phase 4.2a: shared discovery vocabulary

Web, CLI and MCP use the same curated aliases from `scripts/web_search_terms.py`. Capability search also matches mapped enabler names, IDs and descriptions. Exact capability ID, exact name, original text, aliases and enabler-only matches rank in that order; ties use capability ID. Enabler-only matches return only the matching assessment pairs. Existing evidence and outcome filters apply before enabler matching. The original response schema is unchanged. PDF, OCR, ベクトル検索 and 埋め込み are regression cases from the reported Codex connection trial; the last term is a discovery hint for semantic search, not a claim that Qdrant produces embeddings. Search remains lexical; browser Unicode lowercase and Python casefold can differ, and the Web tools tab, category navigation and empty-query behavior remain interface-specific. No new assessments are created.

For multi-word searches such as `Qdrant ベクトル検索`, terms can match across a capability (including its aliases) and one linked tool. If the capability alone matches every term, all its filtered assessments remain visible. Otherwise, only pairs matching every term are returned, at the same rank as tool-only matches. Terms from different tools cannot combine to produce a match.

## Phase 4.3: exact details and recorded relations

The local MCP server exposes three additional read-only tools: `get_capability(capability_id)`, `get_enabler(enabler_id)`, and `get_capability_relations(capability_id)`. IDs are exact and case-sensitive; the structured response is `{format_version, found, result}`. Unknown IDs return `found: false` and `result: null`. A known record without assessments remains a successful lookup with an empty matches list. Relations include direct parent, children, related, requires, related_from and required_by edges, with recorded field presence and unresolved target IDs preserved. Reverse edges derive only from explicit records; no transitive closure or inferred prerequisites. Taxonomy hierarchy is not dependency. The existing search response is unchanged. English vector search variants are shared discovery hints, not new support claims. After updating, restart the MCP process; if the client has an enabled_tools allowlist, add the three new tools explicitly. CI and actual Codex retesting are required before qualification.

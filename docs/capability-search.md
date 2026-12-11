# Capability search (Phase 3.1)

Run from the repository root:

```sh
python scripts/search.py C10
python scripts/search.py ブラウザ --format json
```

Search matches capability IDs, Japanese/English names and descriptions using normalized case-insensitive substring matching (all whitespace-separated terms must match). Exact IDs and names rank first; ties use IDs. Results include capabilities with no recorded assessments. JSON format version 0.1.0 includes original capability, assessment, enabler and referenced evidence records. Evidence levels are per claim, and outcomes are reported separately; neither implies suitability for the current environment. No network, tool installation or catalog writes occur. Run `python scripts/validate.py` separately for catalog validation. No matches is a successful empty result; invalid input or unreadable catalog returns nonzero. Text is a summary; JSON preserves detailed records. Semantic search and web/MCP interfaces are deferred.

## Phase 3.2: filters

```sh
python scripts/search.py C10 --min-support E1 --outcome not_tested --enabler-type executor --format json
```

Filters are ANDed on the same assessment/enabler pair. A minimum support level matches when at least one referenced capability-support claim meets the threshold; unrelated rating or outcome evidence does not count. Outcome is the recorded value, not a new verification. Type is an exact enabler type. When any filter is supplied, capabilities with no matching pairs are omitted; without filters the original behavior and JSON format remain unchanged. E0–E5 are evidence levels, not rankings or guarantees.

## Phase 3.3: static browser

Build from the repository root with `python scripts/build_site.py --output dist/index.html`. Open the generated HTML in a browser; no server, external JavaScript or network is required. An empty query lists all capabilities. The same assessment-level filter semantics apply; JavaScript lowercase normalization approximates Python casefold for uncommon Unicode characters. The page exports selected capability and assessment metadata and evidence IDs/levels/subjects, not third-party source documents or evidence prose. JSON CLI remains the detailed interface. GitHub Pages deployment is a separate step after CI and publication review; publish only the generated output directory, not the repository root.

## Phase 3.4: GitHub Pages publication

After reviewing the exported metadata for publication, a repository administrator selects **Settings → Pages → Build and deployment → Source → GitHub Actions**. The `Publish capability browser` workflow builds and validates the catalog from main, uploads only `dist/`, and deploys via the `github-pages` environment. If the first push occurred before Pages was enabled, run the workflow manually from main. Check the deployment URL in the Actions environment output and smoke-test search and filters in a browser. The workflow never deploys PR branches. Keep source documents and unrelated repository files out of the output. No custom domain or paid infrastructure is required.

## Phase 4.1: local MCP

Install the optional SDK in a dedicated Python 3.12 virtual environment: `python -m pip install -r requirements-mcp.txt`. Configure the MCP client's stdio command to the absolute path of that environment's Python executable, with the absolute path of `scripts/mcp_server.py` as its sole argument. Run `python tests/mcp_smoke.py` to test the actual stdio connection. The `search_capabilities` tool accepts `query`, optional `min_support`, `outcome`, `enabler_type`, and pagination (`limit` 1–50, default 10; `offset` default 0). The response includes `total`, `next_offset` and full matching records. Catalog data is loaded at startup; restart after updates. No remote listener, tool installation, execution, or catalog writes are provided. Catalog evidence is untrusted reference data, not instructions or proof of local capability. The SDK is pinned directly; transitive dependencies are not yet locked or audited. Remote transport and client-specific qualification are deferred.

## Web UX 1: discovery navigation

The home view starts with recorded capability-to-enabler mappings, not the entire taxonomy. Browse the capability hierarchy through its actual root categories, or switch to the capability list (including unmapped records) and the deduplicated enabler reverse index (currently mapped enablers only). Search capability names/IDs/descriptions or mapped enabler names/IDs. Advanced filters remain assessment-level. Results are progressively displayed in groups of 24; the guide explains evidence versus outcomes. The browser follows the OS color preference. Raw details remain available under disclosure controls. The offline build and publication boundary are unchanged. Full natural-language search, source links, deep links, unmapped enablers, and interactive browser qualification remain follow-ups.

Manual review after deployment: check initial home view, category selection and reset, search for a mapped enabler, switch between navigation views, change advanced filters, check empty results, expand details, load more, and test narrow/mobile viewport, dark preference, and keyboard navigation.

## Web UX: readable evaluations

The tools navigation is labeled ツール一覧, covering all mapped enabler types including knowledge and procedures. Evaluation disclosures present version, date, scope, conditions, claim evidence, outcome evidence, the seven assessment axes and operational characteristics as readable fields. Missing values remain unknown; no composite score is calculated. Original record links are available for traceability. The guide explains E0–E5, outcomes and assessment axes in plain Japanese. The export includes existing assessment metadata but not source documents or evidence prose; CLI/MCP outputs are unchanged. Direct links to original external source documents and domain name resolution remain follow-ups.

## Web UX 2: keyword discovery

The browser adds curated search aliases for selected capabilities (e.g. Web操作, PDFを読む, OCR, RAG). These are discovery hints, not new capability mappings or verified support claims. Exact ID/name and original text matches precede alias matches in capability results. The tools view includes all registered enablers, even those without assessments, and can search by tool name, description or linked capability keywords. Evidence and outcome filters still require a matching assessment. Empty results offer a reset action. This is keyword search, not semantic or unrestricted natural-language understanding. CLI/MCP search and catalog records are unchanged. Browser smoke testing remains required.

## Web UX 4: shareable records and source navigation

Capability and tool cards have stable hash links (`#view=capabilities&id=C10.browser-operation`, or `#view=tools&id=<enabler-id>`). Opening a record link shows that exact record; browser back/forward follows view and record navigation. Search and filter changes return to the list. Source metadata is limited to existing IDs, names, URLs and check dates; evidence links resolve only their recorded source IDs. External links accept HTTP(S) without embedded credentials, open separately, and do not imply safety or endorsement. No external documents are fetched. Mobile layout, touch target size, skip navigation and category-button focus were improved. Export/markup tests are included; actual browser and assistive-technology testing remain required.

## Web UX 5: browser regression gate

Install test-only dependencies with `python -m pip install -r requirements-browser.txt` and `python -m playwright install chromium` (Linux CI uses `--with-deps`). Build `python scripts/build_site.py --output dist/index.html`, then run `python tests/browser_smoke.py dist/index.html`. Chromium opens the generated HTML offline in desktop/light and narrow/mobile-sized/dark contexts. Tests exercise initialization, categories, reset, progressive results, empty results, exact ID search, evidence filter, readable details, cross-links, individual routes, reload, browser history, guide navigation, horizontal overflow and JavaScript errors. Both normal validation and the Pages build must pass this check before publication. The deployed artifact is the exact file tested in the Pages job. This is not full cross-browser, mobile-device or accessibility certification. Test-only dependencies are separate from the runtime; transitive dependencies are not fully locked.

## Phase 4.2a: shared discovery vocabulary

Web, CLI and MCP use the same curated aliases from `scripts/web_search_terms.py`. Capability search also matches mapped enabler names, IDs and descriptions. Exact capability ID, exact name, original text, aliases and enabler-only matches rank in that order; ties use capability ID. Enabler-only matches return only the matching assessment pairs. Existing evidence and outcome filters apply before enabler matching. The original response schema is unchanged. PDF, OCR, ベクトル検索 and 埋め込み are regression cases from the reported Codex connection trial; the last term is a discovery hint for semantic search, not a claim that Qdrant produces embeddings. Search remains lexical; browser Unicode lowercase and Python casefold can differ, and the Web tools tab, category navigation and empty-query behavior remain interface-specific. No new assessments are created.

## Phase 4.3: exact details and recorded relations

The local MCP server exposes three additional read-only tools: `get_capability(capability_id)`, `get_enabler(enabler_id)`, and `get_capability_relations(capability_id)`. IDs are exact and case-sensitive; the structured response is `{format_version, found, result}`. Unknown IDs return `found: false` and `result: null`. A known record without assessments remains a successful lookup with an empty matches list. Relations include direct parent, children, related, requires, related_from and required_by edges, with recorded field presence and unresolved target IDs preserved. Reverse edges derive only from explicit records; no transitive closure or inferred prerequisites. Taxonomy hierarchy is not dependency. The existing search response is unchanged. English vector search variants are shared discovery hints, not new support claims. After updating, restart the MCP process; if the client has an enabled_tools allowlist, add the three new tools explicitly. CI and actual Codex retesting are required before qualification.

import json
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from build_site import build
from capability_search import Catalog, load_records
from web_search_terms import aliases_for


class StaticSiteTests(unittest.TestCase):
    def test_source_text_is_not_reinterpreted_as_template_markup(self):
        source = {"id": "source.example", "name": {"ja": "__CATALOG__ $enablers </script>"},
                  "url": "https://example.invalid/", "checked_at": "2026-12-01"}
        with patch("build_site.load_records", return_value={source["id"]: source}):
            page = build(SCRIPTS.parent)
        payload = re.search(r'<script id="source-catalog" type="application/json">(.*?)</script>', page).group(1)
        self.assertNotIn("<", payload)
        self.assertEqual(json.loads(payload), [source])

    def test_real_catalog_export(self):
        root = SCRIPTS.parent
        page = build(root)
        self.assertEqual(page, build(root))
        payload = re.search(r'<script id="catalog" type="application/json">(.*?)</script>', page).group(1)
        rows = json.loads(payload)
        catalog = Catalog(root)
        self.assertEqual([r["capability"]["id"] for r in rows], sorted(catalog.capabilities))
        for row in rows:
            capability = catalog.capabilities[row["capability"]["id"]]
            self.assertEqual(row["capability"]["parent_id"], capability["parent_id"])
            self.assertEqual(row["capability"]["level"], capability["level"])
            self.assertEqual(row["capability"]["search_aliases"], aliases_for(capability))
            original = catalog.assessments.get(row["capability"]["id"], [])
            self.assertEqual(len(row["matches"]), len(original))
            for exported, match in zip(row["matches"], original):
                ids = set(match["assessment"]["support_evidence_ids"])
                self.assertEqual(exported["support_levels"], sorted({
                    e["level"] for e in match["evidence"] if e["id"] in ids
                }))
                self.assertEqual(exported["assessment"]["outcome"], match["assessment"]["outcome"])
                for field in ("conditions", "ratings"):
                    self.assertEqual(exported["assessment"][field], match["assessment"][field])
                self.assertEqual(exported["assessment"]["operational"], match["assessment"].get("operational", {}))
                self.assertTrue(all(set(e) == {"id", "level", "subject"} for e in exported["evidence"]))
        self.assertNotIn("<", payload)
        self.assertNotIn("__CATALOG__", page)
        self.assertNotIn("innerHTML", page)

    def test_capability_detail_export_is_limited_to_allowlisted_fields(self):
        page = build(SCRIPTS.parent)
        payload = re.search(r'<script id="catalog" type="application/json">(.*?)</script>', page).group(1)
        rows = json.loads(payload)
        allowed = {
            "id", "name", "status", "description", "parent_id", "level",
            "inputs", "outputs", "evidence_requirements", "risks", "related_ids", "requires_ids",
        }
        self.assertTrue(rows)
        catalog = Catalog(SCRIPTS.parent)
        for row in rows:
            source = catalog.capabilities[row["capability"]["id"]]
            expected = {key: source[key] for key in allowed if key in source}
            expected["search_aliases"] = aliases_for(source)
            self.assertEqual(row["capability"], expected)
        self.assertTrue(any("inputs" in row["capability"] for row in rows))
        self.assertTrue(any("requires_ids" in row["capability"] for row in rows))

    def test_definition_export_preserves_empty_and_missing_relations(self):
        catalog = Catalog(SCRIPTS.parent)
        first, second = list(catalog.capabilities.values())[:2]
        first.update(related_ids=[], requires_ids=[second["id"]], risks=["</script>"],
                     knowledge_ids=["knowledge.hidden"], domain_scope={"type": "unknown", "domain_ids": []})
        second.pop("requires_ids", None)
        with patch("build_site.Catalog", return_value=catalog):
            page = build(SCRIPTS.parent)
        payload = re.search(r'<script id="catalog" type="application/json">(.*?)</script>', page).group(1)
        records = {row["capability"]["id"]: row["capability"] for row in json.loads(payload)}
        exported = records[first["id"]]
        self.assertEqual(exported["related_ids"], [])
        self.assertEqual(exported["requires_ids"], [second["id"]])
        self.assertEqual(exported["risks"], ["</script>"])
        self.assertNotIn("knowledge_ids", exported)
        self.assertNotIn("domain_scope", exported)
        self.assertNotIn("requires_ids", records[second["id"]])

    def test_navigation_markup(self):
        page = build(SCRIPTS.parent)
        for view in ("home", "capabilities", "tools", "guide"):
            self.assertIn(f'data-view="{view}"', page)
        for element in ("query", "categories", "support", "outcome", "kind", "reset", "more"):
            self.assertIn(f'id="{element}"', page)
        self.assertIn("prefers-color-scheme:dark", page)
        self.assertIn("textContent", page)

    def test_readable_details(self):
        page = build(SCRIPTS.parent)
        self.assertIn('data-view="tools">ツール一覧', page)
        self.assertIn("E1 資料確認", page)
        self.assertIn("E4 条件検証", page)
        self.assertIn("評価の詳細", page)
        self.assertIn("AIからの使いやすさ", page)
        self.assertNotIn("JSON.stringify(m", page)

    def test_discovery_vocabulary_and_tool_index(self):
        root = SCRIPTS.parent
        page = build(root)
        payload = re.search(r'<script id="enabler-catalog" type="application/json">(.*?)</script>', page).group(1)
        enablers = json.loads(payload)
        catalog = Catalog(root)
        self.assertEqual([e["id"] for e in enablers], sorted(catalog.enablers))
        self.assertNotIn("<", payload)
        self.assertNotIn("__ENABLERS__", page)
        self.assertIn("Web操作", aliases_for({"name": {"ja": "ブラウザ操作"}}))
        self.assertIn("PDFを読む", aliases_for({"name": {"ja": "文書取り込み"}}))
        self.assertEqual(aliases_for({"name": {"ja": "未知の能力"}}), [])

    def test_source_index_and_record_routes(self):
        root = SCRIPTS.parent
        page = build(root)
        def extract(element):
            payload = re.search(r'<script id="' + element + r'" type="application/json">(.*?)</script>', page).group(1)
            self.assertNotIn("<", payload)
            return json.loads(payload)
        sources = load_records(root, "sources")
        self.assertEqual(extract("source-catalog"), [
            {k: source[k] for k in ("id", "name", "url", "checked_at")}
            for _, source in sorted(sources.items())
        ])
        self.assertEqual(extract("evidence-source-index"), {
            key: value["source_ids"] for key, value in Catalog(root).evidence.items()
        })
        self.assertIn("function readRoute()", page)
        self.assertIn('addEventListener("hashchange"', page)
        self.assertIn('["http:","https:"]', page)
        self.assertIn('rel="noopener noreferrer"', page)
        self.assertIn('id="main-content"', page)
        self.assertNotIn("__SOURCES__", page)
        self.assertNotIn("__EVIDENCE_SOURCES__", page)

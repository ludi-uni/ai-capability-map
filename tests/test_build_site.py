import json
import re
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from build_site import build
from capability_search import Catalog


class StaticSiteTests(unittest.TestCase):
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

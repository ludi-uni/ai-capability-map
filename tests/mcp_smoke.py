"""Exercise the MCP protocol over a real local subprocess."""
import sys
import json
import subprocess
import unittest
from pathlib import Path

import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]


class MCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_stdio(self):
        params = StdioServerParameters(command=sys.executable,
            args=[str(ROOT / "scripts" / "mcp_server.py")])
        with anyio.fail_after(30):
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    self.assertEqual({t.name for t in tools.tools}, {"search_capabilities", "get_capability",
                                     "get_enabler", "get_capability_relations"})
                    schema = next(t.output_schema for t in tools.tools if t.name == "search_capabilities")
                    self.assertIsNotNone(schema, "Tool must publish an output schema")
                    self.assertIn("results", schema["properties"])
                    result = await session.call_tool("search_capabilities",
                                                     {"query": "C10", "limit": 1})
                    self.assertFalse(result.is_error)
                    value = result.structured_content
                    self.assertIsNotNone(value, "Expected structured MCP response")
                    self.assertEqual(value["format_version"], "0.1.0")
                    self.assertEqual(value["offset"], 0)
                    self.assertEqual(len(value["results"]), 1)
                    self.assertGreaterEqual(value["total"], 1)
                    if value["total"] > 1:
                        self.assertEqual(value["next_offset"], 1)
                    # Compare complete paginated MCP output with the independent CLI entrypoint.
                    for args in ({"query": "C10"},
                                 {"query": "C10.browser-operation"},
                                 {"query": "C10", "min_support": "E1"},
                                 {"query": "PDF"}, {"query": "OCR"},
                                 {"query": "ベクトル検索"}, {"query": "埋め込み"},
                                 {"query": "Playwright"}, {"query": "vector"},
                                 {"query": "vector search"}, {"query": "vector-search"},
                                 {"query": "Qdrant ベクトル検索"},
                                 {"query": "OCR Tesseract", "enabler_type": "executor"},
                                 {"query": "WBS NASA", "enabler_type": "procedure"},
                                 {"query": "Gherkin 試験設計", "enabler_type": "knowledge"},
                                 {"query": "要件定義"}, {"query": "WBS"},
                                 {"query": "ガントチャート"},
                                 {"query": "no-such-capability-9f44"}):
                        cli = [sys.executable, str(ROOT / "scripts" / "search.py"),
                               args["query"], "--format", "json"]
                        if "min_support" in args:
                            cli += ["--min-support", args["min_support"]]
                        if "enabler_type" in args:
                            cli += ["--enabler-type", args["enabler_type"]]
                        expected = json.loads(subprocess.check_output(cli, encoding="utf-8"))["results"]
                        offset = 0
                        observed = []
                        while True:
                            response = await session.call_tool(
                                "search_capabilities", {**args, "limit": 2, "offset": offset})
                            self.assertFalse(response.is_error)
                            payload = response.structured_content
                            self.assertIsNotNone(payload)
                            self.assertEqual(payload["total"], len(expected))
                            self.assertEqual(payload["offset"], offset)
                            observed.extend(payload["results"])
                            if payload["next_offset"] is None:
                                break
                            self.assertEqual(payload["next_offset"], offset + 2)
                            offset = payload["next_offset"]
                        self.assertEqual(observed, expected)
                        if "enabler_type" in args:
                            self.assertTrue(observed)
                            for row in observed:
                                self.assertTrue(row["matches"])
                                for match in row["matches"]:
                                    self.assertIn(args["enabler_type"], match["enabler"]["types"])
                        if args["query"] == "WBS":
                            self.assertIn("C06.task-decomposition",
                                          {row["capability"]["id"] for row in observed})
                        if args["query"] == "Qdrant ベクトル検索":
                            self.assertIn(("C02.semantic-search", "enabler.qdrant.qdrant"), {
                                (row["capability"]["id"], match["enabler"]["id"])
                                for row in observed for match in row["matches"]
                            })
                    for tool_name, args, field, expected_id in (
                        ("get_capability", {"capability_id": "C10.browser-operation"}, "capability", "C10.browser-operation"),
                        ("get_enabler", {"enabler_id": "enabler.microsoft.playwright"}, "enabler", "enabler.microsoft.playwright"),
                    ):
                        response = await session.call_tool(tool_name, args)
                        self.assertFalse(response.is_error)
                        detail = response.structured_content
                        self.assertTrue(detail["found"])
                        self.assertEqual(detail["result"][field]["id"], expected_id)
                        self.assertTrue(detail["result"]["matches"])
                    response = await session.call_tool("get_capability_relations", {"capability_id": "C10.browser-operation"})
                    self.assertFalse(response.is_error)
                    self.assertTrue(response.structured_content["found"])
                    self.assertEqual(response.structured_content["result"]["parent"]["id"], "C10")
                    for tool_name, key in (("get_capability", "capability_id"),
                                           ("get_enabler", "enabler_id"),
                                           ("get_capability_relations", "capability_id")):
                        response = await session.call_tool(tool_name, {key: "no-such-id"})
                        self.assertFalse(response.is_error)
                        self.assertEqual(response.structured_content,
                                         {"format_version": "0.1.0", "found": False, "result": None})
                    invalid = await session.call_tool("search_capabilities",
                                                      {"query": "C10", "limit": 0})
                    self.assertTrue(invalid.is_error)


if __name__ == "__main__":
    unittest.main()

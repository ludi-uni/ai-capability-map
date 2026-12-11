"""Exercise the MCP protocol over a real local subprocess."""
import sys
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
                    self.assertEqual([t.name for t in tools.tools], ["search_capabilities"])
                    schema = tools.tools[0].output_schema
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
                    invalid = await session.call_tool("search_capabilities",
                                                      {"query": "C10", "limit": 0})
                    self.assertTrue(invalid.is_error)


if __name__ == "__main__":
    unittest.main()

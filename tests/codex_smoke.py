"""Opt-in Codex app-server qualification. No agent turn or persistent Codex settings."""
import asyncio
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SERVER = "capability-map"
TOOLS = {"search_capabilities", "get_capability", "get_enabler", "get_capability_relations"}


def cli_results(query):
    output = subprocess.check_output(
        [sys.executable, "-B", str(ROOT / "scripts/search.py"), query, "--format", "json"],
        timeout=10,
    )
    return json.loads(output)["results"]


class CodexTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        codex = shutil.which("codex")
        self.assertIsNotNone(codex, "This optional check needs the Codex CLI on PATH")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        # Run outside the checkout so project settings cannot register additional servers.
        args = ["-B", str(ROOT / "scripts/mcp_server.py")]
        (home / "config.toml").write_text(
            "[analytics]\nenabled = false\n"
            f"[mcp_servers.{SERVER}]\ncommand = {json.dumps(sys.executable, ensure_ascii=False)}\n"
            f"args = {json.dumps(args, ensure_ascii=False)}\n", encoding="utf-8")
        keep = {"PATH", "HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "TMP", "TEMP",
                "TMPDIR", "WINDIR", "SYSTEMROOT", "SYSTEMDRIVE", "COMSPEC", "PATHEXT"}
        env = {k: v for k, v in os.environ.items() if k.upper() in keep}
        env["CODEX_HOME"] = str(home)
        self.proc = await asyncio.create_subprocess_exec(
            codex, "app-server", "--listen", "stdio://", cwd=home, env=env,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL, limit=8 * 1024 * 1024,
        )
        self.addAsyncCleanup(self.close_client)
        self.request_id = 0

    async def close_client(self):
        self.proc.stdin.close()
        try:
            await asyncio.wait_for(self.proc.communicate(), timeout=5)
        except TimeoutError:
            if self.proc.returncode is None:
                self.proc.kill()
            await asyncio.wait_for(self.proc.communicate(), timeout=5)

    async def send(self, message):
        self.proc.stdin.write(json.dumps(message).encode() + b"\n")
        await self.proc.stdin.drain()

    async def rpc(self, method, **params):
        self.request_id += 1
        await self.send({"id": self.request_id, "method": method, "params": params})
        while True:
            line = await self.proc.stdout.readline()
            self.assertTrue(line, f"Codex exited during {method}")
            message = json.loads(line)
            if "id" not in message:
                continue  # Startup and progress notifications.
            self.assertNotIn("method", message.keys(), "Unexpected server request")
            self.assertEqual(message["id"], self.request_id)
            self.assertNotIn("error", message.keys(), f"Codex rejected {method}")
            return message["result"]

    async def call(self, tool, **arguments):
        response = await self.rpc("mcpServer/tool/call", threadId=self.thread_id,
                                  server=SERVER, tool=tool, arguments=arguments)
        self.assertFalse(response.get("isError"), tool)
        return response["structuredContent"]

    async def test_codex_client(self):
        async with asyncio.timeout(60):
            await self.rpc("initialize", clientInfo={"name": "catalog_smoke", "version": "0.1.0"},
                           capabilities={"experimentalApi": True})
            await self.send({"method": "initialized", "params": {}})
            thread = await self.rpc("thread/start", ephemeral=True, sandbox="read-only")
            self.thread_id = thread["thread"]["id"]
            status = await self.rpc("mcpServerStatus/list", threadId=self.thread_id, serverName=SERVER)
            self.assertEqual([s["name"] for s in status["data"]], [SERVER])
            self.assertEqual(set(status["data"][0]["tools"]), TOOLS)

            for query, capability_id, enabler_id in (
                ("Playwright ブラウザ", "C10.browser-operation", "enabler.microsoft.playwright"),
                ("Qdrant ベクトル検索", "C02.semantic-search", "enabler.qdrant.qdrant"),
                ("Git 差分", "C19.diff-retrieval", "enabler.git.git"),
                ("OCR Tesseract", "C11.text-recognition", "enabler.tesseract-ocr.tesseract"),
                ("WBS NASA", "C06.task-decomposition", "enabler.nasa.wbs-handbook"),
                ("Gherkin 試験設計", "C13.test-design", "enabler.cucumber.gherkin"),
            ):
                result = await self.call("search_capabilities", query=query)
                self.assertEqual(result["results"], await asyncio.to_thread(cli_results, query))
                self.assertIn((capability_id, enabler_id), {
                    (row["capability"]["id"], match["enabler"]["id"])
                    for row in result["results"] for match in row["matches"]
                })

            # All stable capability IDs start with C. Compare complete records, not only IDs.
            for query, limit in (("C10", 2), ("C", 25)):
                expected = await asyncio.to_thread(cli_results, query)
                self.assertGreater(len(expected), limit)
                if query == "C":
                    self.assertCountEqual(
                        [row["capability"]["id"] for row in expected],
                        [path.stem for path in (ROOT / "data/capabilities").glob("*.json")],
                    )
                for offset in range(0, len(expected), limit):
                    page = await self.call("search_capabilities", query=query, offset=offset, limit=limit)
                    end = offset + limit
                    self.assertEqual(page["total"], len(expected))
                    self.assertEqual(page["offset"], offset)
                    self.assertEqual(page["next_offset"], end if end < len(expected) else None)
                    self.assertEqual(len(page["results"]), len(expected[offset:end]))
                    for actual, reference in zip(page["results"], expected[offset:end]):
                        self.assertEqual(actual, reference, reference["capability"]["id"])

            detail = await self.call("get_capability", capability_id="C10.browser-operation")
            self.assertTrue(detail["found"])
            expected_browser = await asyncio.to_thread(cli_results, "C10.browser-operation")
            self.assertEqual(detail["result"], expected_browser[0])

            # A pre-enrichment catalog can return the correct ID with no definition.
            retry = await self.call("get_capability", capability_id="C21.retry-control")
            self.assertTrue(retry["found"])
            record = retry["result"]["capability"]
            for field in ("description", "inputs", "outputs", "evidence_requirements", "risks"):
                self.assertTrue(record.get(field), f"C21.retry-control missing {field}")
            source = ROOT / "data/capabilities/C21.retry-control.json"
            self.assertEqual(record, json.loads(source.read_text(encoding="utf-8")))

            git = await self.call("get_enabler", enabler_id="enabler.git.git")
            self.assertTrue({"C19.diff-retrieval", "C19.version-control"} <= {
                m["capability"]["id"] for m in git["result"]["matches"]
            })
            edges = await self.call("get_capability_relations", capability_id="C13.test-design")
            self.assertIn("C13.reproducibility", {e["id"] for e in edges["result"]["related"]})
            self.assertIn("C13.dynamic-testing", {e["id"] for e in edges["result"]["related_from"]})
            empty = await self.call("search_capabilities", query="no-such-capability-9f44")
            self.assertEqual((empty["results"], empty["total"], empty["next_offset"]), ([], 0, None))
            for tool, key in (("get_capability", "capability_id"), ("get_enabler", "enabler_id"),
                              ("get_capability_relations", "capability_id")):
                self.assertEqual(await self.call(tool, **{key: "no-such-id"}),
                                 {"format_version": "0.1.0", "found": False, "result": None})


if __name__ == "__main__":
    unittest.main()

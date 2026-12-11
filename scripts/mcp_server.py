"""Read-only AI Capability Map MCP adapter (local stdio)."""
import argparse
from pathlib import Path
from typing import Any, Literal, TypedDict

from mcp.server.mcpserver import MCPServer
from capability_search import Catalog

Level = Literal["E0", "E1", "E2", "E3", "E4", "E5"]
Outcome = Literal["pass", "fail", "partial", "not_tested"]
EnablerType = Literal["executor", "connector", "knowledge", "procedure",
                      "observer", "verifier", "runtime", "controller"]


class SearchResponse(TypedDict):
    format_version: str
    total: int
    offset: int
    next_offset: int | None
    results: list[dict[str, Any]]


def create_server(root: Path):
    catalog = Catalog(root)
    server = MCPServer("AI Capability Map")

    @server.tool(structured_output=True)
    def search_capabilities(query: str, min_support: Level | None = None,
                            outcome: Outcome | None = None,
                            enabler_type: EnablerType | None = None,
                            limit: int = 10, offset: int = 0) -> SearchResponse:
        """Find documented capabilities and matching assessment/enabler/evidence records.
        Support evidence and recorded outcomes are not guarantees of local availability.
        A missing assessment means no recorded match, not inability.
        Pagination applies to capabilities, not individual assessments.
        """
        if len(query) > 500:
            raise ValueError("query must be at most 500 characters")
        if not 1 <= limit <= 50 or offset < 0:
            raise ValueError("limit must be 1..50 and offset nonnegative")
        results = catalog.search(query, min_support=min_support, outcome=outcome,
                                 enabler_type=enabler_type)
        end = offset + limit
        return {"format_version": "0.1.0", "total": len(results),
                "offset": offset, "next_offset": end if end < len(results) else None,
                "results": results[offset:end]}

    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    create_server(args.root).run(transport="stdio")


if __name__ == "__main__":
    main()

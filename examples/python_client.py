"""Minimal zero-dependency Python client for the Primer MSD MCP & REST API."""

import json
import urllib.parse
import urllib.request


MCP_URL = "https://msd.linn.services/mcp"
API_BASE = "https://msd.linn.services/v1"


def call_mcp_tool(tool_name: str, arguments: dict) -> dict:
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
    }
    req = urllib.request.Request(
        MCP_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def search_rest(query: str, doc_type: str = "all", limit: int = 5) -> dict:
    qs = urllib.parse.urlencode({"q": query, "type": doc_type, "limit": limit})
    with urllib.request.urlopen(f"{API_BASE}/search?{qs}", timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


if __name__ == "__main__":
    print(json.dumps(search_rest("results chain", limit=3), indent=2))
    print(json.dumps(call_mcp_tool("lint_proposal", {"text": "Free equipment for 100% grant beneficiaries."}), indent=2))

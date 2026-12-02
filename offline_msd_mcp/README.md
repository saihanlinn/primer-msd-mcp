# Offline-First Sovereign MSD MCP (`offline_msd_mcp`)

Zero-dependency local Model Context Protocol (MCP) server for Market Systems Development (MSD / M4P) teams working in low-bandwidth, blackout-prone, or air-gapped environments.

- **Runtime:** Python 3 standard library only (`sqlite3` FTS5 + `json` + `sys.stdin/stdout`). Zero `pip install`, zero cloud API keys, zero network calls.
- **Privacy:** Automatically strips emails and phone numbers on pack ingestion.
- **Tools:** `search_local_msd`, `calculate_deal`, `calculate_dced_attribution`, `lint_proposal`.

## Quick Test (60 Seconds, Offline)

```bash
python3 offline_msd_mcp/test_offline_mcp.py
```

## MCP Client Config (Stdio)

```json
{
  "mcpServers": {
    "offline-msd": {
      "command": "python3",
      "args": ["/absolute/path/to/primer-msd-mcp/offline_msd_mcp/server.py"]
    }
  }
}
```

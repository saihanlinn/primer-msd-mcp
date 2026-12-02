# Primer MSD & Social Enterprise MCP Server (`services.linn/msd`)

Zero-authentication remote Model Context Protocol (MCP) server and REST API for Market Systems Development (MSD / M4P), DCED results measurement, private sector deal modeling, and Social Enterprise research.

- **Official MCP Endpoint:** `https://msd.linn.services/mcp` (Streamable HTTP, JSON-RPC 2.0)
- **Interactive API Docs:** [https://msd.linn.services/docs](https://msd.linn.services/docs)
- **Live Opportunity Radar:** [https://primer.linn.services/market-systems/opportunities/](https://primer.linn.services/market-systems/opportunities/) ([Edge HTML Mirror](https://msd.linn.services/opportunities) | [JSON API](https://msd.linn.services/v1/opportunities) | [Markdown Feed](https://msd.linn.services/v1/opportunities.md) | [RSS Feed](https://msd.linn.services/opportunities/rss.xml) | [JSON Feed](https://msd.linn.services/opportunities/feed.json))
- **Catalog & Unified RSS Feeds:** [Catalog RSS](https://msd.linn.services/catalog/rss.xml) | [All-in-One RSS](https://msd.linn.services/rss.xml)
- **Browsable HTML Catalog (2,523 entries):** [https://msd.linn.services/catalog](https://msd.linn.services/catalog)
- **Free Browser Calculators:** [https://primer.linn.services/market-systems/](https://primer.linn.services/market-systems/)
- **AI Agent Summary (`llms.txt`):** [https://msd.linn.services/llms.txt](https://msd.linn.services/llms.txt)

## What You Get

This server indexes **2,523 curated guides, tools, donor programmes, and social enterprise reports** (66,649 cataloged assets) from DCED, BEAM Exchange, MSD4E, SEWF, ILO The Lab, ANDE, WEF Schwab Foundation, British Council, and UN ESCAP, plus deterministic math tools and a curated live feed of active, future-closing Market Systems and Social Enterprise RFPs, EOIs, and consultancies.

### Available MCP Tools (v1.3.0)

All 6 MCP tools include `readOnlyHint: true` annotations for friction-free read-only execution.

| Tool Name | Purpose |
| :--- | :--- |
| `search_msd_knowledge` | Full-text search across DCED standards, BEAM tools, MSD4E employment guides, global donor programmes, and Social Enterprise publications. |
| `search_opportunities` | Search active, future-closing MSD, value chain, financial inclusion, and social enterprise tenders with filters (`query`, `category`, `region`, `contract_type`, `donor`, `eligibility`, `max_days_left`, `sort`) and structured JSON + Markdown output. |
| `get_opportunity` | Retrieve complete structured metadata and official portal links for a single active opportunity by numeric ID (`msd://opportunities/{id}`). |
| `calculate_deal` | Model rural retail dealer gross margins, 7-to-14-day inventory cash cycles, working capital inflation decay, and farmer payback months. |
| `calculate_dced_attribution` | Calculate Net Additional Income (NAI) after deadweight, displacement, and substitution, plus crowding-in and 240-day FTE jobs. |
| `lint_proposal` | Audit draft concept notes or terms of reference for direct giveaway risks, missing private match, 100% attribution claims, and currency peg traps. |

### Free Interactive Web Calculators

- [DCED Sample Size Calculator](https://primer.linn.services/market-systems/dced-sample-size-calculator/)
- [AAER Framework & Will-Skill Checker](https://primer.linn.services/market-systems/aaer-framework-checker/)
- [Rural Dealer Payback Calculator](https://primer.linn.services/market-systems/dealer-payback-calculator/)
- [DCED Attribution & FTE Jobs Calculator](https://primer.linn.services/market-systems/dced-attribution-calculator/)
- [MSD Concept Note Linter](https://primer.linn.services/market-systems/msd-proposal-linter/)

## Quick Setup in AI Clients

### Cursor / Windsurf / Streamable HTTP Clients

Add to `.cursor/mcp.json` or your MCP configuration:

```json
{
  "mcpServers": {
    "primer-msd": {
      "url": "https://msd.linn.services/mcp"
    }
  }
}
```

### Claude Desktop (via `mcp-remote`)

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "primer-msd": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://msd.linn.services/mcp"]
    }
  }
}
```

### Direct JSON-RPC 2.0 Test

```bash
curl -s -X POST https://msd.linn.services/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_msd_knowledge","arguments":{"query":"results chain","limit":3}}}'
```

See [examples/rest_examples.sh](examples/rest_examples.sh) and [examples/python_client.py](examples/python_client.py) for more snippets.

## Offline-First Local Runtime (`offline_msd_mcp`)

For low-bandwidth, blackout-prone, or air-gapped environments, this repository also includes a zero-dependency Python 3 + SQLite FTS5 stdio MCP server in [`offline_msd_mcp/`](offline_msd_mcp/README.md) with automatic PII redaction and deterministic MSD math/linting tools.

```bash
python3 offline_msd_mcp/test_offline_mcp.py
```

## Repository Scope & Open Knowledge Notice

This public repository contains documentation, client examples, and the Official MCP Registry `server.json` manifest for the hosted remote endpoint at `https://msd.linn.services/mcp`.

Primer International does not claim ownership of indexed third-party publications. All original materials belong to DCED, BEAM Exchange, SEWF, ILO, ANDE, WEF Schwab Foundation, British Council, UN ESCAP, and contributing authors. Search responses return short reference excerpts with direct links to original publisher pages.

Takedown requests or bug reports: `primer@linn.services` (takedowns handled within 48 hours).

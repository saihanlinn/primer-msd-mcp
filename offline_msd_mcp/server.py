#!/usr/bin/env python3
"""
Offline-First Sovereign MSD MCP Server (Stdio JSON-RPC 2.0)
Zero external dependencies (Python 3 stdlib + SQLite FTS5 only).
Designed for low-bandwidth, blackout-prone, and air-gapped environments.
License: MIT
"""

import json
import os
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

APP_NAME = "offline-msd-mcp"
APP_VERSION = "0.1.0"
PROTOCOL_VERSION = "2024-11-05"

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "msd_offline.db"
DEFAULT_PACK_DIR = BASE_DIR / "sample_pack"

PII_PATTERNS = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[REDACTED_EMAIL]"),
    (re.compile(r"\+?\d[\d\s\-()]{7,}\d"), "[REDACTED_PHONE]"),
]


def redact_pii(text: str) -> str:
    """Strip emails and phone numbers before local indexing."""
    for pat, repl in PII_PATTERNS:
        text = pat.sub(repl, text)
    return text


def init_db(db_path: Path, pack_dir: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute(
        """
        CREATE VIRTUAL TABLE IF NOT EXISTS msd_docs USING fts5(
            doc_id,
            title,
            source,
            tags,
            body
        );
        """
    )
    count = conn.execute("SELECT COUNT(*) FROM msd_docs").fetchone()[0]
    if count == 0 and pack_dir.exists():
        ingest_pack(conn, pack_dir)
    return conn


def ingest_pack(conn: sqlite3.Connection, pack_dir: Path) -> int:
    inserted = 0
    for path in sorted(pack_dir.glob("*.json")):
        items = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(items, dict):
            items = [items]
        for idx, item in enumerate(items):
            doc_id = str(item.get("id") or f"{path.stem}_{idx}")
            title = redact_pii(str(item.get("title", "")))
            source = str(item.get("source", "community-pack"))
            tags = str(item.get("tags", ""))
            body = redact_pii(str(item.get("body", "")))
            conn.execute(
                "INSERT INTO msd_docs (doc_id, title, source, tags, body) VALUES (?, ?, ?, ?, ?)",
                (doc_id, title, source, tags, body),
            )
            inserted += 1
    conn.commit()
    return inserted


def tool_search_local_msd(conn: sqlite3.Connection, args: Dict[str, Any]) -> Dict[str, Any]:
    query = str(args.get("query", "")).strip()
    limit = max(1, min(int(args.get("limit", 5)), 20))
    if not query:
        return {"results": [], "note": "Empty query."}
    tokens = [t for t in re.findall(r"[A-Za-z0-9_]+", query) if t]
    if not tokens:
        return {"results": [], "note": "No searchable tokens."}
    fts_query = " OR ".join(tokens)
    rows = conn.execute(
        """
        SELECT doc_id, title, source, tags, snippet(msd_docs, 4, '[', ']', '...', 24)
        FROM msd_docs
        WHERE msd_docs MATCH ?
        ORDER BY rank
        LIMIT ?
        """,
        (fts_query, limit),
    ).fetchall()
    return {
        "mode": "offline-sqlite-fts5",
        "query": query,
        "count": len(rows),
        "results": [
            {"id": r[0], "title": r[1], "source": r[2], "tags": r[3], "excerpt": r[4]}
            for r in rows
        ],
    }


def tool_calculate_deal(args: Dict[str, Any]) -> Dict[str, Any]:
    unit_cost = float(args["unit_cost"])
    unit_price = float(args["unit_price"])
    monthly_units = float(args["monthly_units"])
    customer_monthly_benefit = float(args.get("customer_monthly_benefit", 0.0))
    if unit_price <= 0:
        raise ValueError("unit_price must be > 0")
    gross_margin_per_unit = unit_price - unit_cost
    gross_margin_pct = round((gross_margin_per_unit / unit_price) * 100.0, 2)
    monthly_gross_profit = round(gross_margin_per_unit * monthly_units, 2)
    payback_months = (
        round(unit_price / customer_monthly_benefit, 2)
        if customer_monthly_benefit > 0
        else None
    )
    return {
        "gross_margin_per_unit": round(gross_margin_per_unit, 2),
        "gross_margin_pct": gross_margin_pct,
        "monthly_revenue": round(unit_price * monthly_units, 2),
        "monthly_gross_profit": monthly_gross_profit,
        "customer_payback_months": payback_months,
        "cash_discipline_note": "Avoid open consignment; target cash-down or 7-14 day inventory turns.",
    }


def tool_calculate_dced_attribution(args: Dict[str, Any]) -> Dict[str, Any]:
    gross_income = float(args["gross_income_change"])
    deadweight = float(args.get("deadweight_pct", 20.0)) / 100.0
    displacement = float(args.get("displacement_pct", 10.0)) / 100.0
    substitution = float(args.get("substitution_pct", 0.0)) / 100.0
    attribution_factor = max(0.0, 1.0 - deadweight) * max(0.0, 1.0 - displacement) * max(0.0, 1.0 - substitution)
    net_additional_income = round(gross_income * attribution_factor, 2)
    total_person_days = float(args.get("total_person_days", 0.0))
    fte_jobs = round(total_person_days / 240.0, 2)
    return {
        "gross_income_change": round(gross_income, 2),
        "attribution_factor": round(attribution_factor, 4),
        "net_additional_income": net_additional_income,
        "fte_jobs_240d": fte_jobs,
    }


def tool_lint_proposal(args: Dict[str, Any]) -> Dict[str, Any]:
    text = str(args.get("text", ""))
    lower = text.lower()
    flags: List[str] = []
    if any(w in lower for w in ("free handout", "free distribution", "100% subsidy", "give away")):
        flags.append("DIRECT_HANDOUT_RISK: Replace free giveaways with cost-share, co-investment, or voucher exit.")
    if "100% attribution" in lower or "solely attributed" in lower:
        flags.append("DCED_ATTRIBUTION_TRAP: Never claim 100% attribution; deduct deadweight and displacement.")
    if not any(w in lower for w in ("private sector", "co-investment", "cost-share", "market actor", "dealer")):
        flags.append("MISSING_MARKET_PARTNER: Name the permanent private/community market actor and incentive.")
    if any(w in lower for w in ("fixed rate", "official peg", "cbm rate")):
        flags.append("FX_PEG_TRAP: Use market/UNORE invoice-date conversion rather than a fixed official peg.")
    return {
        "status": "PASS" if not flags else "WARN",
        "flag_count": len(flags),
        "flags": flags,
    }


TOOLS = [
    {
        "name": "search_local_msd",
        "description": "Offline SQLite FTS5 search across locally stored MSD/DCED/community knowledge packs.",
        "annotations": {"readOnlyHint": True},
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search keywords"},
                "limit": {"type": "integer", "default": 5},
            },
            "required": ["query"],
        },
    },
    {
        "name": "calculate_deal",
        "description": "Deterministic rural dealer margin and customer payback calculator.",
        "annotations": {"readOnlyHint": True},
        "inputSchema": {
            "type": "object",
            "properties": {
                "unit_cost": {"type": "number"},
                "unit_price": {"type": "number"},
                "monthly_units": {"type": "number"},
                "customer_monthly_benefit": {"type": "number", "default": 0},
            },
            "required": ["unit_cost", "unit_price", "monthly_units"],
        },
    },
    {
        "name": "calculate_dced_attribution",
        "description": "DCED Net Additional Income (NAI) and 240-day FTE jobs calculator.",
        "annotations": {"readOnlyHint": True},
        "inputSchema": {
            "type": "object",
            "properties": {
                "gross_income_change": {"type": "number"},
                "deadweight_pct": {"type": "number", "default": 20},
                "displacement_pct": {"type": "number", "default": 10},
                "substitution_pct": {"type": "number", "default": 0},
                "total_person_days": {"type": "number", "default": 0},
            },
            "required": ["gross_income_change"],
        },
    },
    {
        "name": "lint_proposal",
        "description": "Audit a draft MSD concept note for handout, attribution, and FX peg traps.",
        "annotations": {"readOnlyHint": True},
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
            },
            "required": ["text"],
        },
    },
]


def handle_request(conn: sqlite3.Connection, req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": APP_NAME, "version": APP_VERSION},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "search_local_msd":
                payload = tool_search_local_msd(conn, args)
            elif name == "calculate_deal":
                payload = tool_calculate_deal(args)
            elif name == "calculate_dced_attribution":
                payload = tool_calculate_dced_attribution(args)
            elif name == "lint_proposal":
                payload = tool_lint_proposal(args)
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {name}"},
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    db_path = Path(os.environ.get("MSD_OFFLINE_DB", str(DEFAULT_DB_PATH)))
    pack_dir = Path(os.environ.get("MSD_PACK_DIR", str(DEFAULT_PACK_DIR)))
    conn = init_db(db_path, pack_dir)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(conn, req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()

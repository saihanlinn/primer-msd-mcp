#!/usr/bin/env python3
"""Smoke test for offline_msd_mcp/server.py over stdio JSON-RPC 2.0."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SERVER = Path(__file__).resolve().parent / "server.py"


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ)
        env["MSD_OFFLINE_DB"] = str(Path(tmp) / "test.db")
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "search_local_msd", "arguments": {"query": "deadweight", "limit": 2}}},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "calculate_deal", "arguments": {"unit_cost": 80, "unit_price": 100, "monthly_units": 50, "customer_monthly_benefit": 25}}},
            {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "calculate_dced_attribution", "arguments": {"gross_income_change": 10000, "deadweight_pct": 20, "displacement_pct": 10, "total_person_days": 480}}},
            {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "lint_proposal", "arguments": {"text": "We will do free distribution with 100% attribution."}}},
        ]
        proc = subprocess.run(
            [sys.executable, str(SERVER)],
            input="\n".join(json.dumps(r) for r in requests) + "\n",
            capture_output=True,
            text=True,
            env=env,
            check=True,
        )
        lines = [json.loads(l) for l in proc.stdout.strip().splitlines() if l.strip()]
        assert len(lines) == 6, f"Expected 6 responses, got {len(lines)}"
        assert len(lines[1]["result"]["tools"]) == 4
        search_res = json.loads(lines[2]["result"]["content"][0]["text"])
        assert search_res["count"] >= 1, "Expected FTS5 match for deadweight"
        deal_res = json.loads(lines[3]["result"]["content"][0]["text"])
        assert deal_res["customer_payback_months"] == 4.0
        dced_res = json.loads(lines[4]["result"]["content"][0]["text"])
        assert dced_res["net_additional_income"] == 7200.0
        assert dced_res["fte_jobs_240d"] == 2.0
        lint_res = json.loads(lines[5]["result"]["content"][0]["text"])
        assert lint_res["status"] == "WARN" and lint_res["flag_count"] >= 2
        print("ALL_OFFLINE_MCP_TESTS_PASS")


if __name__ == "__main__":
    main()

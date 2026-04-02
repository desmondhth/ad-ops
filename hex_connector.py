"""
Ad Ops — Hex Analytics Connector

Triggers Hex project runs and retrieves results.
For full data access, use the Hex MCP connector in scheduled triggers.

Usage:
    python3 hex_connector.py run "Growth Bet Core Metrics"
    python3 hex_connector.py run "Revenue Overview"
    python3 hex_connector.py list
"""

import json
import os
import sys
import time
import requests

API_KEY = os.environ.get("HEX_API_KEY") or open(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
).read().split("=")[1].strip()

BASE = "https://app.hex.tech/api/v1"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

# Key projects for ad operations
PROJECTS = {
    "LTV Analysis": "019d1c6b-3b6a-7003-a6eb-f6b858981195",
    "Revenue Overview": "019badf4-d090-7005-9179-8e2796d6c3f0",
    "Growth Bet Core Metrics": "019badbb-9386-7007-9f15-2b7d63547d9f",
    "Product & Growth Metrics": "01998a85-8aa6-7003-86da-f32abbb36b52",
    "iOS User Journey Drop-Off": "019cba4c-b606-7003-b2b3-08a7e7adb89b",
    "Daily Active Users": "019ce4a4-5053-7003-a4e7-ab3e2fa1b1dd",
    "Web-to-App Funnel": "019ce6ad-a913-7003-a4cb-d2a5e5d6bde2",
    "User Segment Analysis": "019c92d1-2fb7-7004-b80b-c6fefdf5bbbd",
}


def list_projects():
    """List all available Hex projects."""
    resp = requests.get(f"{BASE}/projects", headers=HEADERS, params={"limit": 50})
    for p in resp.json().get("values", []):
        print(f"  {p['id'][:12]}... | {p['title']}")


def trigger_run(project_name):
    """Trigger a run for a named project. Returns run URL."""
    pid = PROJECTS.get(project_name)
    if not pid:
        # Search by partial name
        for name, id_ in PROJECTS.items():
            if project_name.lower() in name.lower():
                pid = id_
                project_name = name
                break

    if not pid:
        print(f"  Unknown project: {project_name}")
        print(f"  Available: {', '.join(PROJECTS.keys())}")
        return None

    print(f"  Running: {project_name} ({pid[:12]}...)")
    resp = requests.post(f"{BASE}/projects/{pid}/runs", headers=HEADERS, json={})

    if resp.status_code == 201:
        data = resp.json()
        run_id = data["runId"]
        run_url = data["runUrl"]
        print(f"  Run ID: {run_id[:12]}...")

        # Poll for completion
        for i in range(30):
            time.sleep(5)
            status_resp = requests.get(f"{BASE}/projects/{pid}/runs/{run_id}", headers=HEADERS)
            status = status_resp.json().get("status", "UNKNOWN")
            print(f"  [{i*5}s] {status}")
            if status == "COMPLETED":
                print(f"\n  Done! View results: {run_url}")
                return run_url
            elif status in ("ERRORED", "KILLED"):
                print(f"  Run failed: {status}")
                return None

        print("  Timeout waiting for run")
        return run_url
    else:
        print(f"  Error: {resp.status_code} — {resp.text[:200]}")
        return None


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 hex_connector.py list")
        print("  python3 hex_connector.py run 'Growth Bet Core Metrics'")
        sys.exit(0)

    cmd = sys.argv[1]
    if cmd == "list":
        list_projects()
    elif cmd == "run" and len(sys.argv) >= 3:
        trigger_run(" ".join(sys.argv[2:]))
    else:
        print("Unknown command. Use 'list' or 'run <project name>'")

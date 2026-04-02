"""
Ad Ops — Performance Feedback Loop

Pulls Meta campaign data, ranks creatives by ROAS/CPI,
identifies winning patterns, and logs insights.

Usage:
    python3 feedback_loop.py                    # Last 7 days, all active campaigns
    python3 feedback_loop.py --days 14          # Last 14 days
    python3 feedback_loop.py --campaign 12345   # Specific campaign
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.expanduser("~/Desktop/meta-ad-agent"))

import requests
from src.config import META_ACCESS_TOKEN, META_AD_ACCOUNT_ID, META_GRAPH_API_VERSION

API_BASE = f"https://graph.facebook.com/{META_GRAPH_API_VERSION}"
JOURNAL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "LEARNING_JOURNAL.md")
REPORT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")


def api_get(endpoint, params=None):
    if params is None:
        params = {}
    params["access_token"] = META_ACCESS_TOKEN
    resp = requests.get(f"{API_BASE}/{endpoint}", params=params)
    return resp.json()


def get_active_campaigns():
    """Get all active campaigns."""
    resp = api_get(f"{META_AD_ACCOUNT_ID}/campaigns", {
        "fields": "id,name,status,daily_budget",
        "effective_status": json.dumps(["ACTIVE"]),
        "limit": 50,
    })
    return resp.get("data", [])


def get_ad_performance(campaign_id, since, until):
    """Get ad-level performance for a campaign."""
    resp = api_get(f"{campaign_id}/insights", {
        "fields": "ad_id,ad_name,spend,impressions,clicks,ctr,actions,cost_per_action_type,purchase_roas",
        "time_range": json.dumps({"since": since, "until": until}),
        "level": "ad",
        "sort": "spend_descending",
        "limit": 30,
    })
    return resp.get("data", [])


def parse_ad_metrics(row):
    """Extract key metrics from an ad insights row."""
    spend = float(row.get("spend", 0))
    impr = int(row.get("impressions", 0))
    clicks = int(row.get("clicks", 0))
    ctr = float(row.get("ctr", 0))

    installs = 0
    purchases = 0
    cpi = 0
    cpa = 0
    roas = 0

    for a in row.get("actions", []):
        if a["action_type"] == "mobile_app_install":
            installs = int(a["value"])
        if a["action_type"] in ("purchase", "omni_purchase"):
            purchases = max(purchases, int(a["value"]))

    for c in row.get("cost_per_action_type", []):
        if c["action_type"] == "mobile_app_install":
            cpi = float(c["value"])
        if c["action_type"] in ("purchase", "omni_purchase"):
            cpa = max(cpa, float(c["value"]))

    for r in row.get("purchase_roas", []):
        if r["action_type"] in ("omni_purchase", "purchase"):
            roas = max(roas, float(r["value"]))

    return {
        "ad_id": row.get("ad_id"),
        "ad_name": row.get("ad_name", ""),
        "spend": spend,
        "impressions": impr,
        "clicks": clicks,
        "ctr": ctr,
        "installs": installs,
        "purchases": purchases,
        "cpi": cpi,
        "cpa_purchase": cpa,
        "roas": roas,
    }


def analyze_patterns(all_ads):
    """Identify winning patterns across all ads."""
    if not all_ads:
        return {}

    # Sort by ROAS
    by_roas = sorted([a for a in all_ads if a["roas"] > 0], key=lambda x: -x["roas"])
    by_spend = sorted(all_ads, key=lambda x: -x["spend"])

    # Top performers
    top_roas = by_roas[:5] if by_roas else []
    top_spend = by_spend[:5]
    bleeders = [a for a in all_ads if a["spend"] > 100 and a["roas"] < 0.8 and a["roas"] > 0]
    zeros = [a for a in all_ads if a["spend"] > 50 and a["purchases"] == 0]

    # Pattern extraction from ad names
    hook_words = {}
    for ad in top_roas:
        name = ad["ad_name"].lower()
        for word in ["solo", "leveling", "maki", "toji", "villain", "lock", "npc",
                      "duolingo", "anime", "rpg", "quest", "discipline", "gojo",
                      "demon", "slayer", "naruto", "ippo", "phonk"]:
            if word in name:
                if word not in hook_words:
                    hook_words[word] = {"count": 0, "total_roas": 0}
                hook_words[word]["count"] += 1
                hook_words[word]["total_roas"] += ad["roas"]

    winning_keywords = {k: v["total_roas"] / v["count"]
                        for k, v in hook_words.items() if v["count"] >= 1}

    return {
        "top_roas": top_roas,
        "top_spend": top_spend,
        "bleeders": bleeders,
        "zeros": zeros,
        "winning_keywords": dict(sorted(winning_keywords.items(), key=lambda x: -x[1])),
    }


def write_report(campaigns_data, analysis, since, until):
    """Write performance report to reports/ directory."""
    os.makedirs(REPORT_DIR, exist_ok=True)
    report_path = os.path.join(REPORT_DIR, f"performance_{since}_to_{until}.md")

    lines = [
        f"# Creative Performance Report",
        f"**Period:** {since} to {until}",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
    ]

    # Top performers
    lines.append("## Top Performers by ROAS")
    lines.append("| Ad | Spend | Purchases | ROAS | CPA |")
    lines.append("|---|---:|---:|---:|---:|")
    for ad in analysis.get("top_roas", []):
        lines.append(f"| {ad['ad_name'][:50]} | {ad['spend']:.0f} | {ad['purchases']} | {ad['roas']:.2f}x | {ad['cpa_purchase']:.0f} |")

    lines.append("")

    # Bleeders
    bleeders = analysis.get("bleeders", [])
    if bleeders:
        lines.append("## Bleeders (ROAS < 0.8x with significant spend)")
        lines.append("| Ad | Spend | Purchases | ROAS | Action |")
        lines.append("|---|---:|---:|---:|---|")
        for ad in bleeders:
            lines.append(f"| {ad['ad_name'][:50]} | {ad['spend']:.0f} | {ad['purchases']} | {ad['roas']:.2f}x | Consider pausing |")
        lines.append("")

    # Zero purchase ads
    zeros = analysis.get("zeros", [])
    if zeros:
        lines.append("## Zero Purchase Ads (spending but no conversions)")
        for ad in zeros:
            lines.append(f"- **{ad['ad_name'][:50]}** — HKD {ad['spend']:.0f} spent, 0 purchases")
        lines.append("")

    # Winning patterns
    keywords = analysis.get("winning_keywords", {})
    if keywords:
        lines.append("## Winning Patterns")
        lines.append("Keywords found in top-performing ad names:")
        for word, avg_roas in list(keywords.items())[:10]:
            lines.append(f"- **{word}** — avg ROAS: {avg_roas:.2f}x")
        lines.append("")

    # Recommendations
    lines.append("## Recommendations")
    if bleeders:
        lines.append(f"- **Pause {len(bleeders)} bleeders** — saving HKD {sum(a['spend'] for a in bleeders):.0f}/period")
    if zeros:
        lines.append(f"- **Kill {len(zeros)} zero-purchase ads** — wasting HKD {sum(a['spend'] for a in zeros):.0f}/period")
    if keywords:
        top_keyword = list(keywords.keys())[0]
        lines.append(f"- **Double down on '{top_keyword}' angle** — highest avg ROAS in winning ads")
    lines.append("")

    with open(report_path, "w") as f:
        f.write("\n".join(lines))

    print(f"  Report: {report_path}")
    return report_path


def log_to_journal(analysis, since, until):
    """Append insights to the learning journal."""
    today = datetime.now().strftime("%Y-%m-%d")
    entries = [f"\n## {today} — Performance Feedback ({since} to {until})\n"]

    top = analysis.get("top_roas", [])
    if top:
        entries.append(f"**Top performer:** {top[0]['ad_name'][:50]} (ROAS {top[0]['roas']:.2f}x)")

    keywords = analysis.get("winning_keywords", {})
    if keywords:
        top_3 = list(keywords.items())[:3]
        entries.append(f"**Winning angles:** {', '.join(f'{k} ({v:.2f}x)' for k, v in top_3)}")

    bleeders = analysis.get("bleeders", [])
    if bleeders:
        entries.append(f"**Bleeders to pause:** {len(bleeders)} ads below 0.8x ROAS")

    entries.append("")

    with open(JOURNAL_PATH, "a") as f:
        f.write("\n".join(entries))

    print(f"  Journal updated: {JOURNAL_PATH}")


def main():
    parser = argparse.ArgumentParser(description="Performance Feedback Loop")
    parser.add_argument("--days", type=int, default=7, help="Lookback days (default: 7)")
    parser.add_argument("--campaign", help="Specific campaign ID")
    args = parser.parse_args()

    until = datetime.now().strftime("%Y-%m-%d")
    since = (datetime.now() - timedelta(days=args.days)).strftime("%Y-%m-%d")

    print(f"\n  Ad Ops — Performance Feedback Loop")
    print(f"  Period: {since} to {until}\n")

    # Get campaigns
    if args.campaign:
        campaigns = [{"id": args.campaign, "name": "specified"}]
    else:
        print("  Fetching active campaigns...")
        campaigns = get_active_campaigns()
        print(f"  Found {len(campaigns)} active campaigns\n")

    # Pull ad-level data
    all_ads = []
    for camp in campaigns:
        print(f"  [{camp['name'][:40]}]...", end=" ", flush=True)
        ads = get_ad_performance(camp["id"], since, until)
        parsed = [parse_ad_metrics(a) for a in ads]
        all_ads.extend(parsed)
        active = len([a for a in parsed if a["spend"] > 0])
        print(f"{active} active ads")

    print(f"\n  Total: {len(all_ads)} ads across {len(campaigns)} campaigns")

    # Analyze
    print("  Analyzing patterns...")
    analysis = analyze_patterns(all_ads)

    # Output
    write_report(campaigns, analysis, since, until)
    log_to_journal(analysis, since, until)

    # Summary
    print(f"\n  Summary:")
    top = analysis.get("top_roas", [])
    if top:
        print(f"  Best: {top[0]['ad_name'][:40]} — ROAS {top[0]['roas']:.2f}x")
    bleeders = analysis.get("bleeders", [])
    print(f"  Bleeders: {len(bleeders)} ads to consider pausing")
    zeros = analysis.get("zeros", [])
    print(f"  Zero-purchase: {len(zeros)} ads wasting budget")
    keywords = analysis.get("winning_keywords", {})
    if keywords:
        print(f"  Top angle: '{list(keywords.keys())[0]}'")
    print()


if __name__ == "__main__":
    main()

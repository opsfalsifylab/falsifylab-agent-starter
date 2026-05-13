#!/usr/bin/env python3
"""daily_research_agent — example agent loop using FalsifyLab tools.

Calls the FalsifyLab data API directly (free tier — no signup) and
produces a daily research brief. Demonstrates the data plumbing without
requiring an LLM client; you can layer your own agent on top.

Usage:
    python daily_research_agent.py           # human-readable digest
    python daily_research_agent.py --json    # JSON for downstream piping
"""
from __future__ import annotations
import argparse, json, os, urllib.request, urllib.error
from datetime import datetime, timezone

BASE = "https://falsifylab.com"
API_KEY = os.environ.get("FL_API_KEY", "")


def fetch(path: str) -> dict | list | None:
    headers = {"User-Agent": "FalsifyLab-AgentStarter/0.1"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    req = urllib.request.Request(f"{BASE}{path}", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        print(f"  [warn] {path} HTTP {e.code}")
        return None
    except Exception as e:
        print(f"  [warn] {path} fail: {e}")
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="emit JSON instead of text")
    args = ap.parse_args()

    macro = fetch("/api/macro") or {}
    f4 = fetch("/api/form4/clusters?limit=3") or {}
    s8 = fetch("/api/sec8k/today?limit=3") or {}
    conf = fetch("/api/confluence?min_signals=2&limit=5") or {}

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    brief = {
        "date": today,
        "macro_keys": [],
        "form4_clusters": [],
        "sec8k_material": [],
        "confluence": {"equity": [], "crypto": []},
    }

    for it in (macro.get("items") or []):
        if it.get("key") in ("SPX", "VIX", "BTC", "ETH", "UST10Y", "DXY", "GOLD", "WTI"):
            brief["macro_keys"].append({
                "key": it["key"],
                "last": it.get("last"),
                "pct_1d": round(it.get("pct_1d") or 0, 2),
                "pct_5d": round(it.get("pct_5d") or 0, 2),
            })

    for c in (f4.get("items") or []):
        if c.get("is_buy_cluster") and c.get("filer_count", 0) >= 3:
            brief["form4_clusters"].append({
                "ticker": c["ticker"],
                "filer_count": c["filer_count"],
                "total_buy_usd": c.get("total_buy_usd"),
            })

    for k in (s8.get("items") or []):
        material = [i for i in (k.get("items") or [])
                     if i in {"1.01", "1.03", "2.01", "2.02", "4.02", "5.02", "8.01"}]
        if material:
            brief["sec8k_material"].append({
                "ticker": k["ticker"],
                "items": material,
                "filed_at": k.get("filed_at"),
            })

    brief["confluence"]["equity"] = (conf.get("equity") or [])[:3]
    brief["confluence"]["crypto"] = (conf.get("crypto") or [])[:3]

    if args.json:
        print(json.dumps(brief, indent=2, default=str))
        return 0

    # Human-readable text
    print(f"=== FalsifyLab daily brief — {today} ===\n")
    print("MACRO TAPE:")
    for m in brief["macro_keys"]:
        print(f"  {m['key']:8s} = {m['last']:>10} | 1d {m['pct_1d']:+.2f}%  5d {m['pct_5d']:+.2f}%")
    print()
    if brief["form4_clusters"]:
        print("FORM 4 BUY CLUSTERS (3+ insiders, 24h):")
        for c in brief["form4_clusters"]:
            print(f"  {c['ticker']:8s}: {c['filer_count']} insiders, "
                  f"${(c.get('total_buy_usd') or 0)/1e6:.2f}M")
        print()
    else:
        print("FORM 4 BUY CLUSTERS: none today.\n")

    if brief["sec8k_material"]:
        print("SEC 8-K MATERIAL TODAY:")
        for k in brief["sec8k_material"]:
            print(f"  {k['ticker']:8s}: items={','.join(k['items'])}")
        print()
    else:
        print("SEC 8-K MATERIAL: none today.\n")

    if brief["confluence"]["equity"] or brief["confluence"]["crypto"]:
        print("CONFLUENCE (signals stacking on same asset):")
        for e in brief["confluence"]["equity"]:
            sigs = e.get("signals") or []
            kinds = ",".join(s.get("kind", "?") for s in sigs)
            print(f"  {e.get('ticker','?'):8s} ({len(sigs)} signals): {kinds}")
        for c in brief["confluence"]["crypto"]:
            sigs = c.get("signals") or []
            kinds = ",".join(s.get("kind", "?") for s in sigs)
            print(f"  {c.get('asset','?'):8s} ({len(sigs)} signals): {kinds}")
    else:
        print("CONFLUENCE: nothing below 2-signal threshold.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

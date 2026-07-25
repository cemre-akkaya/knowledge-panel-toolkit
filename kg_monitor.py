#!/usr/bin/env python3
"""
Knowledge Graph monitor for entity engineering.

Queries Google's Knowledge Graph Search API for a person and records whether
Google recognizes them as an entity, the KGMID, and the resultScore (a proxy
for Google's confidence). Use for the Phase-1 baseline and the Phase-4 weekly
monitor.

Setup:
    Enable "Knowledge Graph Search API" on a GCP project, create an API key,
    then: export GOOGLE_KG_API_KEY="..."

Usage:
    python3 kg_monitor.py                 # query default entity, print + log
    python3 kg_monitor.py --baseline      # also (re)write kg_baseline.json
    python3 kg_monitor.py --name "Cemre Akkaya"
"""
import argparse
import csv
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://kgsearch.googleapis.com/v1/entities:search"
HERE = os.path.dirname(os.path.abspath(__file__))
BASELINE = os.path.join(HERE, "kg_baseline.json")
LOG = os.path.join(HERE, "kg_log.csv")

DEFAULT_NAME = "Cemre Akkaya"
# Extra context to disambiguate from any namesakes when scoring the top hit.
EXPECT_TOKENS = ["marketing", "commercial", "desertcart", "revenue", "ecommerce"]


def query(name, api_key, limit=10):
    params = {
        "query": name,
        "key": api_key,
        "limit": limit,
        "types": "Person",
        "languages": "en",
    }
    url = f"{API}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def best_match(data, name):
    """Return (element, is_probably_her) for the top Person result."""
    items = data.get("itemListElement", [])
    if not items:
        return None, False
    top = items[0]
    result = top.get("result", {})
    blob = json.dumps(result).lower()
    is_her = name.split()[0].lower() in blob and any(t in blob for t in EXPECT_TOKENS)
    return top, is_her


def summarize(name, data):
    top, is_her = best_match(data, name)
    ts = datetime.now(timezone.utc).isoformat()
    if not top:
        return {
            "timestamp": ts, "name": name, "entity_found": False,
            "kgmid": None, "result_score": 0.0, "matches_her": False,
            "detailed_desc": None, "num_results": 0,
        }
    result = top.get("result", {})
    return {
        "timestamp": ts,
        "name": name,
        "entity_found": True,
        "kgmid": result.get("@id"),
        "result_score": round(float(top.get("resultScore", 0.0)), 2),
        "matches_her": is_her,
        "entity_name": result.get("name"),
        "entity_types": result.get("@type"),
        "description": result.get("description"),
        "detailed_desc": (result.get("detailedDescription") or {}).get("articleBody"),
        "url": result.get("url"),
        "num_results": len(data.get("itemListElement", [])),
    }


def append_log(row):
    fields = ["timestamp", "name", "entity_found", "matches_her",
              "result_score", "kgmid", "entity_name", "description"]
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default=DEFAULT_NAME)
    ap.add_argument("--baseline", action="store_true")
    args = ap.parse_args()

    api_key = os.environ.get("GOOGLE_KG_API_KEY")
    if not api_key:
        print("ERROR: set GOOGLE_KG_API_KEY (see README.md for 2-min setup).",
              file=sys.stderr)
        sys.exit(1)

    try:
        data = query(args.name, api_key)
    except Exception as e:  # noqa: BLE001
        print(f"ERROR querying KG API: {e}", file=sys.stderr)
        sys.exit(2)

    summary = summarize(args.name, data)
    append_log(summary)

    if args.baseline:
        with open(BASELINE, "w") as f:
            json.dump(summary, f, indent=2)
        print(f"Baseline written to {BASELINE}")

    print(json.dumps(summary, indent=2))
    if summary["entity_found"] and summary["matches_her"]:
        print(f"\n>> Google recognizes the entity. Score: {summary['result_score']} "
              f"| KGMID: {summary['kgmid']}")
        print(">> A recognized entity is the precondition for a Knowledge Panel.")
    elif summary["entity_found"]:
        print("\n>> A Person entity exists for this name but may be a NAMESAKE, "
              "not her. Check the description/url above.")
    else:
        print("\n>> No entity yet. Keep building signals (Wikidata + sameAs + citations).")


if __name__ == "__main__":
    main()

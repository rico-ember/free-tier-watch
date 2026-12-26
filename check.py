#!/usr/bin/env python3
"""Read-only liveness and verification-age check. HTTP success is not verification."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
import urllib.request

UA = {"User-Agent": "free-tier-watch/1.0 (+https://github.com/rico-ember/free-tier-watch)"}
REGISTRY = Path(__file__).resolve().with_name("providers.json")


def ping(url):
    req = urllib.request.Request(url, headers=UA, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.geturl()
    except HTTPError as exc:
        return exc.code, exc.geturl()
    except (URLError, OSError, ValueError) as exc:
        return str(exc), url


def classify(status):
    if not isinstance(status, int):
        return "network_error"
    if 200 <= status < 300:
        return "reachable"
    if status in (401, 403):
        return "access_restricted"
    if status == 429:
        return "rate_limited"
    return "http_error"


def inspect_provider(p, today, max_age):
    verified = date.fromisoformat(p["last_verified"])
    age = (today - verified).days
    status, final = ping(p["url"])
    outcome = classify(status)
    # A redirect to the recorded expected_final_url is normal (consoles
    # bounce to /home, /welcome, ...); only an unexpected landing flags.
    expected_final = p.get("expected_final_url", p["url"])
    unexpected_redirect = final != expected_final
    return {"name": p["name"], "url": p["url"], "status": status,
            "final_url": final, "ok": outcome == "reachable",
            "recorded_status": p["status"], "last_verified": p["last_verified"],
            "outcome": outcome, "verification_age_days": age,
            "stale": age > max_age, "future_date": age < 0,
            "redirected": final != p["url"],
            "unexpected_redirect": unexpected_redirect,
            "needs_review": outcome != "reachable" or age > max_age
                            or age < 0 or unexpected_redirect}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit only JSON to stdout")
    parser.add_argument("--max-age", type=int, default=7, help="Maximum verification age in days")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent requests (1-8)")
    args = parser.parse_args(argv)
    if args.max_age < 0 or not 1 <= args.workers <= 8:
        parser.error("max-age must be nonnegative and workers must be 1-8")
    today = datetime.now(timezone.utc).date()
    try:
        with REGISTRY.open(encoding="utf-8") as f:
            providers = json.load(f)["providers"]
        # Validate required fields before making network requests.
        if not isinstance(providers, list):
            raise ValueError("providers must be a list")
        for p in providers:
            for key in ("name", "url", "status", "last_verified"):
                if not isinstance(p[key], str) or not p[key]:
                    raise ValueError(f"invalid {key}")
            if not p["url"].startswith(("https://", "http://")):
                raise ValueError("provider URL must use HTTP(S)")
            date.fromisoformat(p["last_verified"])
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(lambda p: inspect_provider(p, today, args.max_age), providers))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Registry error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            flag = "!!" if r["needs_review"] else "OK"
            moved = f" -> {r['final_url']}" if r["redirected"] else ""
            print(f"{flag} {r['name']}: {r['outcome']} ({r['status']}){moved} "
                  f"(verified {r['last_verified']}, age {r['verification_age_days']}d)")
        count = sum(r["needs_review"] for r in results)
        print(f"{count} provider(s) need manual review; no verification dates changed.")
    return int(any(r["needs_review"] for r in results))


if __name__ == "__main__":
    sys.exit(main())

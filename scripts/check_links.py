#!/usr/bin/env python3
"""Verify that URLs return HTTP 200 and keep required query parameters.

This is a generalized version of a check the X content team runs before a
job post is handed to the human in the loop: the listing must open, and
referral / campaign query parameters must still be present after redirects.

Usage:
  python3 scripts/check_links.py URL [URL ...]
  python3 scripts/check_links.py --require utm_source,utm_medium URL
  python3 scripts/check_links.py --file urls.txt
  python3 scripts/check_links.py --json prova/check.json

A text file has one URL per line (# comments and blank lines are ignored).
A JSON file is either a list of {"url": "..."} objects, or {"urls": [...]}.

Exit status is 0 only when every URL returns 200 and every required query
parameter from the original URL (or from --require) is still present, with
the same value, on the final URL.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

USER_AGENT = (
    "GrokBotAgentOps-link-check/1.0 "
    "(+https://github.com/Marcusvlajr/grok-bot-agent-ops)"
)
TIMEOUT_SECONDS = 30


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("urls", nargs="*", help="URLs to check")
    parser.add_argument("--file", "-f", help="Text file with one URL per line")
    parser.add_argument("--json", "-j", help="JSON file with a list of URL objects")
    parser.add_argument(
        "--require",
        help="Comma-separated query keys that must survive redirects. "
        "Default: every query key present on the original URL.",
    )
    parser.add_argument(
        "--max-redirects",
        type=int,
        default=10,
        help="Maximum number of redirects to follow (default: 10)",
    )
    return parser.parse_args()


def load_urls(args: argparse.Namespace) -> list[str]:
    urls: list[str] = list(args.urls)
    if args.file:
        with open(args.file, encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if line and not line.startswith("#"):
                    urls.append(line)
    if args.json:
        with open(args.json, encoding="utf-8") as handle:
            payload: Any = json.load(handle)
        if isinstance(payload, dict) and "urls" in payload:
            payload = payload["urls"]
        if not isinstance(payload, list):
            raise SystemExit("JSON must be a list, or an object with a 'urls' list")
        for item in payload:
            if isinstance(item, str):
                urls.append(item)
            elif isinstance(item, dict) and item.get("url"):
                urls.append(str(item["url"]))
            else:
                raise SystemExit(f"Cannot read a URL from JSON item: {item!r}")
    if not urls:
        raise SystemExit("No URLs given. Pass URL arguments, --file, or --json.")
    return urls


def query_map(url: str) -> dict[str, list[str]]:
    return urllib.parse.parse_qs(urllib.parse.urlparse(url).query, keep_blank_values=True)


def required_keys(url: str, require: str | None) -> list[str]:
    if require:
        return [key.strip() for key in require.split(",") if key.strip()]
    return list(query_map(url).keys())


def missing_params(original: str, final: str, keys: list[str]) -> list[str]:
    before = query_map(original)
    after = query_map(final)
    missing: list[str] = []
    for key in keys:
        if key not in after or after[key] != before.get(key, after[key]):
            missing.append(key)
    return missing


class LimitedRedirectHandler(urllib.request.HTTPRedirectHandler):
    def __init__(self, max_redirects: int) -> None:
        self.max_redirects = max_redirects
        self.redirects = 0
        self.trail: list[str] = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        self.redirects += 1
        if self.redirects > self.max_redirects:
            raise urllib.error.HTTPError(
                newurl, code, f"Too many redirects (max {self.max_redirects})", headers, fp
            )
        self.trail.append(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def check_one(url: str, require: str | None, max_redirects: int) -> dict[str, Any]:
    keys = required_keys(url, require)
    handler = LimitedRedirectHandler(max_redirects)
    opener = urllib.request.build_opener(handler)
    request = urllib.request.Request(
        url,
        method="GET",
        headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/json,*/*"},
    )
    result: dict[str, Any] = {
        "url": url,
        "ok": False,
        "status": None,
        "final_url": None,
        "redirects": 0,
        "required_params": keys,
        "params_kept": False,
        "missing_params": [],
        "error": None,
    }
    try:
        with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
            final = response.geturl()
            status = response.getcode()
            missing = missing_params(url, final, keys) if keys else []
            result.update(
                {
                    "status": status,
                    "final_url": final,
                    "redirects": handler.redirects,
                    "params_kept": not missing,
                    "missing_params": missing,
                    "ok": status == 200 and not missing,
                }
            )
    except urllib.error.HTTPError as exc:
        final = exc.geturl() if hasattr(exc, "geturl") else url
        missing = missing_params(url, final, keys) if keys else []
        result.update(
            {
                "status": exc.code,
                "final_url": final,
                "redirects": handler.redirects,
                "params_kept": not missing,
                "missing_params": missing,
                "error": str(exc.reason or exc),
                "ok": False,
            }
        )
    except Exception as exc:  # noqa: BLE001 — surface any network failure as a failed check
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result


def main() -> int:
    args = parse_args()
    urls = load_urls(args)
    results = [check_one(url, args.require, args.max_redirects) for url in urls]
    print(json.dumps(results, indent=2, ensure_ascii=False))
    passed = sum(1 for item in results if item["ok"])
    print(f"\n{passed}/{len(results)} passed", file=sys.stderr)
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())

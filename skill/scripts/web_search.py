#!/usr/bin/env python3
"""
tavily-web-search  —  DuckDuckGo-based web search skill (no API key required)
Usage:
    python web_search.py --query "..." [--max-results 5] [--format raw|brave|md] [--region wt-wt] [--lang zh-CN]
"""

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
import urllib.error
import re

DDG_URL = "https://html.duckduckgo.com/html/"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Content-Type": "application/x-www-form-urlencoded",
    "Referer": "https://duckduckgo.com/",
}


# ── helpers ────────────────────────────────────────────────────────────────

def _strip_tags(html: str) -> str:
    """Remove HTML tags and decode common entities."""
    text = re.sub(r"<[^>]+>", "", html)
    text = (
        text.replace("&amp;", "&")
            .replace("&lt;", "<")
            .replace("&gt;", ">")
            .replace("&quot;", '"')
            .replace("&#x27;", "'")
            .replace("&nbsp;", " ")
    )
    return re.sub(r"\s+", " ", text).strip()


def _clean_ddg_url(url: str) -> str:
    """Unwrap DuckDuckGo redirect URLs."""
    if "//duckduckgo.com/l/?" in url or url.startswith("/l/?"):
        qs = url.split("?", 1)[-1]
        params = urllib.parse.parse_qs(qs)
        if "uddg" in params:
            return urllib.parse.unquote(params["uddg"][0])
    return url


def _fetch_ddg(query: str, region: str, max_results: int) -> list:
    """POST to DDG HTML endpoint and parse result blocks."""
    body = urllib.parse.urlencode({
        "q": query,
        "kl": region,
        "s": "0",
        "dc": str(max_results + 5),
        "v": "l",
        "o": "json",
        "api": "d.js",
    }).encode("utf-8")

    req = urllib.request.Request(DDG_URL, data=body, headers=HEADERS, method="POST")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                html = resp.read().decode("utf-8", errors="replace")
            break
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise SystemExit(f"HTTP error {e.code}: {e.reason}")
        except Exception as e:
            raise SystemExit(f"Request failed: {e}")

    # Parse result blocks  <div class="result results_links ...">
    results = []
    blocks = re.findall(
        r'<div[^>]+class="[^"]*result[^"]*results_links[^"]*"[^>]*>(.*?)</div>\s*</div>\s*</div>',
        html, re.S
    )
    for block in blocks:
        # title + URL
        title_m = re.search(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        if not title_m:
            continue
        raw_url = title_m.group(1)
        url = _clean_ddg_url(raw_url)
        if not url.startswith("http"):
            continue
        title = _strip_tags(title_m.group(2))

        # snippet
        snippet_m = re.search(r'class="result__snippet"[^>]*>(.*?)</(?:a|span)>', block, re.S)
        snippet = _strip_tags(snippet_m.group(1)) if snippet_m else ""

        results.append({"title": title, "url": url, "snippet": snippet})
        if len(results) >= max_results:
            break

    return results


# ── output formatters ──────────────────────────────────────────────────────

def _to_raw(query: str, results: list) -> dict:
    return {
        "query": query,
        "results": [
            {"title": r["title"], "url": r["url"], "content": r["snippet"]}
            for r in results
        ],
    }


def _to_brave(query: str, results: list) -> dict:
    return {
        "query": query,
        "results": results,  # already title/url/snippet
    }


def _to_md(query: str, results: list) -> str:
    lines = [f"**{query}** 搜索结果\n"]
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. **{r['title']}**")
        lines.append(f"   {r['url']}")
        if r["snippet"]:
            lines.append(f"   > {r['snippet']}")
    return "\n".join(lines) + "\n"


# ── CLI ────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(
        description="DuckDuckGo web search — no API key required"
    )
    ap.add_argument("--query", "-q", required=True, help="Search query")
    ap.add_argument("--max-results", "-n", type=int, default=5,
                    help="Max results to return (1-10, default 5)")
    ap.add_argument("--region", default="wt-wt",
                    help="DDG region code, e.g. cn-zh, us-en, wt-wt (default)")
    ap.add_argument("--format", default="raw",
                    choices=["raw", "brave", "md"],
                    help="Output format: raw (default) | brave | md")
    args = ap.parse_args()

    n = max(1, min(args.max_results, 10))
    results = _fetch_ddg(args.query, args.region, n)

    if not results:
        raise SystemExit("No results found. DuckDuckGo may have rate-limited this request.")

    if args.format == "md":
        sys.stdout.write(_to_md(args.query, results))
    elif args.format == "brave":
        json.dump(_to_brave(args.query, results), sys.stdout, ensure_ascii=False)
        sys.stdout.write("\n")
    else:
        json.dump(_to_raw(args.query, results), sys.stdout, ensure_ascii=False)
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()

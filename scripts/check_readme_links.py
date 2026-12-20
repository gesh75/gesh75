#!/usr/bin/env python3
"""HEAD-check outbound URLs in README.md. Skip known social bot-walls.

Standard library only. URLs are checked concurrently, but results are
printed in the original README order. Plain ``http://`` URLs and redirects
are warnings (non-failing); transport errors (status 0) and HTTP status
>= 400 fail the check.
"""
from __future__ import annotations

import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
SKIP_HOSTS = ("linkedin.com", "x.com", "twitter.com")
GET_FALLBACK_STATUSES = (400, 403, 405, 501, 999)
RETRY_STATUSES = (429, 502, 503, 504)
BACKOFF_SECONDS = (1, 2)
USER_AGENT = "gesh75-linkcheck/1"
URL_RE = re.compile(r"https?://[^\s<>\"'\[\]]+")
_TRAILING_CHARS = "`*.,;:"


def _clean_url(raw: str) -> str:
    url = raw
    while url:
        if url[-1] == "_":
            # Strip a Markdown bold wrapper (__url__), but preserve a
            # single trailing underscore: it can be part of the URL path.
            run = len(url) - len(url.rstrip("_"))
            if run < 2:
                break
            url = url[:-run]
            continue
        if url[-1] in _TRAILING_CHARS:
            url = url[:-1]
            continue
        # Strip a closing paren that is not balanced by an opening one,
        # e.g. the ")" terminating a Markdown link, while keeping
        # balanced pairs that are part of the URL itself.
        if url[-1] == ")" and url.count(")") > url.count("("):
            url = url[:-1]
            continue
        break
    return url


def urls_from(text: str) -> list[str]:
    seen: dict[str, None] = {}
    for raw in URL_RE.findall(text):
        url = _clean_url(raw)
        if url and url not in seen:
            seen[url] = None
    return list(seen)


def host_of(url: str) -> str:
    return (urlparse(url).hostname or "").lower()


def is_skipped_host(host: str) -> bool:
    return any(host == skipped or host.endswith("." + skipped) for skipped in SKIP_HOSTS)


def _request(url: str, method: str) -> tuple[int, str]:
    """Single HTTP attempt. Never raises: HTTP errors map to their status
    code, transport/timeout/SSL failures map to (0, "Type: message")."""
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status, resp.url
    except urllib.error.HTTPError as exc:
        return exc.code, url
    except Exception as exc:  # noqa: BLE001 — report any transport failure
        return 0, f"{type(exc).__name__}: {exc}"


def check(url: str) -> tuple[int, str]:
    """Check one URL, retrying transient failures with short backoff."""
    status, detail = 0, ""
    for attempt in range(len(BACKOFF_SECONDS) + 1):
        status, detail = _request(url, "HEAD")
        if status in GET_FALLBACK_STATUSES:
            # _request never raises: a transport failure in the GET
            # fallback comes back as (0, ...) and flows into the same
            # retry logic below instead of crashing or failing fast.
            status, detail = _request(url, "GET")
        if (status == 0 or status in RETRY_STATUSES) and attempt < len(BACKOFF_SECONDS):
            time.sleep(BACKOFF_SECONDS[attempt])
            continue
        return status, detail
    return status, detail


def main() -> int:
    urls = urls_from(README.read_text(encoding="utf-8"))
    if not urls:
        print("no URLs found in README.md", file=sys.stderr)
        return 1

    hosts = [host_of(url) for url in urls]
    skipped = [is_skipped_host(host) for host in hosts]
    to_check = [url for url, is_skipped in zip(urls, skipped) if not is_skipped]
    with ThreadPoolExecutor(max_workers=6) as executor:
        results = list(executor.map(check, to_check))

    results_by_index: dict[int, tuple[int, str]] = {}
    result_iter = iter(results)
    for index, is_skipped in enumerate(skipped):
        if not is_skipped:
            results_by_index[index] = next(result_iter)

    failed = 0
    for index, url in enumerate(urls):
        if skipped[index]:
            print(f"SKIP {url}")
            continue
        status, detail = results_by_index[index]
        suffix = f" -> {detail}" if detail != url else ""
        if status == 0 or status >= 400:
            print(f"FAIL {status} {url}{suffix}")
            failed += 1
            continue
        warnings: list[str] = []
        if url.startswith("http://"):
            warnings.append("http://")
        if detail != url and detail:
            warnings.append("redirect")
        if warnings:
            print(f"WARN {status} {url}{suffix} ({'; '.join(warnings)})")
        else:
            print(f"OK   {status} {url}{suffix}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

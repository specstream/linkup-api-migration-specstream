"""Linkup's /search, answered by SpecStream, with the standard library only (Python 3.9+).

The one line that moves: BASE. Linkup's body, Bearer header and reply stay as they are.

    export SPECSTREAM_API_KEY=your_key
    python python/linkup_search.py "which EU startups raised a Series B in November 2026"
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

BASE = os.environ.get("LINKUP_BASE_URL", "https://api.specstream.ai/linkup/v1")  # was https://api.linkup.so/v1


class LinkupError(RuntimeError):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(f"HTTP {status} {code}: {message}")
        self.status, self.code, self.message = status, code, message


def search(q: str, depth: str = "standard", output_type: str = "searchResults", key: str | None = None, **more) -> dict:
    """POST /search: q, depth (flash, fast, standard, deep), outputType (searchResults, sourcedAnswer, structured),
    and Linkup's options (includeDomains, excludeDomains, fromDate, toDate, maxResults, structuredOutputSchema)."""
    key = key if key is not None else os.environ.get("SPECSTREAM_API_KEY", "")
    body = {"q": q, "depth": depth, "outputType": output_type, **more}
    request = urllib.request.Request(
        f"{BASE}/search", data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "linkup-migration-example/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as error:
        try:
            detail = json.load(error).get("error") or {}
        except ValueError:
            detail = {}
        finally:
            error.close()
        raise LinkupError(error.code, str(detail.get("code") or ""), str(detail.get("message") or error.reason)) from None


def results(reply: dict) -> list[dict]:
    """searchResults' results[] as (name, url, content), with a missing field read as empty."""
    return [{"name": r.get("name") or "", "url": r.get("url") or "", "content": r.get("content") or ""}
            for r in reply.get("results") or []]


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    try:
        reply = search(" ".join(argv), output_type="sourcedAnswer")
    except LinkupError as error:
        print(error, file=sys.stderr)
        return 1
    print(f"Answer: {reply.get('answer') or '(none printed by the pages)'}\n")
    for source in reply.get("sources") or []:
        print(f"  {source.get('name') or ''}\n  {source.get('url') or ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

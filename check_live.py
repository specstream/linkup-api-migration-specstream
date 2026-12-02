"""Check the live route without a key. Spends nothing: a call with no key, or a made up key, is refused before any search.

    python check_live.py
"""
import json
import urllib.error
import urllib.request

BASE = "https://api.specstream.ai/linkup"


def call(url, key=None, body=None):
    headers = {"Accept": "application/json", "Content-Type": "application/json", "User-Agent": "linkup-migration-check/1.0"}
    if key is not None:
        headers["Authorization"] = f"Bearer {key}"
    data = json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=60) as reply:
            return reply.status, json.load(reply)
    except urllib.error.HTTPError as error:
        with error:
            return error.code, json.load(error)


status, about = call(BASE)
assert status == 200 and about["replaces"] == "https://api.linkup.so/v1", (status, about)
print(f"{about['base_address']} replaces {about['replaces']}, key in the {about['key']}")
body = {"q": "which EU startups raised a Series B in November 2026", "depth": "standard", "outputType": "searchResults"}
for label, key in (("no key", None), ("made up key", "made-up-key")):
    status, reply = call(BASE + "/v1/search", key, body)
    error = reply.get("error") or {}
    assert status == 401 and reply.get("statusCode") == 401 and "message" in error, (status, reply)
    print(f"{label:12} 401 {error.get('code')}: {error['message'][:90]}")
print("The route answers in Linkup's own error shape. Set SPECSTREAM_API_KEY to search.")

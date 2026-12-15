"""One-shot client: call the server once, print JSON, then exit."""

from __future__ import annotations

import json
import os
import sys

import httpx

SERVER_URL = os.environ.get("SERVER_URL", "http://localhost:8000").rstrip("/")
TIMEOUT = float(os.environ.get("HTTP_TIMEOUT", "30"))


def main() -> None:
    url = f"{SERVER_URL}/api/run"
    try:
        response = httpx.post(url, timeout=TIMEOUT)
    except httpx.HTTPError as exc:
        print(json.dumps({"error": f"request failed: {exc}"}, ensure_ascii=False))
        sys.exit(1)

    print(json.dumps(response.json(), ensure_ascii=False, indent=2))
    if response.status_code >= 400:
        sys.exit(1)


if __name__ == "__main__":
    main()

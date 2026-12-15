"""FastAPI server — 按 redis-py 的正常用法访问 Redis，重启后由客户端自动重连。"""

from __future__ import annotations

import os
from datetime import datetime

import redis
from fastapi import FastAPI

REDIS_HOST = os.environ.get("REDIS_HOST", "redis")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

app = FastAPI(title="relink-demo-server")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/run")
def run_once():
    value = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    r.set("data", value)
    stored = r.get("data")
    return {"written": value, "data": {"data": stored}}


def main() -> None:
    import uvicorn

    uvicorn.run("server:app", host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()

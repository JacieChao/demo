"""FastAPI server — 演示 Redis 重启后连接失效、必须重启应用才能恢复。"""

from __future__ import annotations

import logging
import os
from datetime import datetime

import redis
from fastapi import FastAPI
from fastapi.responses import JSONResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("server")

REDIS_HOST = os.environ.get("REDIS_HOST", "redis")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

# 启动时 ping 一下 Redis（很常见），但借出的连接没有还回连接池，进程内一直复用这条 socket
_conn = r.connection_pool.get_connection("PING", ())
_conn.send_command("PING")
_conn.read_response()

# Redis 一旦出过问题，在进程重启前不再尝试连接（否则 redis-py 会在下次请求时悄悄重连）
_broken = False

app = FastAPI(title="relink-demo-server")


@app.post("/api/run")
def run_once():
    global _broken

    if _broken:
        logger.error("连不上redis，请尝试重启应用恢复连接")
        return JSONResponse(
            status_code=503,
            content={"error": "连不上redis，请尝试重启应用恢复连接"},
        )

    try:
        value = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        _conn.send_command("SET", "data", value)
        _conn.read_response()
        _conn.send_command("GET", "data")
        stored = _conn.read_response()
        return {"written": value, "data": {"data": stored}}
    except redis.RedisError:
        _broken = True
        logger.error("连不上redis，请尝试重启应用恢复连接")
        return JSONResponse(
            status_code=503,
            content={"error": "连不上redis，请尝试重启应用恢复连接"},
        )


def main() -> None:
    import uvicorn

    uvicorn.run("server:app", host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()

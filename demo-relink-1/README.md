# relink-demo

演示 **Redis 重启后 Python 应用无法自动恢复连接** 的问题：server 在启动时创建一次 Redis 连接，Redis 重启后连接失效，必须重启 server 才能恢复。

## 架构

- **redis**：Redis 7
- **server**：FastAPI，启动时建立长连接，不自动重建
- **client**：一次性脚本，调用 server REST API 写入并查询数据

## 本地运行（uv）

```bash
# 启动 Redis（需本机已安装 docker）
docker run --rm -d --name relink-redis -p 6379:6379 redis:7-alpine

# 安装依赖
uv sync

# 启动 server
REDIS_HOST=127.0.0.1 uv run server

# 另开终端运行 client（执行一次后退出）
SERVER_URL=http://127.0.0.1:8000 uv run client
```

## 复现「Redis 重启后连不上」

```bash
# 1. 确认 client 正常
SERVER_URL=http://127.0.0.1:8000 uv run client

# 2. 重启 Redis
docker restart relink-redis

# 3. 再次运行 client — server 日志会出现：
#    连不上redis，请尝试重启应用恢复连接

# 4. 重启 server 后 client 恢复正常
```

## 目录结构

```
src/     # Python 源码（server.py、client.py）
docker/  # Dockerfile
k8s/     # Kubernetes 部署清单
```

## 容器构建

```bash
# 单架构本地构建（默认当前平台）
uv sync
docker buildx build -f docker/Dockerfile.server -t relink-demo-server:v0.1.0 --load .
docker buildx build -f docker/Dockerfile.client -t relink-demo-client:v0.1.0 --load .

# 多架构构建并推送（linux/amd64 + linux/arm64）
./scripts/build-images.sh
```

## 部署到 Kubernetes

```bash
# 构建多架构镜像并推送
./scripts/build-images.sh

kubectl apply -f k8s/deploy.yaml

# 若之前部署过 client Job，先删除旧资源
kubectl -n relink-demo delete job client --ignore-not-found

# 进入 client 容器，手动执行 client
kubectl -n relink-demo exec -it deployment/client -- bash
# 在容器内：
uv run client

# 重启 Redis 后再次进入 client 容器执行 uv run client，观察 server 日志
kubectl -n relink-demo rollout restart deployment/redis
kubectl -n relink-demo logs deployment/server -f

kubectl -n relink-demo exec -it deployment/client -- uv run client

# 重启 server 恢复
kubectl -n relink-demo rollout restart deployment/server
```

K8s 内 DNS：

- client → `http://server:8000`
- server → `redis:6379`

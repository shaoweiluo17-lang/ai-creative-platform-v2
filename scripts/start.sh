#!/bin/bash
# ============================================
# AI 创作运营管理平台 — NAS 一键启动脚本
# 用法: chmod +x start.sh && ./start.sh
# ============================================
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"
VENV_DIR="$BACKEND_DIR/.venv"

echo "=== AI 创作运营管理平台 — NAS 启动 ==="

# 1. MySQL
echo "[1/5] 检查 MySQL..."
if mysqladmin ping -h 127.0.0.1 --silent 2>/dev/null; then echo "  OK"
else echo "  FAIL: MySQL 未连接"; exit 1; fi

# 2. Redis
echo "[2/5] 检查 Redis..."
redis-cli ping 2>/dev/null | grep -q PONG && echo "  OK" || echo "  WARN: Redis 未连接"

# 3. Python venv
echo "[3/5] Python 环境..."
[ -d "$VENV_DIR" ] || python3 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"
pip install -q -r "$BACKEND_DIR/requirements.txt"
echo "  OK"

# 4. 建库
echo "[4/5] 初始化数据库..."
[ -f "$BACKEND_DIR/.env" ] || { cp "$BACKEND_DIR/.env.example" "$BACKEND_DIR/.env"; echo "  已创建 .env，请编辑后重跑"; exit 1; }
source "$BACKEND_DIR/.env" 2>/dev/null || true
mysql -h "${MYSQL_HOST:-127.0.0.1}" -P "${MYSQL_PORT:-3306}" \
  -u "${MYSQL_USER:-root}" -p"${MYSQL_PASSWORD:-root}" \
  < "$PROJECT_DIR/sql/001_init.sql" 2>/dev/null || true
echo "  OK"

# 5. 构建前端
echo "[5/5] 构建前端 + 启动..."
if [ ! -d "$FRONTEND_DIR/dist" ]; then
  cd "$FRONTEND_DIR"
  [ -d node_modules ] || npm install --silent
  npm run build --silent
  cd "$PROJECT_DIR"
fi

# 停旧进程
kill $(lsof -ti:18081 2>/dev/null) 2>/dev/null; sleep 1

# 启动
cd "$BACKEND_DIR"
nohup "$VENV_DIR/bin/uvicorn" app.main:app --host 0.0.0.0 --port 18081 \
  > /tmp/ai-platform.log 2>&1 &
PID=$!
sleep 2
kill -0 $PID 2>/dev/null || { echo "FAIL: 启动失败"; tail -20 /tmp/ai-platform.log; exit 1; }

IP=$(hostname -I 2>/dev/null | awk '{print $1}' || echo 'NAS_IP')
echo ""
echo "========================================"
echo "  🚀 平台已启动"
echo "  地址: http://$IP:18081"
echo "  文档: http://$IP:18081/docs"
echo "  账号: admin / admin123"
echo "  日志: tail -f /tmp/ai-platform.log"
echo "  停止: kill $PID"
echo "========================================"

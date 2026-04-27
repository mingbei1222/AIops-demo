#!/usr/bin/env bash
# 用法：在 backend 目录外或内均可；默认用下面账号，可覆盖环境变量
#   export PG_USER=admin1 PG_PASS='你的密码'
#   bash backend/scripts/sse_connect.sh

set -euo pipefail
BASE="${API_BASE:-http://localhost:8000}"
USER="${PG_USER:-admin1}"
PASS="${PG_PASS:-Abc123!@#}"

echo "→ 登录 $BASE/api/auth/login (用户: $USER) ..."
JSON=$(curl -s -S -X POST "$BASE/api/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"$USER\",\"password\":\"$PASS\"}")

CODE=$(echo "$JSON" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('code',0))" 2>/dev/null || echo 0)
if [ "$CODE" != "200" ]; then
  echo "登录失败，响应:"
  echo "$JSON"
  exit 1
fi

TOKEN=$(echo "$JSON" | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['access_token'])")
echo "→ Token 已获取（长度 ${#TOKEN}），连接 SSE（Ctrl+C 结束）..."
echo ""

curl -N -s "$BASE/api/sse/connect" -H "Authorization: Bearer $TOKEN"

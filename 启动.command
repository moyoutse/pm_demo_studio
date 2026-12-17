#!/bin/bash
# 双击启动 PM Demo Studio
cd "$(dirname "$0")"
if ! lsof -i :8765 -sTCP:LISTEN >/dev/null 2>&1; then
  nohup python3 app.py >> data/server.log 2>&1 &
  sleep 1
fi
open "http://localhost:8765"
echo "PM Demo Studio 运行中：http://localhost:8765（关闭服务：kill \$(lsof -ti :8765)）"
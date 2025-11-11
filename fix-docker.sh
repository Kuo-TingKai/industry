#!/bin/bash

echo "=========================================="
echo "Docker Desktop 故障排除腳本"
echo "=========================================="

# 1. 強制終止所有 Docker 進程
echo "1. 終止 Docker 進程..."
pkill -9 -f "Docker" 2>/dev/null
pkill -9 -f "com.docker" 2>/dev/null
killall Docker 2>/dev/null
killall "Docker Desktop" 2>/dev/null
sleep 2

# 2. 清理 Docker socket（如果存在）
echo "2. 清理 Docker socket..."
rm -f ~/.docker/run/docker.sock 2>/dev/null
rm -f /var/run/docker.sock 2>/dev/null

# 3. 重新啟動 Docker Desktop
echo "3. 重新啟動 Docker Desktop..."
open -a Docker 2>/dev/null

echo ""
echo "請等待 30-60 秒讓 Docker Desktop 完全啟動..."
echo "您可以在狀態列看到 Docker 圖示，等待它不再轉動"
echo ""
echo "啟動完成後，執行以下命令檢查："
echo "  docker info"
echo ""
echo "如果 Docker 正常運行，然後執行："
echo "  docker-compose up -d"


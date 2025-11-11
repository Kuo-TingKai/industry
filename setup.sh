#!/bin/bash

# 台股 AI 供應鏈監控儀表板設定腳本

echo "=========================================="
echo "台股 AI 供應鏈監控儀表板 - 設定腳本"
echo "=========================================="

# 檢查 Docker 是否安裝
if ! command -v docker &> /dev/null; then
    echo "錯誤: 未找到 Docker，請先安裝 Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "錯誤: 未找到 Docker Compose，請先安裝 Docker Compose"
    exit 1
fi

echo "✓ Docker 和 Docker Compose 已安裝"

# 建立必要的目錄
echo "建立必要的目錄..."
mkdir -p grafana/provisioning/dashboards
mkdir -p grafana/provisioning/datasources

# 啟動服務
echo "啟動 Docker 服務..."
docker-compose up -d

echo ""
echo "=========================================="
echo "設定完成！"
echo "=========================================="
echo ""
echo "服務資訊："
echo "  - Grafana: http://localhost:3000"
echo "    帳號: admin"
echo "    密碼: admin"
echo ""
echo "  - Prometheus: http://localhost:9090"
echo ""
echo "  - Pushgateway: http://localhost:9091"
echo ""
echo "等待服務啟動中..."
sleep 10

echo ""
echo "檢查服務狀態..."
docker-compose ps

echo ""
echo "查看日誌："
echo "  docker-compose logs -f grafana"
echo "  docker-compose logs -f data-collector"
echo ""
echo "停止服務："
echo "  docker-compose down"
echo ""


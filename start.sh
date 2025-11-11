#!/bin/bash

echo "=========================================="
echo "啟動台股 AI 供應鏈監控儀表板"
echo "=========================================="

# 檢查 Docker 是否運行
check_docker() {
    if docker info > /dev/null 2>&1; then
        return 0
    else
        return 1
    fi
}

# 等待 Docker 啟動
echo "檢查 Docker 狀態..."
if ! check_docker; then
    echo "Docker 未運行，嘗試啟動 Docker Desktop..."
    open -a Docker 2>/dev/null
    
    echo "等待 Docker 啟動（最多等待 60 秒）..."
    for i in {1..12}; do
        sleep 5
        if check_docker; then
            echo "✓ Docker 已啟動"
            break
        fi
        echo "  等待中... ($i/12)"
    done
    
    if ! check_docker; then
        echo "❌ 錯誤: Docker 無法啟動"
        echo "請手動啟動 Docker Desktop，然後再次執行此腳本"
        exit 1
    fi
else
    echo "✓ Docker 已運行"
fi

# 啟動服務
echo ""
echo "啟動 Docker Compose 服務..."
docker-compose up -d

# 等待服務啟動
echo ""
echo "等待服務啟動（10 秒）..."
sleep 10

# 檢查服務狀態
echo ""
echo "=========================================="
echo "服務狀態"
echo "=========================================="
docker-compose ps

echo ""
echo "=========================================="
echo "啟動完成！"
echo "=========================================="
echo ""
echo "服務資訊："
echo "  🌐 Grafana 儀表板: http://localhost:3000"
echo "     帳號: admin"
echo "     密碼: admin"
echo ""
echo "  📊 Prometheus: http://localhost:9090"
echo ""
echo "  📤 Pushgateway: http://localhost:9091"
echo ""
echo "查看日誌："
echo "  docker-compose logs -f"
echo ""
echo "停止服務："
echo "  docker-compose down"
echo ""


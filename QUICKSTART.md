# 快速開始指南

## 一鍵啟動

執行以下命令即可啟動所有服務：

```bash
./setup.sh
```

或手動啟動：

```bash
docker-compose up -d
```

## 訪問服務

啟動後，等待約 30 秒讓服務完全啟動，然後訪問：

- **Grafana 儀表板**: http://localhost:3001
  - 帳號: `admin`
  - 密碼: `admin`
  - 首次登入後會要求修改密碼

- **Prometheus**: http://localhost:9090
  - 可以在這裡查詢指標，例如：`stock_price`

- **Pushgateway**: http://localhost:9091
  - 查看推送的指標狀態

## 查看儀表板

1. 登入 Grafana 後，儀表板會自動載入
2. 如果沒有自動載入，請前往：
   - 左側選單 → Dashboards → Browse
   - 找到「台股 AI 供應鏈監控儀表板」

## 儀表板功能

### 1. 股票價格圖表
- 顯示所有 AI 供應鏈公司的收盤價趨勢
- 自動更新，每 30 秒刷新一次

### 2. 交易量圖表
- 顯示所有公司的交易量
- 以柱狀圖呈現

### 3. 供應鏈關係網路
- Node Graph 視覺化
- 顯示公司間的供應關係
- 節點大小和顏色反映價格和交易量

### 4. 資料總覽表
- 表格形式顯示所有公司的關鍵指標
- 方便快速比較

## 資料收集

資料收集器會每 5 分鐘自動收集一次資料。如果需要手動觸發：

```bash
# 進入容器
docker exec -it data-collector bash

# 執行收集腳本
python data_collector.py
```

## 停止服務

```bash
docker-compose down
```

## 查看日誌

```bash
# 查看所有服務日誌
docker-compose logs -f

# 查看特定服務日誌
docker-compose logs -f grafana
docker-compose logs -f data-collector
docker-compose logs -f prometheus
```

## 常見問題

### Q: 儀表板沒有資料？
A: 
1. 確認資料收集器正在運行：`docker ps`
2. 檢查資料收集器日誌：`docker-compose logs data-collector`
3. 在 Prometheus 中查詢指標：訪問 http://localhost:9090，查詢 `stock_price`

### Q: 端口 3000 被佔用？
A: 系統已自動使用端口 3001。如果 3001 也被佔用，可以編輯 `docker-compose.yml` 修改 Grafana 的端口映射。

### Q: 如何修改資料收集間隔？
A: 編輯 `Dockerfile.collector` 中的 cron 設定，然後重新建置：
```bash
docker-compose build data-collector
docker-compose up -d
```

### Q: 如何新增監控的公司？
A: 編輯 `data_collector.py` 中的 `AI_SUPPLY_CHAIN_STOCKS` 字典，然後重新啟動資料收集器。

### Q: Node Graph 沒有顯示？
A: Node Graph 需要特定的資料格式。確認資料收集器正在生成 `ai_supply_chain_node` 和 `ai_supply_chain_edge` 指標。

## 下一步

- 設定告警規則（當股價異常波動時通知）
- 新增更多視覺化面板
- 整合其他資料來源
- 設定自動備份


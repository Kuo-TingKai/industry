# 專案結構說明

## 檔案清單

### 核心配置檔案

- **`docker-compose.yml`** - Docker Compose 配置，定義所有服務（Grafana、Prometheus、Pushgateway、資料收集器）
- **`prometheus.yml`** - Prometheus 監控配置，定義資料抓取規則
- **`grafana-dashboard.json`** - Grafana 儀表板配置，包含所有視覺化面板
- **`grafana-datasources.yml`** - Grafana 資料來源配置（Prometheus）
- **`grafana-dashboard-provisioning.yml`** - Grafana 儀表板自動載入配置

### 資料收集

- **`data_collector.py`** - 主要資料收集腳本，從台股 API 獲取股票資料並推送到 Prometheus
- **`network_visualization.py`** - 輔助腳本，生成供應鏈關係網路資料
- **`Dockerfile.collector`** - 資料收集器的 Docker 映像檔配置
- **`requirements.txt`** - Python 依賴套件清單

### 文件

- **`README.md`** - 完整的專案說明文件
- **`QUICKSTART.md`** - 快速開始指南
- **`PROJECT_STRUCTURE.md`** - 本檔案，專案結構說明

### 工具腳本

- **`setup.sh`** - 一鍵設定和啟動腳本
- **`.gitignore`** - Git 忽略檔案配置

## 服務架構

```
┌─────────────────┐
│  Data Collector │ 每 5 分鐘收集股票資料
│  (Python)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Pushgateway    │ 接收推送的指標
│  :9091          │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Prometheus     │ 抓取並儲存指標
│  :9090          │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Grafana        │ 視覺化儀表板
│  :3000          │
└─────────────────┘
```

## 資料流程

1. **資料收集** (`data_collector.py`)
   - 從台股 API 獲取股票價格和交易量
   - 生成供應鏈關係指標
   - 推送到 Prometheus Pushgateway

2. **資料儲存** (Prometheus)
   - 從 Pushgateway 抓取指標
   - 儲存時間序列資料
   - 提供查詢 API

3. **資料視覺化** (Grafana)
   - 從 Prometheus 查詢資料
   - 顯示在儀表板面板中
   - 支援多種視覺化類型

## 監控的公司

### 核心 AI 供應鏈公司
- 台積電 (2330) - 晶圓代工
- 聯發科 (2454) - IC 設計
- 台達電 (2308) - 電源供應
- 廣達 (2382) - 伺服器/筆電
- 緯創 (3231) - 伺服器/筆電
- 華碩 (2357) - 筆電/主機板
- 鴻海 (2317) - 組裝代工
- 大立光 (3008) - 光學鏡頭

### 其他重要公司
- 瑞昱 (2379) - IC 設計
- 義隆 (2458) - IC 設計
- 台光電 (2383) - PCB 材料
- 欣興 (3037) - PCB
- 金像電 (2368) - PCB
- 南電 (8046) - PCB
- 世界先進 (5347) - 晶圓代工

## 儀表板面板

1. **AI 供應鏈公司當日收盤價** - 時間序列圖表
2. **AI 供應鏈公司當日交易量** - 柱狀圖
3. **AI 供應鏈關係網路** - Node Graph 視覺化
4. **供應鏈關係表** - 表格顯示關係
5. **當日收盤價總覽表** - 所有公司價格表格
6. **當日交易量總覽表** - 所有公司交易量表格

## 自訂配置

### 修改監控公司
編輯 `data_collector.py` 中的 `AI_SUPPLY_CHAIN_STOCKS` 字典

### 修改供應鏈關係
編輯 `data_collector.py` 中的 `SUPPLY_CHAIN_RELATIONS` 字典

### 修改資料收集間隔
編輯 `Dockerfile.collector` 中的 cron 設定

### 自訂儀表板
在 Grafana 中編輯儀表板，然後匯出 JSON 替換 `grafana-dashboard.json`


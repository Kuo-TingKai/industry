#!/usr/bin/env python3
"""
台股 AI 供應鏈股票資料收集器
用於收集股票價格和交易量資料，並推送到 Prometheus
"""

import time
import requests
import json
import os
from datetime import datetime
from typing import Dict, List
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# AI 供應鏈公司清單（台股代碼）
AI_SUPPLY_CHAIN_STOCKS = {
    "2330": {"name": "台積電", "category": "晶圓代工"},
    "2454": {"name": "聯發科", "category": "IC設計"},
    "2308": {"name": "台達電", "category": "電源供應"},
    "2382": {"name": "廣達", "category": "伺服器/筆電"},
    "3231": {"name": "緯創", "category": "伺服器/筆電"},
    "2357": {"name": "華碩", "category": "筆電/主機板"},
    "2317": {"name": "鴻海", "category": "組裝代工"},
    "3008": {"name": "大立光", "category": "光學鏡頭"},
    "2379": {"name": "瑞昱", "category": "IC設計"},
    "2458": {"name": "義隆", "category": "IC設計"},
    "2383": {"name": "台光電", "category": "PCB材料"},
    "3037": {"name": "欣興", "category": "PCB"},
    "2368": {"name": "金像電", "category": "PCB"},
    "8046": {"name": "南電", "category": "PCB"},
    "5347": {"name": "世界先進", "category": "晶圓代工"}
}

# 供應鏈關係定義
SUPPLY_CHAIN_RELATIONS = {
    "2330": ["2454", "2379", "2458"],  # 台積電供應給 IC 設計公司
    "2454": ["2382", "3231", "2357"],  # 聯發科供應給系統廠
    "2308": ["2382", "3231", "2357"],  # 台達電供應電源給系統廠
    "2317": ["2382", "3231"],  # 鴻海供應組裝服務
    "3008": ["2357", "2382"],  # 大立光供應鏡頭
    "2383": ["3037", "2368", "8046"],  # 台光電供應材料給 PCB 廠
    "3037": ["2317", "2382"],  # PCB 供應給組裝廠
    "2368": ["2317", "2382"],
    "8046": ["2317", "2382"]
}


class StockDataCollector:
    """股票資料收集器"""
    
    def __init__(self, prometheus_url: str = None):
        """
        Initialize the collector
        
        Args:
            prometheus_url: Prometheus Pushgateway URL (defaults to env var or pushgateway:9091)
        """
        self.prometheus_url = prometheus_url or os.getenv("PROMETHEUS_URL", "http://pushgateway:9091")
        self.stocks = AI_SUPPLY_CHAIN_STOCKS
        self.relations = SUPPLY_CHAIN_RELATIONS
        
    def fetch_twse_stock_data(self, stock_code: str) -> Dict:
        """
        從台灣證券交易所 API 獲取股票資料
        
        Args:
            stock_code: 股票代碼
            
        Returns:
            包含價格和交易量的字典
        """
        try:
            # 使用公開的台股 API（範例，實際需要根據可用的 API 調整）
            # 這裡使用 yfinance 或 twstock 庫的替代方案
            url = f"https://mis.twse.com.tw/stock/api/getStockInfo.jsp"
            params = {
                "ex_ch": f"tse_{stock_code}.tw",
                "json": "1",
                "delay": "0"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("msgArray"):
                stock_info = data["msgArray"][0]
                return {
                    "code": stock_code,
                    "name": stock_info.get("n", ""),
                    "price": float(stock_info.get("z", 0)) if stock_info.get("z") else 0,
                    "volume": int(stock_info.get("v", 0)) if stock_info.get("v") else 0,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            logger.error(f"Error fetching data for {stock_code}: {e}")
            
        # Fallback: 返回模擬資料（實際部署時應使用真實 API）
        return {
            "code": stock_code,
            "name": self.stocks[stock_code]["name"],
            "price": 0.0,
            "volume": 0,
            "timestamp": datetime.now().isoformat()
        }
    
    def push_to_prometheus(self, metrics: List[Dict]):
        """
        將指標推送到 Prometheus Pushgateway
        
        Args:
            metrics: 指標列表，每個指標包含 name, labels, value
        """
        if not metrics:
            return
            
        try:
            # 按 job 分組指標
            jobs = {}
            for metric in metrics:
                job_name = metric.get("job", "stock_collector")
                if job_name not in jobs:
                    jobs[job_name] = []
                jobs[job_name].append(metric)
            
            # 為每個 job 推送指標
            for job_name, job_metrics in jobs.items():
                # 構建 Prometheus 指標格式
                metric_lines = []
                for metric in job_metrics:
                    metric_name = metric["name"]
                    labels = metric.get("labels", {})
                    value = metric["value"]
                    
                    # 構建標籤字串
                    label_str = ",".join([f'{k}="{v}"' for k, v in labels.items()])
                    metric_line = f"{metric_name}{{{label_str}}} {value}\n"
                    metric_lines.append(metric_line)
                
                # 批量推送到 Pushgateway
                push_url = f"{self.prometheus_url}/metrics/job/{job_name}"
                metric_data = "".join(metric_lines)
                
                response = requests.post(
                    push_url,
                    data=metric_data,
                    headers={"Content-Type": "text/plain"},
                    timeout=10
                )
                response.raise_for_status()
                logger.debug(f"Pushed {len(job_metrics)} metrics for job {job_name}")
                
        except Exception as e:
            logger.error(f"Error pushing to Prometheus: {e}")
    
    def collect_all_stocks(self):
        """收集所有 AI 供應鏈股票的資料"""
        metrics = []
        current_time = int(time.time())
        
        for stock_code, stock_info in self.stocks.items():
            logger.info(f"Collecting data for {stock_code} - {stock_info['name']}")
            
            # 獲取股票資料
            stock_data = self.fetch_twse_stock_data(stock_code)
            
            # 準備價格指標
            metrics.append({
                "name": "stock_price",
                "labels": {
                    "stock_code": stock_code,
                    "stock_name": stock_info["name"],
                    "category": stock_info["category"]
                },
                "value": stock_data["price"],
                "timestamp": current_time,
                "job": "stock_collector"
            })
            
            # 準備交易量指標
            metrics.append({
                "name": "stock_volume",
                "labels": {
                    "stock_code": stock_code,
                    "stock_name": stock_info["name"],
                    "category": stock_info["category"]
                },
                "value": stock_data["volume"],
                "timestamp": current_time,
                "job": "stock_collector"
            })
        
        # 推送到 Prometheus
        self.push_to_prometheus(metrics)
        logger.info(f"Pushed {len(metrics)} metrics to Prometheus")
        
        return metrics
    
    def generate_network_metrics(self):
        """生成供應鏈網路關係指標（用於 Node Graph 視覺化）"""
        metrics = []
        current_time = int(time.time())
        
        # 為每個公司生成節點指標
        for stock_code, stock_info in self.stocks.items():
            # 獲取當前價格作為節點的主要統計值
            stock_data = self.fetch_twse_stock_data(stock_code)
            
            # 節點指標（Node）
            metrics.append({
                "name": "ai_supply_chain_node",
                "labels": {
                    "id": stock_code,
                    "title": f"{stock_info['name']} ({stock_code})",
                    "subtitle": stock_info["category"],
                    "mainstat": str(stock_data["price"]),
                    "secondarystat": str(stock_data["volume"])
                },
                "value": 1,
                "timestamp": current_time,
                "job": "stock_collector"
            })
        
        # 為每個關係生成邊指標
        for supplier, customers in self.relations.items():
            supplier_name = self.stocks.get(supplier, {}).get("name", supplier)
            
            for customer in customers:
                customer_name = self.stocks.get(customer, {}).get("name", customer)
                
                # 邊指標（Edge）
                metrics.append({
                    "name": "ai_supply_chain_edge",
                    "labels": {
                        "id": f"{supplier}_{customer}",
                        "source": supplier,
                        "target": customer,
                        "source_name": supplier_name,
                        "target_name": customer_name,
                        "mainstat": "供應關係"
                    },
                    "value": 1,
                    "timestamp": current_time,
                    "job": "stock_collector"
                })
        
        self.push_to_prometheus(metrics)
        logger.info(f"Pushed {len(metrics)} network relation metrics")
        
        return metrics


def main():
    """主函數"""
    # 從環境變數讀取 URL，預設為 pushgateway:9091
    prometheus_url = os.getenv("PROMETHEUS_URL", "http://pushgateway:9091")
    collector = StockDataCollector(prometheus_url=prometheus_url)
    
    # 收集股票資料
    collector.collect_all_stocks()
    
    # 生成網路關係指標
    collector.generate_network_metrics()
    
    logger.info("Data collection completed")


if __name__ == "__main__":
    main()


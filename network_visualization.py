#!/usr/bin/env python3
"""
生成 AI 供應鏈關係網路的視覺化資料
用於 Grafana Node Graph 面板
"""

import json
from data_collector import AI_SUPPLY_CHAIN_STOCKS, SUPPLY_CHAIN_RELATIONS


def generate_node_graph_data():
    """
    生成適合 Grafana Node Graph 的資料格式
    
    Returns:
        dict: 包含 nodes 和 edges 的字典
    """
    nodes = []
    edges = []
    
    # 生成節點
    for stock_code, stock_info in AI_SUPPLY_CHAIN_STOCKS.items():
        nodes.append({
            "id": stock_code,
            "title": f"{stock_info['name']} ({stock_code})",
            "subtitle": stock_info["category"],
            "mainStat": "價格",
            "secondaryStat": "交易量",
            "arc__success": 1  # 用於顏色編碼
        })
    
    # 生成邊
    edge_id = 0
    for supplier, customers in SUPPLY_CHAIN_RELATIONS.items():
        for customer in customers:
            edges.append({
                "id": f"edge_{edge_id}",
                "source": supplier,
                "target": customer,
                "mainStat": "供應",
                "secondaryStat": ""
            })
            edge_id += 1
    
    return {
        "nodes": nodes,
        "edges": edges
    }


def export_to_json(filename="network_data.json"):
    """匯出網路資料為 JSON 檔案"""
    data = generate_node_graph_data()
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"網路資料已匯出至 {filename}")
    return data


if __name__ == "__main__":
    export_to_json()


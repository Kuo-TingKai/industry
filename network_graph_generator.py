#!/usr/bin/env python3
"""
使用 networkx 生成供應鏈關係網路圖
並提供 HTTP API 供 Grafana 使用
"""

import json
import networkx as nx
from flask import Flask, jsonify, send_file
import matplotlib
matplotlib.use('Agg')  # 使用非互動式後端
import matplotlib.pyplot as plt
import io
from data_collector import AI_SUPPLY_CHAIN_STOCKS, SUPPLY_CHAIN_RELATIONS

app = Flask(__name__)

def create_network_graph():
    """建立供應鏈網路圖"""
    G = nx.DiGraph()
    
    # 添加節點
    for stock_code, stock_info in AI_SUPPLY_CHAIN_STOCKS.items():
        G.add_node(
            stock_code,
            name=stock_info["name"],
            category=stock_info["category"]
        )
    
    # 添加邊（供應關係）
    for supplier, customers in SUPPLY_CHAIN_RELATIONS.items():
        for customer in customers:
            if supplier in G.nodes and customer in G.nodes:
                G.add_edge(supplier, customer, relation="supplies")
    
    return G

def generate_graph_image():
    """生成網路圖圖片"""
    G = create_network_graph()
    
    # 設定圖形大小
    plt.figure(figsize=(16, 12))
    
    # 使用 spring layout
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    
    # 根據類別設定節點顏色
    category_colors = {
        "晶圓代工": "#FF6B6B",
        "IC設計": "#4ECDC4",
        "電源供應": "#45B7D1",
        "伺服器/筆電": "#96CEB4",
        "筆電/主機板": "#FFEAA7",
        "組裝代工": "#DDA15E",
        "光學鏡頭": "#BC6C25",
        "PCB材料": "#6C5CE7",
        "PCB": "#A29BFE"
    }
    
    # 繪製節點
    node_colors = []
    for node in G.nodes():
        category = G.nodes[node].get("category", "其他")
        color = category_colors.get(category, "#95A5A6")
        node_colors.append(color)
    
    # 繪製網路
    nx.draw_networkx_nodes(
        G, pos,
        node_color=node_colors,
        node_size=3000,
        alpha=0.9
    )
    
    nx.draw_networkx_edges(
        G, pos,
        edge_color="#34495E",
        arrows=True,
        arrowsize=20,
        arrowstyle='->',
        width=2,
        alpha=0.6
    )
    
    # 添加標籤
    labels = {}
    for node in G.nodes():
        stock_info = AI_SUPPLY_CHAIN_STOCKS.get(node, {})
        labels[node] = f"{stock_info.get('name', node)}\n({node})"
    
    # 設定中文字體
    try:
        # 嘗試使用中文字體
        plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei', 'WenQuanYi Micro Hei', 'SimHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
    except:
        pass
    
    nx.draw_networkx_labels(
        G, pos,
        labels,
        font_size=9,
        font_weight='bold'
    )
    
    plt.title("台股 AI 供應鏈關係網路", fontsize=16, fontweight='bold', pad=20)
    plt.axis('off')
    plt.tight_layout()
    
    # 將圖片轉換為 bytes
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
    img_buffer.seek(0)
    plt.close()
    
    return img_buffer

@app.route('/api/network/graph.png', methods=['GET'])
def get_graph_image():
    """返回網路圖圖片"""
    img_buffer = generate_graph_image()
    response = send_file(img_buffer, mimetype='image/png')
    # 添加 CORS 標頭，允許從任何來源訪問
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return response

@app.route('/api/network/data', methods=['GET'])
def get_network_data():
    """返回網路圖 JSON 資料（用於其他視覺化工具）"""
    G = create_network_graph()
    
    nodes = []
    for node in G.nodes():
        stock_info = AI_SUPPLY_CHAIN_STOCKS.get(node, {})
        nodes.append({
            "id": node,
            "name": stock_info.get("name", node),
            "category": stock_info.get("category", "其他")
        })
    
    edges = []
    for edge in G.edges():
        edges.append({
            "source": edge[0],
            "target": edge[1],
            "source_name": AI_SUPPLY_CHAIN_STOCKS.get(edge[0], {}).get("name", edge[0]),
            "target_name": AI_SUPPLY_CHAIN_STOCKS.get(edge[1], {}).get("name", edge[1])
        })
    
    return jsonify({
        "nodes": nodes,
        "edges": edges
    })

@app.route('/health', methods=['GET'])
def health():
    """健康檢查"""
    return jsonify({"status": "ok"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)


#!/usr/bin/env python3
"""檢查數據收集進度"""
import os
import sys
from dotenv import load_dotenv
import mysql.connector

# 加載環境變量
load_dotenv()
load_dotenv("../.env")
load_dotenv("../../.env")

# 從環境變量或 MANUS 配置獲取數據庫連接
try:
    from manus_db_config import create_db_config_for_scripts
    db_config = create_db_config_for_scripts()
except:
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("錯誤: 無法獲取數據庫配置")
        sys.exit(1)
    
    # 解析 DATABASE_URL
    url = database_url[8:]  # 移除 'mysql://'
    auth, rest = url.split('@', 1)
    user, password = auth.split(':', 1)
    host_port, database_part = rest.split('/', 1)
    database = database_part.split('?')[0]
    
    if ':' in host_port:
        host, port = host_port.split(':')
        port = int(port)
    else:
        host = host_port
        port = 3306
    
    db_config = {
        'host': host,
        'port': port,
        'user': user,
        'password': password,
        'database': database
    }

try:
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    # 檢查同步狀態
    cursor.execute("SELECT * FROM sync_state WHERE serviceName = 'orderbook_collector'")
    sync_state = cursor.fetchone()
    
    if sync_state:
        print("同步狀態:")
        print(f"  狀態: {sync_state['status']}")
        print(f"  最後時間戳: {sync_state['lastTimestamp']}")
        print(f"  已處理: {sync_state['totalProcessed']}")
        print(f"  最後同步時間: {sync_state['lastSyncAt']}")
    else:
        print("同步狀態: 未找到（可能尚未開始）")
    
    # 檢查有效交易數
    cursor.execute("SELECT COUNT(*) as count FROM trades WHERE makerAddress IS NOT NULL AND makerAddress != ''")
    valid_trades = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM trades")
    total_trades = cursor.fetchone()['count']
    
    print(f"\n交易數據:")
    print(f"  總交易數: {total_trades:,}")
    print(f"  有效交易數: {valid_trades:,}")
    
    if total_trades > 0:
        print(f"  有效率: {valid_trades/total_trades*100:.1f}%")
    
    conn.close()
    
except Exception as e:
    print(f"錯誤: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)


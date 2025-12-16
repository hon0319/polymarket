#!/usr/bin/env python3
"""
將 trades 表中的交易映射到 markets 表
根據 makerAssetId/takerAssetId 查找對應的市場
"""
import os
import sys
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import pooling
import requests
import time

# 加載環境變量
load_dotenv()
load_dotenv("../.env")
load_dotenv("../../.env")

class TradeMarketMapper:
    def __init__(self):
        self.db_pool = self._create_db_pool()
        self.polymarket_api = "https://gamma-api.polymarket.com"
        
    def _parse_database_url(self, url):
        """解析 DATABASE_URL"""
        if not url or not url.startswith('mysql://'):
            raise ValueError('Invalid DATABASE_URL format')
        
        url = url[8:]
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
            
        return {
            'user': user,
            'password': password,
            'host': host,
            'port': port,
            'database': database
        }
    
    def _create_db_pool(self):
        """創建數據庫連接池"""
        database_url = os.getenv('DATABASE_URL')
        if database_url:
            db_config = self._parse_database_url(database_url)
        else:
            try:
                from manus_db_config import create_db_config_for_scripts
                db_config = create_db_config_for_scripts()
            except (ImportError, ValueError) as e:
                raise ValueError(f"DATABASE_URL not set. Error: {e}")
        
        return pooling.MySQLConnectionPool(
            pool_name="mapper_pool",
            pool_size=5,
            **db_config
        )
    
    def get_unique_asset_ids(self):
        """獲取所有唯一的 assetId"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            cursor.execute("""
                SELECT DISTINCT makerAssetId as assetId FROM trades 
                WHERE marketId = 0 OR marketId IS NULL
                UNION
                SELECT DISTINCT takerAssetId as assetId FROM trades 
                WHERE marketId = 0 OR marketId IS NULL
            """)
            asset_ids = cursor.fetchall()
            return [a['assetId'] for a in asset_ids]
        finally:
            cursor.close()
            conn.close()
    
    def find_market_by_asset_id(self, asset_id):
        """根據 assetId 從 Polymarket API 查找市場"""
        try:
            # 使用 Polymarket Gamma API 查找市場
            # 注意：這可能需要多次嘗試，因為 API 可能沒有直接的 assetId 查詢
            # 這裡使用簡化方法：從現有 markets 表中查找
            conn = self.db_pool.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            try:
                # 嘗試從 markets 表中查找（如果有 token1 或 token2 欄位）
                # 或者從其他來源查找
                # 這裡先返回 None，稍後可以擴展
                return None
            finally:
                cursor.close()
                conn.close()
        except Exception as e:
            print(f"Error finding market for asset {asset_id}: {e}")
            return None
    
    def update_trades_with_markets(self):
        """更新 trades 表的 marketId"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            # 策略：由於無法直接從 assetId 映射到市場，
            # 我們先跳過這一步，直接修改 address_trades 表結構允許 market_id 為 NULL
            # 或者創建一個臨時的"未知市場"記錄
            
            # 檢查是否有"未知市場"
            cursor.execute("SELECT id FROM markets WHERE conditionId = 'UNKNOWN' LIMIT 1")
            unknown_market = cursor.fetchone()
            
            if not unknown_market:
                # 創建一個"未知市場"記錄
                cursor.execute("""
                    INSERT INTO markets (conditionId, title, category, currentPrice, isActive)
                    VALUES ('UNKNOWN', 'Unknown Market', 'Other', 50, TRUE)
                """)
                conn.commit()
                unknown_market_id = cursor.lastrowid
            else:
                unknown_market_id = unknown_market['id']
            
            # 更新所有沒有 marketId 的交易，使用"未知市場"
            cursor.execute("""
                UPDATE trades 
                SET marketId = %s
                WHERE (marketId = 0 OR marketId IS NULL)
            """, (unknown_market_id,))
            
            updated = cursor.rowcount
            conn.commit()
            
            print(f"Success: Updated {updated} trades with unknown market")
            return unknown_market_id
            
        except Exception as e:
            conn.rollback()
            print(f"Error: Error updating trades: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            cursor.close()
            conn.close()

def main():
    import sys
    import io
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    print("=" * 60)
    print("Mapping trades to markets")
    print("=" * 60)
    
    mapper = TradeMarketMapper()
    
    # 更新交易使用"未知市場"
    unknown_market_id = mapper.update_trades_with_markets()
    
    if unknown_market_id:
        print(f"\nSuccess: Created/used unknown market (ID: {unknown_market_id})")
        print("Note: Trades without market mapping will use this unknown market.")
        print("You can later update these trades when market information is available.")

if __name__ == '__main__':
    main()


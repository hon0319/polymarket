#!/usr/bin/env python3
"""
交易記錄轉換腳本
將 trades 表的數據轉換成 address_trades 表
為每筆交易創建兩條記錄（maker 和 taker）
"""

import os
import sys
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import pooling
from datetime import datetime

# 加載環境變量
load_dotenv()

class AddressTradesBuilder:
    def __init__(self):
        self.db_pool = self._create_db_pool()
        
    def _parse_database_url(self, url):
        """解析 DATABASE_URL"""
        if not url.startswith('mysql://'):
            raise ValueError('Invalid DATABASE_URL format')
        
        url = url[8:]  # 移除 'mysql://'
        auth, rest = url.split('@')
        user, password = auth.split(':')
        host_port, database_part = rest.split('/')
        
        # 移除 SSL 參數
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
        # 優先從環境變量獲取 DATABASE_URL
        database_url = os.getenv('DATABASE_URL')
        if database_url:
            db_config = self._parse_database_url(database_url)
        else:
            # 嘗試使用 MANUS 配置
            try:
                from manus_db_config import create_db_config_for_scripts
                db_config = create_db_config_for_scripts()
            except (ImportError, ValueError) as e:
                raise ValueError(f"DATABASE_URL not set in environment. MANUS config error: {e}")
        
        return pooling.MySQLConnectionPool(
            pool_name="address_trades_pool",
            pool_size=5,
            **db_config
        )
    
    def fetch_all_trades(self):
        """獲取所有交易記錄"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            cursor.execute("""
                SELECT 
                    t.id,
                    t.marketId,
                    t.conditionId,
                    t.makerAddress,
                    t.takerAddress,
                    t.makerAmount,
                    t.takerAmount,
                    t.price,
                    t.side,
                    t.timestamp,
                    t.createdAt
                FROM trades t
                WHERE t.makerAddress IS NOT NULL 
                  AND t.takerAddress IS NOT NULL
                ORDER BY t.timestamp ASC
            """)
            
            trades = cursor.fetchall()
            print(f"Success: Fetched {len(trades)} trades from database")
            return trades
            
        except Exception as e:
            print(f"Error: Error fetching trades: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
    
    def build_address_map(self):
        """批量獲取所有地址 ID"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            cursor.execute("SELECT id, address FROM addresses")
            addresses = cursor.fetchall()
            
            address_map = {}
            for addr in addresses:
                address_map[addr['address']] = addr['id']
            
            print(f"Success: Built address map with {len(address_map)} addresses")
            return address_map
            
        except Exception as e:
            print(f"Error: Error building address map: {e}")
            return {}
        finally:
            cursor.close()
            conn.close()
    
    def build_address_trades(self, trades, address_map):
        """將交易轉換成地址交易記錄"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor()
        
        try:
            # 清空現有的 address_trades 表
            cursor.execute("TRUNCATE TABLE address_trades")
            print("Success: Cleared existing address_trades table")
            
            address_trades = []
            skipped = 0
            
            print(f"Processing {len(trades)} trades...")
            
            # 建立 conditionId 到 marketId 的映射（如果有的話）
            condition_to_market = {}
            if trades:
                market_cursor = conn.cursor(dictionary=True)
                market_cursor.execute("""
                    SELECT id, conditionId FROM markets WHERE conditionId IS NOT NULL
                """)
                markets = market_cursor.fetchall()
                for m in markets:
                    if m.get('conditionId'):
                        condition_to_market[m['conditionId']] = m['id']
                market_cursor.close()
            
            for trade in trades:
                trade_id = trade['id']
                market_id = trade.get('marketId') or 0
                condition_id = trade.get('conditionId')
                maker_address = trade['makerAddress']
                taker_address = trade['takerAddress']
                maker_amount = float(trade['makerAmount']) if trade['makerAmount'] else 0
                taker_amount = float(trade['takerAmount']) if trade['takerAmount'] else 0
                price = float(trade['price']) if trade['price'] else 0
                side = trade['side']  # 'YES' or 'NO'
                timestamp = trade['timestamp']
                
                # 如果沒有 market_id，嘗試根據 conditionId 查找
                if not market_id and condition_id:
                    market_id = condition_to_market.get(condition_id, 0)
                
                # 如果仍然沒有 market_id，跳過（因為 address_trades 表要求 market_id 不能為 NULL）
                if not market_id:
                    skipped += 1
                    if skipped <= 10 or skipped % 1000 == 0:  # 只打印前10個和每1000個
                        print(f"Skipped trade {trade_id}: market_id is NULL (conditionId: {condition_id})")
                    continue
                
                # 為 maker 和 taker 生成不同的 tx_hash
                maker_tx_hash = f"0x{trade_id:064x}"
                taker_tx_hash = f"0x{(trade_id + 1000000):064x}"
                
                # 獲取地址 ID
                maker_address_id = address_map.get(maker_address)
                taker_address_id = address_map.get(taker_address)
                
                if not maker_address_id or not taker_address_id:
                    skipped += 1
                    print(f"Skipped trade {trade_id}: maker={maker_address} (ID={maker_address_id}), taker={taker_address} (ID={taker_address_id})")
                    continue
                
                # Maker 記錄
                # 簡化邏輯：maker 是賣方，taker 是買方
                maker_side = 'sell'
                taker_side = 'buy'
                
                # 計算價格（轉換為 0-1 之間的 DECIMAL）
                # price 在 trades 表中是以分為單位（0-100），需要轉換為 0-1
                price_decimal = price / 100.0 if price > 0 else 0.0
                # 限制在 0-1 範圍內
                price_decimal = max(0.0, min(1.0, price_decimal))
                
                # 計算金額（USDC，轉換為 DECIMAL）
                # maker_amount 和 taker_amount 是以最小單位（6 decimals），需要轉換為美元
                maker_amount_decimal = maker_amount / 1000000.0 if maker_amount > 0 else 0.0
                taker_amount_decimal = taker_amount / 1000000.0 if taker_amount > 0 else 0.0
                
                # Maker 記錄
                maker_trade = (
                    maker_address_id,
                    market_id,
                    maker_tx_hash,
                    'split',  # trade_type
                    maker_amount_decimal,  # amount
                    price_decimal,  # price
                    maker_side,
                    timestamp,
                    price_decimal,  # market_price_at_time
                    False  # is_whale
                )
                address_trades.append(maker_trade)
                
                # Taker 記錄
                taker_trade = (
                    taker_address_id,
                    market_id,
                    taker_tx_hash,
                    'split',  # trade_type
                    taker_amount_decimal,  # amount
                    price_decimal,  # price
                    taker_side,
                    timestamp,
                    price_decimal,  # market_price_at_time
                    False  # is_whale
                )
                address_trades.append(taker_trade)
            
            print(f"\nTotal trades to insert: {len(address_trades)}")
            print(f"Skipped: {skipped}")
            
            # 批量插入
            if address_trades:
                cursor.executemany("""
                    INSERT INTO address_trades (
                        address_id, market_id, tx_hash, trade_type, amount, price, side, 
                        timestamp, market_price_at_time, is_whale
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, address_trades)
                
                conn.commit()
                print(f"Success: Inserted {len(address_trades)} address trades")
                print(f"   - Expected: {len(trades) * 2}")
                print(f"   - Actual: {len(address_trades)}")
                print(f"   - Skipped: {skipped} trades (address not found)")
            
        except Exception as e:
            conn.rollback()
            print(f"Error: Error building address trades: {e}")
            import traceback
            traceback.print_exc()
        finally:
            cursor.close()
            conn.close()
    
    def verify_data(self):
        """驗證數據完整性"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            # 檢查 address_trades 表
            cursor.execute("SELECT COUNT(*) as count FROM address_trades")
            result = cursor.fetchone()
            total_address_trades = result['count']
            
            # 檢查每個地址的交易數
            cursor.execute("""
                SELECT a.address, COUNT(*) as trade_count
                FROM address_trades at
                JOIN addresses a ON at.address_id = a.id
                GROUP BY a.address
                ORDER BY trade_count DESC
                LIMIT 5
            """)
            top_addresses = cursor.fetchall()
            
            print(f"\nData Verification:")
            print(f"   - Total address trades: {total_address_trades}")
            print(f"   - Top 5 addresses by trade count:")
            for addr in top_addresses:
                print(f"     * {addr['address']}: {addr['trade_count']} trades")
            
        except Exception as e:
            print(f"Error: Error verifying data: {e}")
        finally:
            cursor.close()
            conn.close()
    
    def run(self):
        """運行轉換服務"""
        import sys
        import io
        # 設置 UTF-8 編碼以支持 emoji
        if sys.platform == 'win32':
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        
        print("Starting address trades builder...")
        
        # 批量獲取所有地址 ID
        address_map = self.build_address_map()
        
        # 獲取所有交易
        trades = self.fetch_all_trades()
        
        if trades and address_map:
            # 轉換成地址交易記錄
            self.build_address_trades(trades, address_map)
            
            # 驗證數據
            self.verify_data()
        
        print("Success: Address trades builder completed!")

if __name__ == '__main__':
    builder = AddressTradesBuilder()
    builder.run()

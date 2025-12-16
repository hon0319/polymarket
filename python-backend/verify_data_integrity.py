#!/usr/bin/env python3
"""
數據完整性驗證腳本
驗證 trades、address_trades、addresses 表的數據完整性和準確性
"""
import os
import sys
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import pooling
from datetime import datetime

# 加載環境變量
load_dotenv("../.env")

class DataIntegrityVerifier:
    def __init__(self):
        self.db_pool = self._create_db_pool()
        
    def _parse_database_url(self, url):
        """解析 DATABASE_URL"""
        if not url or not url.startswith('mysql://'):
            raise ValueError('Invalid DATABASE_URL format')
        
        url = url[8:]  # 移除 'mysql://'
        auth, rest = url.split('@')
        user, password = auth.split(':')
        host_port, database_part = rest.split('/')
        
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
        if not database_url:
            raise ValueError("DATABASE_URL not set in environment")
        
        db_config = self._parse_database_url(database_url)
        return pooling.MySQLConnectionPool(
            pool_name="verify_pool",
            pool_size=5,
            **db_config
        )
    
    def verify_trades_table(self):
        """驗證 trades 表數據完整性"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        print("=" * 60)
        print("📊 驗證 trades 表數據完整性")
        print("=" * 60)
        
        try:
            # 總交易數
            cursor.execute("SELECT COUNT(*) as count FROM trades")
            total_trades = cursor.fetchone()['count']
            print(f"\n總交易數: {total_trades:,}")
            
            if total_trades == 0:
                print("⚠️  trades 表為空")
                return False
            
            # 檢查有效交易
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM trades 
                WHERE makerAddress IS NOT NULL AND makerAddress != ''
                  AND takerAddress IS NOT NULL AND takerAddress != ''
                  AND makerAmount > 0 AND takerAmount > 0 AND amount > 0
            """)
            valid_trades = cursor.fetchone()['count']
            print(f"有效交易: {valid_trades:,} ({valid_trades/total_trades*100:.1f}%)")
            
            # 檢查無效交易
            invalid_trades = total_trades - valid_trades
            if invalid_trades > 0:
                print(f"⚠️  無效交易: {invalid_trades:,} ({invalid_trades/total_trades*100:.1f}%)")
            
            # 檢查時間範圍
            cursor.execute("""
                SELECT 
                    MIN(timestamp) as earliest,
                    MAX(timestamp) as latest,
                    COUNT(DISTINCT DATE(timestamp)) as days
                FROM trades
            """)
            time_range = cursor.fetchone()
            if time_range['earliest']:
                print(f"\n時間範圍:")
                print(f"  最早: {time_range['earliest']}")
                print(f"  最新: {time_range['latest']}")
                print(f"  天數: {time_range['days']}")
            
            return valid_trades > 0 and invalid_trades == 0
            
        except Exception as e:
            print(f"❌ 驗證 trades 表時發生錯誤: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            cursor.close()
            conn.close()
    
    def verify_address_trades_table(self):
        """驗證 address_trades 表數據完整性"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        print("\n" + "=" * 60)
        print("📊 驗證 address_trades 表數據完整性")
        print("=" * 60)
        
        try:
            # 總記錄數
            cursor.execute("SELECT COUNT(*) as count FROM address_trades")
            total_address_trades = cursor.fetchone()['count']
            print(f"\n總記錄數: {total_address_trades:,}")
            
            # 獲取 trades 表記錄數
            cursor.execute("SELECT COUNT(*) as count FROM trades WHERE makerAddress IS NOT NULL AND makerAddress != ''")
            valid_trades = cursor.fetchone()['count']
            expected_address_trades = valid_trades * 2  # 每筆交易應該有 2 條記錄（maker 和 taker）
            
            print(f"預期記錄數: {expected_address_trades:,} (有效交易數 × 2)")
            print(f"實際記錄數: {total_address_trades:,}")
            
            if total_address_trades == 0:
                print("⚠️  address_trades 表為空")
                return False
            
            # 檢查記錄數是否匹配
            if abs(total_address_trades - expected_address_trades) > expected_address_trades * 0.1:  # 允許 10% 誤差
                print(f"⚠️  記錄數不匹配！差異: {abs(total_address_trades - expected_address_trades):,}")
            else:
                print("✅ 記錄數匹配")
            
            # 檢查每個地址的交易數
            cursor.execute("""
                SELECT 
                    a.address,
                    COUNT(*) as trade_count
                FROM address_trades at
                JOIN addresses a ON at.address_id = a.id
                GROUP BY a.address
                ORDER BY trade_count DESC
                LIMIT 5
            """)
            top_addresses = cursor.fetchall()
            
            print(f"\n前 5 個地址的交易數:")
            for addr in top_addresses:
                print(f"  {addr['address']}: {addr['trade_count']:,} 筆")
            
            return True
            
        except Exception as e:
            print(f"❌ 驗證 address_trades 表時發生錯誤: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            cursor.close()
            conn.close()
    
    def verify_addresses_table(self):
        """驗證 addresses 表數據完整性"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        print("\n" + "=" * 60)
        print("📊 驗證 addresses 表數據完整性")
        print("=" * 60)
        
        try:
            # 總地址數
            cursor.execute("SELECT COUNT(*) as count FROM addresses")
            total_addresses = cursor.fetchone()['count']
            print(f"\n總地址數: {total_addresses:,}")
            
            # 檢查有交易記錄的地址
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM addresses 
                WHERE total_trades > 0
            """)
            active_addresses = cursor.fetchone()['count']
            print(f"有交易記錄的地址: {active_addresses:,} ({active_addresses/total_addresses*100:.1f}%)")
            
            # 檢查有勝率數據的地址
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM addresses 
                WHERE win_rate IS NOT NULL AND settled_count > 0
            """)
            addresses_with_win_rate = cursor.fetchone()['count']
            print(f"有勝率數據的地址: {addresses_with_win_rate:,}")
            
            # 檢查可疑地址
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM addresses 
                WHERE is_suspicious = 1 AND suspicion_score >= 50
            """)
            suspicious_addresses = cursor.fetchone()['count']
            print(f"可疑地址（分數 ≥ 50）: {suspicious_addresses:,}")
            
            # 檢查統計數據
            cursor.execute("""
                SELECT 
                    AVG(total_volume) as avg_volume,
                    AVG(total_trades) as avg_trades,
                    AVG(win_rate) as avg_win_rate,
                    AVG(suspicion_score) as avg_suspicion
                FROM addresses
                WHERE total_trades > 0
            """)
            stats = cursor.fetchone()
            
            print(f"\n統計數據:")
            print(f"  平均交易量: ${float(stats['avg_volume'] or 0):,.2f}")
            print(f"  平均交易次數: {float(stats['avg_trades'] or 0):,.1f}")
            print(f"  平均勝率: {float(stats['avg_win_rate'] or 0):.2f}%")
            print(f"  平均可疑度: {float(stats['avg_suspicion'] or 0):.2f}/100")
            
            return True
            
        except Exception as e:
            print(f"❌ 驗證 addresses 表時發生錯誤: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            cursor.close()
            conn.close()
    
    def verify_markets_resolution(self):
        """驗證市場結算數據"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        print("\n" + "=" * 60)
        print("📊 驗證市場結算數據")
        print("=" * 60)
        
        try:
            # 總市場數
            cursor.execute("SELECT COUNT(*) as count FROM markets")
            total_markets = cursor.fetchone()['count']
            print(f"\n總市場數: {total_markets:,}")
            
            # 已結算市場
            cursor.execute("SELECT COUNT(*) as count FROM markets WHERE resolved = 1")
            resolved_markets = cursor.fetchone()['count']
            print(f"已結算市場: {resolved_markets:,} ({resolved_markets/total_markets*100:.1f}%)")
            
            # 有結算結果的市場
            cursor.execute("SELECT COUNT(*) as count FROM markets WHERE resolved = 1 AND winningOutcome IS NOT NULL")
            markets_with_outcome = cursor.fetchone()['count']
            print(f"有結算結果的市場: {markets_with_outcome:,}")
            
            return True
            
        except Exception as e:
            print(f"❌ 驗證市場結算數據時發生錯誤: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            cursor.close()
            conn.close()
    
    def verify_all(self):
        """驗證所有數據"""
        print("=" * 60)
        print("🔍 開始數據完整性驗證")
        print("=" * 60)
        
        results = {
            'trades': self.verify_trades_table(),
            'address_trades': self.verify_address_trades_table(),
            'addresses': self.verify_addresses_table(),
            'markets': self.verify_markets_resolution()
        }
        
        print("\n" + "=" * 60)
        print("📋 驗證結果總結")
        print("=" * 60)
        
        all_passed = True
        for table, passed in results.items():
            status = "✅ 通過" if passed else "❌ 失敗"
            print(f"{table}: {status}")
            if not passed:
                all_passed = False
        
        print("=" * 60)
        
        if all_passed:
            print("\n🎉 所有數據驗證通過！")
        else:
            print("\n⚠️  部分數據驗證失敗，請檢查上述問題")
        
        return all_passed

def main():
    verifier = DataIntegrityVerifier()
    verifier.verify_all()

if __name__ == '__main__':
    main()


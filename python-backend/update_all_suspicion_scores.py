#!/usr/bin/env python3
"""
批量更新所有地址的可疑度分數
使用優化後的算法重新計算所有地址的分數
"""
import os
import sys
from dotenv import load_dotenv
from address_analyzer import AddressAnalyzer
import mysql.connector
from mysql.connector import pooling
from datetime import datetime

# 加載環境變量
load_dotenv("../.env")

class SuspicionScoreUpdater:
    def __init__(self):
        self.analyzer = AddressAnalyzer()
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
            pool_name="suspicion_update_pool",
            pool_size=5,
            **db_config
        )
    
    def get_all_addresses(self, limit: int = None):
        """獲取所有地址 ID"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            query = "SELECT id FROM addresses ORDER BY id"
            if limit:
                query += f" LIMIT {limit}"
            cursor.execute(query)
            addresses = cursor.fetchall()
            return [addr['id'] for addr in addresses]
        except Exception as e:
            print(f"❌ 獲取地址列表時發生錯誤: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
    
    def update_address_suspicion_score(self, address_id: int, score: float, breakdown: dict):
        """更新地址的可疑度分數"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor()
        
        try:
            # 判斷是否可疑（分數 >= 50）
            is_suspicious = score >= 50
            
            cursor.execute("""
                UPDATE addresses 
                SET suspicion_score = %s,
                    is_suspicious = %s,
                    updated_at = NOW()
                WHERE id = %s
            """, (score, is_suspicious, address_id))
            
            conn.commit()
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"❌ 更新地址 {address_id} 可疑度分數時發生錯誤: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    def update_all_scores(self, limit: int = None, batch_size: int = 100):
        """
        更新所有地址的可疑度分數
        
        Args:
            limit: 限制處理的地址數量（用於測試）
            batch_size: 每批處理的地址數量
        """
        print("=" * 60)
        print("🚀 開始更新所有地址的可疑度分數")
        print("=" * 60)
        
        addresses = self.get_all_addresses(limit=limit)
        total = len(addresses)
        
        if total == 0:
            print("⚠️  沒有找到任何地址")
            return
        
        print(f"\n總共需要處理 {total:,} 個地址\n")
        
        updated_count = 0
        error_count = 0
        suspicious_count = 0
        
        for i, address_id in enumerate(addresses, 1):
            try:
                # 計算可疑度分數
                result = self.analyzer.calculate_suspicion_score(address_id)
                
                if result and 'total_score' in result:
                    score = result['total_score']
                    breakdown = result.get('breakdown', {})
                    
                    # 更新數據庫
                    if self.update_address_suspicion_score(address_id, score, breakdown):
                        updated_count += 1
                        
                        if score >= 50:
                            suspicious_count += 1
                        
                        # 每處理 10 個地址或最後一個時顯示進度
                        if i % 10 == 0 or i == total:
                            print(f"進度: {i}/{total} ({i/total*100:.1f}%) - "
                                  f"已更新: {updated_count}, 可疑地址: {suspicious_count}, 錯誤: {error_count}")
                else:
                    error_count += 1
                    print(f"⚠️  地址 {address_id} 計算失敗：結果格式不正確")
                    
            except Exception as e:
                error_count += 1
                print(f"❌ 處理地址 {address_id} 時發生錯誤: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        print("\n" + "=" * 60)
        print("📊 更新結果總結")
        print("=" * 60)
        print(f"總地址數: {total:,}")
        print(f"已更新: {updated_count:,}")
        print(f"可疑地址（分數 ≥ 50）: {suspicious_count:,}")
        print(f"錯誤: {error_count:,}")
        print("=" * 60)
        
        return {
            'total': total,
            'updated': updated_count,
            'suspicious': suspicious_count,
            'errors': error_count
        }

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='批量更新所有地址的可疑度分數')
    parser.add_argument('--limit', type=int, help='限制處理的地址數量（用於測試）')
    parser.add_argument('--address-id', type=int, help='只更新指定地址的可疑度分數')
    
    args = parser.parse_args()
    
    updater = SuspicionScoreUpdater()
    
    if args.address_id:
        # 只更新指定地址
        print(f"更新地址 {args.address_id} 的可疑度分數...")
        result = updater.analyzer.calculate_suspicion_score(args.address_id)
        
        if result and 'total_score' in result:
            updater.update_address_suspicion_score(
                args.address_id, 
                result['total_score'],
                result.get('breakdown', {})
            )
            print(f"\n✅ 完成！")
            print(f"   可疑度分數: {result['total_score']:.2f}/100")
            if 'breakdown' in result:
                breakdown = result['breakdown']
                print(f"   各維度分數:")
                print(f"     - 勝率: {breakdown.get('win_rate_score', 0):.1f}/30")
                print(f"     - 早期交易: {breakdown.get('early_trading_score', 0):.1f}/25")
                print(f"     - 交易規模: {breakdown.get('trade_size_score', 0):.1f}/20")
                print(f"     - 時機精準度: {breakdown.get('timing_score', 0):.1f}/15")
                print(f"     - 選擇性: {breakdown.get('selectivity_score', 0):.1f}/10")
        else:
            print("❌ 計算失敗")
    else:
        # 更新所有地址
        updater.update_all_scores(limit=args.limit)

if __name__ == '__main__':
    main()


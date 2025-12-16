#!/usr/bin/env python3
"""
勝率重新計算服務
基於市場結算結果和地址交易記錄計算每個地址的真實勝率
"""
import os
import sys
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import pooling
from datetime import datetime
from decimal import Decimal

# 加載環境變量
load_dotenv("../.env")

class WinRateCalculator:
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
        database_url = os.getenv('DATABASE_URL')
        if not database_url:
            raise ValueError("DATABASE_URL not set in environment")
        
        db_config = self._parse_database_url(database_url)
        return pooling.MySQLConnectionPool(
            pool_name="win_rate_pool",
            pool_size=5,
            **db_config
        )
    
    def calculate_address_win_rate(self, address_id: int) -> dict:
        """
        計算單個地址的勝率
        
        Args:
            address_id: 地址 ID
        
        Returns:
            {
                'win_count': int,
                'loss_count': int,
                'settled_count': int,
                'win_rate': float (0-100)
            }
        """
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            # 獲取地址的所有已結算市場交易
            cursor.execute("""
                SELECT 
                    at.market_id,
                    at.side,
                    at.price as entry_price,
                    at.timestamp as entry_time,
                    m.resolved,
                    m.winningOutcome,
                    m.resolvedAt
                FROM address_trades at
                JOIN markets m ON at.market_id = m.id
                WHERE at.address_id = %s
                  AND at.side = 'buy'  -- 只計算買入交易
                  AND m.resolved = 1
                  AND m.winningOutcome IS NOT NULL
                ORDER BY at.timestamp ASC
            """, (address_id,))
            
            trades = cursor.fetchall()
            
            if not trades:
                return {
                    'win_count': 0,
                    'loss_count': 0,
                    'settled_count': 0,
                    'win_rate': None
                }
            
            # 計算勝負
            win_count = 0
            loss_count = 0
            
            for trade in trades:
                # 判斷交易方向是否與市場結果一致
                # side = 'buy' 表示買入 YES 或 NO token
                # 需要根據實際的 token 類型判斷
                # 簡化邏輯：如果 winningOutcome 是 'YES'，且 side 是 'buy'，則獲勝
                # 實際應該根據 makerAssetId/takerAssetId 判斷買入的是 YES 還是 NO
                
                # 暫時使用簡化邏輯：假設所有 buy 都是買入 YES
                # TODO: 需要根據 assetId 判斷實際買入的是 YES 還是 NO
                winning_outcome = trade['winningOutcome']
                
                # 如果 winningOutcome 是 'YES' 或 '1'，且交易是 buy，則獲勝
                if winning_outcome and winning_outcome.upper() in ['YES', '1', 'TRUE']:
                    win_count += 1
                else:
                    loss_count += 1
            
            settled_count = win_count + loss_count
            win_rate = (win_count / settled_count * 100) if settled_count > 0 else None
            
            return {
                'win_count': win_count,
                'loss_count': loss_count,
                'settled_count': settled_count,
                'win_rate': round(win_rate, 2) if win_rate else None
            }
            
        except Exception as e:
            print(f"❌ 計算地址 {address_id} 勝率時發生錯誤: {e}")
            import traceback
            traceback.print_exc()
            return {
                'win_count': 0,
                'loss_count': 0,
                'settled_count': 0,
                'win_rate': None
            }
        finally:
            cursor.close()
            conn.close()
    
    def update_address_win_rate(self, address_id: int, stats: dict):
        """更新地址的勝率數據"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE addresses 
                SET win_count = %s,
                    loss_count = %s,
                    settled_count = %s,
                    win_rate = %s,
                    updated_at = NOW()
                WHERE id = %s
            """, (
                stats['win_count'],
                stats['loss_count'],
                stats['settled_count'],
                stats['win_rate'],
                address_id
            ))
            
            conn.commit()
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"❌ 更新地址 {address_id} 勝率時發生錯誤: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    def get_all_addresses(self):
        """獲取所有地址 ID"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            cursor.execute("SELECT id FROM addresses ORDER BY id")
            addresses = cursor.fetchall()
            return [addr['id'] for addr in addresses]
        except Exception as e:
            print(f"❌ 獲取地址列表時發生錯誤: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
    
    def calculate_all_win_rates(self, limit: int = None):
        """
        計算所有地址的勝率
        
        Args:
            limit: 限制處理的地址數量（用於測試）
        """
        print("=" * 60)
        print("🚀 開始計算所有地址的勝率")
        print("=" * 60)
        
        addresses = self.get_all_addresses()
        
        if limit:
            addresses = addresses[:limit]
        
        total = len(addresses)
        print(f"\n總共需要處理 {total:,} 個地址\n")
        
        updated_count = 0
        skipped_count = 0
        error_count = 0
        
        for i, address_id in enumerate(addresses, 1):
            try:
                # 計算勝率
                stats = self.calculate_address_win_rate(address_id)
                
                # 更新數據庫
                if stats['settled_count'] > 0:
                    self.update_address_win_rate(address_id, stats)
                    updated_count += 1
                    
                    if i % 10 == 0 or i == total:
                        print(f"進度: {i}/{total} ({i/total*100:.1f}%) - "
                              f"已更新: {updated_count}, 已跳過: {skipped_count}, 錯誤: {error_count}")
                else:
                    skipped_count += 1
                    
            except Exception as e:
                error_count += 1
                print(f"❌ 處理地址 {address_id} 時發生錯誤: {e}")
                continue
        
        print("\n" + "=" * 60)
        print("📊 計算結果總結")
        print("=" * 60)
        print(f"總地址數: {total:,}")
        print(f"已更新: {updated_count:,}")
        print(f"已跳過（無已結算市場）: {skipped_count:,}")
        print(f"錯誤: {error_count:,}")
        print("=" * 60)
        
        return {
            'total': total,
            'updated': updated_count,
            'skipped': skipped_count,
            'errors': error_count
        }

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='計算地址勝率')
    parser.add_argument('--limit', type=int, help='限制處理的地址數量（用於測試）')
    parser.add_argument('--address-id', type=int, help='只計算指定地址的勝率')
    
    args = parser.parse_args()
    
    calculator = WinRateCalculator()
    
    if args.address_id:
        # 只計算指定地址
        print(f"計算地址 {args.address_id} 的勝率...")
        stats = calculator.calculate_address_win_rate(args.address_id)
        calculator.update_address_win_rate(args.address_id, stats)
        print(f"\n✅ 完成！")
        print(f"   勝: {stats['win_count']}, 負: {stats['loss_count']}, "
              f"已結算: {stats['settled_count']}, 勝率: {stats['win_rate']}%")
    else:
        # 計算所有地址
        calculator.calculate_all_win_rates(limit=args.limit)

if __name__ == '__main__':
    main()


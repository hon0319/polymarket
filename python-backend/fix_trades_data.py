#!/usr/bin/env python3
"""
修復交易數據質量問題
1. 檢查當前數據質量
2. 刪除無效數據
3. 重新收集數據
"""
import os
import sys
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import pooling
from datetime import datetime

# 加載環境變量
# 嘗試從多個位置加載 .env 文件
import os
if os.path.exists("../.env"):
    load_dotenv("../.env")
elif os.path.exists(".env"):
    load_dotenv(".env")
elif os.path.exists("../../.env"):
    load_dotenv("../../.env")
else:
    load_dotenv()  # 從當前目錄或環境變量中加載

class TradesDataFixer:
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
        
        # TiDB Cloud 需要 SSL，但 mysql-connector-python 的 SSL 配置不同
        # 移除不支持的 SSL 參數
        db_config.pop('ssl_disabled', None)
        db_config.pop('ssl_verify_cert', None)
        db_config.pop('ssl_verify_identity', None)
        
        # 對於 TiDB Cloud，使用 ssl_verify_cert=False（因為沒有證書文件）
        # 或者設置 ssl_ca, ssl_cert, ssl_key（如果有）
        # 這裡先嘗試不使用 SSL 驗證（僅用於測試）
        try:
            return pooling.MySQLConnectionPool(
                pool_name="trades_fix_pool",
                pool_size=5,
                **db_config
            )
        except Exception as e:
            # 如果失敗，嘗試添加 SSL 配置
            print(f"警告: 連接失敗，嘗試使用 SSL: {e}")
            # TiDB Cloud 通常需要 SSL，但 mysql-connector-python 需要證書文件
            # 先嘗試不使用 SSL 驗證
            db_config['ssl_disabled'] = False
            return pooling.MySQLConnectionPool(
                pool_name="trades_fix_pool",
                pool_size=5,
                **db_config
            )
    
    def check_data_quality(self):
        """檢查數據質量"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            print("=" * 60)
            print("檢查交易數據質量")
            print("=" * 60)
            
            # 總交易數
            cursor.execute("SELECT COUNT(*) as count FROM trades")
            total_trades = cursor.fetchone()['count']
            print(f"\n總交易數: {total_trades:,}")
            
            if total_trades == 0:
                print("警告: trades 表為空，無需檢查數據質量")
                return {
                    'total': 0,
                    'invalid': 0,
                    'valid': 0
                }
            
            # 檢查缺失的地址
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM trades 
                WHERE makerAddress IS NULL OR makerAddress = '' 
                   OR takerAddress IS NULL OR takerAddress = ''
            """)
            missing_addresses = cursor.fetchone()['count']
            print(f"缺少地址的交易: {missing_addresses:,} ({missing_addresses/total_trades*100:.1f}%)")
            
            # 檢查缺失的金額
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM trades 
                WHERE makerAmount = 0 OR takerAmount = 0 OR amount = 0
            """)
            missing_amounts = cursor.fetchone()['count']
            print(f"金額為 0 的交易: {missing_amounts:,} ({missing_amounts/total_trades*100:.1f}%)")
            
            # 檢查完全無效的交易
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM trades 
                WHERE (makerAddress IS NULL OR makerAddress = '' 
                       OR takerAddress IS NULL OR takerAddress = '')
                   OR (makerAmount = 0 AND takerAmount = 0 AND amount = 0)
            """)
            invalid_trades = cursor.fetchone()['count']
            print(f"完全無效的交易: {invalid_trades:,} ({invalid_trades/total_trades*100:.1f}%)")
            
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
            
            print("\n" + "=" * 60)
            
            return {
                'total': total_trades,
                'invalid': invalid_trades,
                'valid': valid_trades
            }
            
        except Exception as e:
            print(f"❌ 檢查數據質量時發生錯誤: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            cursor.close()
            conn.close()
    
    def delete_invalid_trades(self, confirm=False):
        """刪除無效交易"""
        if not confirm:
            print("\n⚠️  這將刪除所有無效的交易記錄！")
            response = input("確認刪除？(yes/no): ")
            if response.lower() != 'yes':
                print("❌ 操作已取消")
                return False
        
        conn = self.db_pool.get_connection()
        cursor = conn.cursor()
        
        try:
            print("\n刪除無效交易...")
            
            # 刪除完全無效的交易
            cursor.execute("""
                DELETE FROM trades 
                WHERE (makerAddress IS NULL OR makerAddress = '' 
                       OR takerAddress IS NULL OR takerAddress = '')
                   OR (makerAmount = 0 AND takerAmount = 0 AND amount = 0)
            """)
            
            deleted_count = cursor.rowcount
            conn.commit()
            
            print(f"成功: 已刪除 {deleted_count:,} 筆無效交易")
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"❌ 刪除無效交易時發生錯誤: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            cursor.close()
            conn.close()
    
    def reset_sync_state(self):
        """重置同步狀態，從頭開始收集"""
        conn = self.db_pool.get_connection()
        cursor = conn.cursor()
        
        try:
            print("\n重置同步狀態...")
            
            cursor.execute("""
                DELETE FROM sync_state 
                WHERE serviceName = 'orderbook_collector'
            """)
            
            conn.commit()
            print("成功: 同步狀態已重置，下次運行 orderbook_collector.py 將從頭開始收集")
            return True
            
        except Exception as e:
            conn.rollback()
            print(f"❌ 重置同步狀態時發生錯誤: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    def verify_fix(self):
        """驗證修復後的數據質量"""
        print("\n" + "=" * 60)
        print("驗證修復後的數據質量")
        print("=" * 60)
        
        quality = self.check_data_quality()
        
        if quality and quality['valid'] > 0:
            print(f"\n成功: 數據質量檢查通過！")
            print(f"   有效交易: {quality['valid']:,}")
            return True
        else:
            print(f"\n警告: 數據質量仍有問題，請重新運行 orderbook_collector.py")
            return False

def main():
    import sys
    import io
    # 設置 UTF-8 編碼以支持 emoji
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    print("=" * 60)
    print("交易數據修復工具")
    print("=" * 60)
    
    fixer = TradesDataFixer()
    
    # 1. 檢查數據質量
    quality = fixer.check_data_quality()
    
    if not quality:
        print("❌ 無法檢查數據質量，請檢查數據庫連接")
        return 1
    
    # 2. 如果有很多無效數據，詢問是否刪除
        if quality['invalid'] > 0:
            print(f"\n發現 {quality['invalid']:,} 筆無效交易")
            
            if quality['invalid'] > quality['valid']:
                print("警告: 無效交易數量超過有效交易，建議刪除並重新收集")
            
            # 刪除無效交易
            if fixer.delete_invalid_trades(confirm=False):
                # 重置同步狀態
                fixer.reset_sync_state()
                
                print("\n" + "=" * 60)
                print("📋 下一步操作：")
                print("=" * 60)
                print("1. 運行 orderbook_collector.py 重新收集數據：")
                print("   cd python-backend")
                print("   python orderbook_collector.py")
                print("\n2. 運行 build_address_trades.py 建立地址交易記錄：")
                print("   python build_address_trades.py")
                print("\n3. 運行 address_discovery.py 更新地址統計：")
                print("   python discover_all_addresses.py")
                
                # 驗證
                fixer.verify_fix()
        else:
            print("成功: 大部分數據是有效的，可以繼續使用")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())


#!/usr/bin/env python3
"""
測試 Python 後端服務的基本功能
用於驗證修復後的穩定性
"""
import sys
import os
import time

# 添加當前目錄到 Python 路徑
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """測試所有必要的模組是否能正確導入"""
    print("🔍 測試模組導入...")
    try:
        from config import DATABASE_URL, OPENROUTER_API_KEY
        from models.model_factory import SwarmAgent
        from agents.polymarket_agent import PolymarketAgent
        print("✅ 所有模組導入成功")
        return True
    except Exception as e:
        print(f"❌ 模組導入失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_config():
    """測試配置是否正確"""
    print("\n🔍 測試配置...")
    from config import DATABASE_URL, OPENROUTER_API_KEY
    
    errors = []
    if not DATABASE_URL:
        errors.append("DATABASE_URL 未設置")
    if not OPENROUTER_API_KEY:
        errors.append("OPENROUTER_API_KEY 未設置")
    
    if errors:
        print(f"❌ 配置錯誤:")
        for error in errors:
            print(f"   • {error}")
        return False
    else:
        print("✅ 配置檢查通過")
        return True

def test_swarm_agent():
    """測試 SwarmAgent 初始化"""
    print("\n🔍 測試 SwarmAgent 初始化...")
    try:
        from models.model_factory import SwarmAgent
        
        models = [
            "openai/gpt-4o-mini",
            "anthropic/claude-3.5-haiku",
            "google/gemini-2.0-flash-exp:free"
        ]
        
        agent = SwarmAgent(models)
        print("✅ SwarmAgent 初始化成功")
        return True
    except Exception as e:
        print(f"❌ SwarmAgent 初始化失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database_connection():
    """測試數據庫連接"""
    print("\n🔍 測試數據庫連接...")
    try:
        from config import DATABASE_URL
        import mysql.connector
        from mysql.connector import pooling
        
        # 解析 DATABASE_URL
        url_parts = DATABASE_URL.replace("mysql://", "").split("@")
        user_pass = url_parts[0].split(":")
        host_db = url_parts[1].split("/")
        host_port = host_db[0].split(":")
        
        # 創建連接池
        db_pool = pooling.MySQLConnectionPool(
            pool_name="test_pool",
            pool_size=1,
            pool_reset_session=True,
            host=host_port[0],
            port=int(host_port[1]) if len(host_port) > 1 else 3306,
            user=user_pass[0],
            password=user_pass[1],
            database=host_db[1].split("?")[0],
            connect_timeout=10,
        )
        
        # 測試連接
        conn = db_pool.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        conn.close()
        
        print("✅ 數據庫連接成功")
        return True
    except Exception as e:
        print(f"❌ 數據庫連接失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_polymarket_agent():
    """測試 PolymarketAgent 初始化（不實際連接）"""
    print("\n🔍 測試 PolymarketAgent 初始化...")
    try:
        from agents.polymarket_agent import PolymarketAgent
        
        agent = PolymarketAgent()
        print("✅ PolymarketAgent 初始化成功")
        return True
    except Exception as e:
        print(f"❌ PolymarketAgent 初始化失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """運行所有測試"""
    print("=" * 60)
    print("🧪 Python 後端服務測試")
    print("=" * 60)
    
    tests = [
        ("模組導入", test_imports),
        ("配置檢查", test_config),
        ("SwarmAgent", test_swarm_agent),
        ("數據庫連接", test_database_connection),
        ("PolymarketAgent", test_polymarket_agent),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ 測試 '{name}' 發生異常: {e}")
            results.append((name, False))
    
    # 總結
    print("\n" + "=" * 60)
    print("📊 測試結果總結")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"{status} - {name}")
    
    print(f"\n總計: {passed}/{total} 測試通過")
    
    if passed == total:
        print("\n🎉 所有測試通過！後端服務應該可以正常啟動。")
        return 0
    else:
        print("\n⚠️ 部分測試失敗，請檢查上述錯誤信息。")
        return 1

if __name__ == "__main__":
    sys.exit(main())


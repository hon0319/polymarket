"""
MANUS 數據庫配置工具
自動從 MANUS 環境或配置文件中獲取數據庫連接信息
"""
import os
import json
from pathlib import Path
from typing import Optional, Dict

def get_manus_db_config() -> Optional[Dict[str, any]]:
    """
    從 MANUS 環境或配置文件中獲取數據庫配置
    
    Returns:
        數據庫配置字典，包含 host, port, user, password, database
        如果找不到配置，返回 None
    """
    # 方法 1: 從環境變量獲取（MANUS 可能自動設置）
    database_url = os.getenv('DATABASE_URL')
    if database_url:
        config = _parse_database_url(database_url)
        # 如果密碼為空，嘗試從其他環境變量獲取
        if not config.get('password'):
            config['password'] = os.getenv('MANUS_DB_PASSWORD') or os.getenv('DATABASE_PASSWORD') or ''
        return config
    
    # 方法 2: 從 MANUS 查詢記錄中提取（最後一次查詢）
    manus_db_dir = Path(__file__).parent.parent / '.manus' / 'db'
    if manus_db_dir.exists():
        # 查找最新的查詢記錄
        query_files = sorted(manus_db_dir.glob('db-query-*.json'), reverse=True)
        for query_file in query_files[:5]:  # 檢查最近 5 個查詢
            try:
                with open(query_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    command = data.get('command', '')
                    
                    # 從 mysql 命令中提取連接信息
                    if 'mysql' in command and '--host' in command:
                        config = _parse_mysql_command(command)
                        if config:
                            return config
            except Exception:
                continue
    
    # 方法 3: 從 MANUS 配置文件中獲取（如果存在）
    manus_config_file = Path(__file__).parent.parent / '.manus' / 'config.json'
    if manus_config_file.exists():
        try:
            with open(manus_config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                if 'database' in config:
                    return config['database']
        except Exception:
            pass
    
    return None

def _parse_database_url(url: str) -> Dict[str, any]:
    """解析 DATABASE_URL 格式的連接字符串（支持 SSL 參數）"""
    if not url.startswith('mysql://'):
        raise ValueError('Invalid DATABASE_URL format')
    
    url = url[8:]  # 移除 'mysql://'
    auth, rest = url.split('@', 1)
    user, password = auth.split(':', 1)
    host_port, database_part = rest.split('/', 1)
    
    # 移除 SSL 參數
    database = database_part.split('?')[0]
    
    if ':' in host_port:
        host, port = host_port.split(':')
        port = int(port)
    else:
        host = host_port
        port = 3306
    
    config = {
        'host': host,
        'port': port,
        'user': user,
        'password': password,
        'database': database
    }
    
    # 檢查是否有 SSL 參數
    if 'ssl=' in database_part:
        # TiDB Cloud 需要 SSL
        config['ssl_disabled'] = False
        config['ssl_verify_cert'] = True
        config['ssl_verify_identity'] = True
    
    return config

def _parse_mysql_command(command: str) -> Optional[Dict[str, any]]:
    """從 mysql 命令行中解析連接信息"""
    import re
    
    # 提取 --host
    host_match = re.search(r'--host\s+(\S+)', command)
    if not host_match:
        return None
    
    host = host_match.group(1)
    
    # 提取 --port
    port_match = re.search(r'--port\s+(\d+)', command)
    port = int(port_match.group(1)) if port_match else 3306
    
    # 提取 --user
    user_match = re.search(r'--user\s+(\S+)', command)
    if not user_match:
        return None
    
    user = user_match.group(1)
    
    # 提取 --database
    db_match = re.search(r'--database\s+(\S+)', command)
    if not db_match:
        return None
    
    database = db_match.group(1)
    
    # 注意：密碼通常不在命令中，需要從環境變量或其他地方獲取
    # MANUS 可能通過其他方式提供密碼
    password = os.getenv('MANUS_DB_PASSWORD') or os.getenv('DATABASE_PASSWORD')
    
    if not password:
        # 嘗試從 MANUS 環境變量中獲取
        password = os.getenv('DB_PASSWORD')
    
    return {
        'host': host,
        'port': port,
        'user': user,
        'password': password or '',  # 如果沒有密碼，使用空字符串
        'database': database
    }

def get_database_url() -> Optional[str]:
    """
    獲取完整的 DATABASE_URL 連接字符串
    
    Returns:
        DATABASE_URL 格式的連接字符串，如果無法構建則返回 None
    """
    config = get_manus_db_config()
    if not config:
        return None
    
    # 如果沒有密碼，嘗試從環境變量獲取
    if not config.get('password'):
        config['password'] = os.getenv('MANUS_DB_PASSWORD') or os.getenv('DATABASE_PASSWORD') or ''
    
    return f"mysql://{config['user']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"

def create_db_config_for_scripts() -> Dict[str, any]:
    """
    為腳本創建數據庫配置字典
    
    Returns:
        可以直接用於 mysql.connector 的配置字典
    """
    config = get_manus_db_config()
    if not config:
        raise ValueError("無法從 MANUS 獲取數據庫配置。請確保：\n"
                        "1. 在 MANUS 中已配置數據庫連接\n"
                        "2. 或設置 DATABASE_URL 環境變量\n"
                        "3. 或設置 MANUS_DB_PASSWORD 環境變量")
    
    # 如果沒有密碼，嘗試從環境變量獲取
    if not config.get('password'):
        config['password'] = os.getenv('MANUS_DB_PASSWORD') or os.getenv('DATABASE_PASSWORD') or ''
    
    return config

if __name__ == '__main__':
    # 測試函數
    print("測試 MANUS 數據庫配置...")
    config = get_manus_db_config()
    if config:
        print("找到數據庫配置:")
        print(f"  Host: {config['host']}")
        print(f"  Port: {config['port']}")
        print(f"  User: {config['user']}")
        print(f"  Database: {config['database']}")
        print(f"  Password: {'*' * len(config.get('password', '')) if config.get('password') else '(未設置)'}")
        
        db_url = get_database_url()
        if db_url:
            print(f"\nDATABASE_URL: {db_url.split('@')[0]}@...")  # 隱藏密碼
    else:
        print("未找到 MANUS 數據庫配置")
        print("\n請確保：")
        print("1. 在 MANUS 中已配置數據庫連接")
        print("2. 或設置 DATABASE_URL 環境變量")
        print("3. 或設置 MANUS_DB_PASSWORD 環境變量（如果從查詢記錄中提取）")


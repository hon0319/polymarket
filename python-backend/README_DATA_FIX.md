# 交易數據修復指南

## 問題描述

根據專案狀況報告，數據庫中的交易記錄存在嚴重的數據質量問題：
- `makerAddress` 和 `takerAddress` 欄位為空
- 交易金額（`makerAmount`, `takerAmount`, `amount`）為 0
- 這導致無法進行任何有意義的地址分析

## 修復步驟

### 步驟 1：檢查數據質量

運行診斷腳本檢查當前數據狀況：

```bash
cd python-backend
python fix_trades_data.py
```

這個腳本會顯示：
- 總交易數
- 缺少地址的交易數
- 金額為 0 的交易數
- 完全無效的交易數
- 有效交易數

### 步驟 2：刪除無效數據（可選）

如果無效數據數量超過有效數據，建議刪除並重新收集：

```bash
python fix_trades_data.py
# 當提示時輸入 'yes' 確認刪除
```

或者手動刪除：

```sql
DELETE FROM trades 
WHERE (makerAddress IS NULL OR makerAddress = '' 
       OR takerAddress IS NULL OR takerAddress = '')
   OR (makerAmount = 0 AND takerAmount = 0 AND amount = 0);
```

### 步驟 3：重置同步狀態

重置同步狀態，讓收集器從頭開始：

```bash
python fix_trades_data.py
# 腳本會自動重置同步狀態
```

或手動重置：

```sql
DELETE FROM sync_state WHERE serviceName = 'orderbook_collector';
```

### 步驟 4：重新收集數據

運行 Orderbook 收集器重新收集所有交易數據：

```bash
python orderbook_collector.py
```

這個腳本會：
- 從 Goldsky Orderbook Subgraph 獲取歷史交易數據
- 提取 maker/taker 地址和金額
- 保存到 trades 表
- 使用增量更新機制（從上次停止的地方繼續）

**注意：** 收集所有歷史數據可能需要較長時間（數小時），建議在後台運行。

### 步驟 5：建立地址交易記錄

將 trades 表的數據轉換成 address_trades 表：

```bash
python build_address_trades.py
```

這個腳本會：
- 為每筆交易創建兩條記錄（maker 和 taker）
- 建立地址與交易的關聯
- 驗證數據完整性

### 步驟 6：更新地址統計

運行地址發現服務更新地址統計：

```bash
python discover_all_addresses.py
```

這個腳本會：
- 從 trades 表提取所有唯一地址
- 計算每個地址的交易統計（總交易量、交易次數、平均金額）
- 自動標記巨鯨地址（交易量 > $100,000）
- 更新 addresses 表

### 步驟 7：驗證數據質量

再次運行診斷腳本驗證修復結果：

```bash
python fix_trades_data.py
```

應該看到：
- ✅ 有效交易數 > 0
- ✅ 缺少地址的交易數 = 0
- ✅ 金額為 0 的交易數 = 0

## 預期結果

修復完成後，您應該有：

1. **trades 表：**
   - 所有交易都有有效的 makerAddress 和 takerAddress
   - 所有交易都有有效的金額數據（makerAmount, takerAmount, amount > 0）

2. **address_trades 表：**
   - 每筆交易對應兩條記錄（maker 和 taker）
   - 總記錄數 = trades 表記錄數 × 2

3. **addresses 表：**
   - 所有地址都有正確的統計數據
   - 巨鯨地址已正確標記

## 故障排除

### 問題：收集器運行緩慢

**解決方案：**
- 這是正常的，因為需要處理大量歷史數據
- 可以在後台運行：`nohup python orderbook_collector.py > collector.log 2>&1 &`
- 使用 `sync_state` 表追蹤進度

### 問題：數據庫連接錯誤

**解決方案：**
- 檢查 `.env` 文件中的 `DATABASE_URL` 是否正確
- 確認數據庫服務正在運行
- 檢查網絡連接和防火牆設置

### 問題：GraphQL API 限流

**解決方案：**
- 收集器已實作重試機制和指數退避
- 如果持續遇到限流，可以增加重試延遲時間
- 考慮使用自己的 GraphQL 節點

## 相關文件

- `orderbook_collector.py` - Orderbook 數據收集器
- `build_address_trades.py` - 地址交易記錄構建器
- `discover_all_addresses.py` - 地址發現服務
- `fix_trades_data.py` - 數據修復工具

## 下一步

修復數據質量後，可以繼續：

1. 實作市場結算數據同步（`sync_market_resolution.py`）
2. 重新計算地址勝率
3. 更新可疑度分數
4. 驗證前端數據展示


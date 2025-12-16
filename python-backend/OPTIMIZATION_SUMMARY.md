# 數據質量修復與優化總結

## 已完成的工作

### 1. 數據庫 Schema 更新
- ✅ 在 `markets` 表中添加了 `resolved`、`winningOutcome`、`resolvedAt` 欄位
- ✅ 確保 `addresses` 表包含所有必要的統計欄位（win_count, loss_count, settled_count, win_rate, suspicion_score）

### 2. 修復交易數據質量問題
- ✅ 創建了 `fix_trades_data.py` 診斷和修復工具
- ✅ 修復了 `orderbook_collector.py` 中的 `ON DUPLICATE KEY UPDATE` 邏輯，避免覆蓋有效數據
- ✅ 添加了數據質量檢查和驗證功能

### 3. 完善市場結算數據同步
- ✅ 修復了 `sync_market_resolution.py` 的語法錯誤
- ✅ 修復了數據庫欄位映射問題（conditionId vs condition_id）
- ✅ 完善了市場結算狀態同步邏輯

### 4. 實作勝率重新計算
- ✅ 創建了 `calculate_win_rate.py` 腳本
- ✅ 基於市場結算結果和地址交易記錄計算真實勝率
- ✅ 支持批量更新所有地址的勝率

### 5. 優化可疑度算法
- ✅ 優化了 `address_analyzer.py` 中的早期交易檢測邏輯
  - 使用 `PriceMovementDetector` 檢測價格大幅變動
  - 識別在價格變動前 24-72 小時的交易
  - 備用邏輯：基於市場生命週期的早期交易檢測
- ✅ 優化了時機精準度計算邏輯
  - 使用實際的買入/賣出記錄計算持倉時間
  - 基於 FIFO 原則匹配買賣交易
  - 備用邏輯：使用市場結束時間計算持倉時間

### 6. 批量更新可疑度分數
- ✅ 創建了 `update_all_suspicion_scores.py` 腳本
- ✅ 支持批量更新所有地址的可疑度分數
- ✅ 支持單個地址的測試更新

### 7. 更新定時任務調度器
- ✅ 在 `cron_scheduler.py` 中添加了市場結算同步任務（每 6 小時運行一次）
- ✅ 在 `cron_scheduler.py` 中添加了勝率重新計算任務（每天運行一次）
- ✅ 修復了異步任務調用問題

### 8. 數據完整性驗證
- ✅ 創建了 `verify_data_integrity.py` 驗證腳本
- ✅ 驗證 trades、address_trades、addresses 表的數據完整性
- ✅ 驗證市場結算數據

## 創建的新文件

1. `python-backend/fix_trades_data.py` - 交易數據修復工具
2. `python-backend/calculate_win_rate.py` - 勝率重新計算腳本
3. `python-backend/update_all_suspicion_scores.py` - 批量更新可疑度分數腳本
4. `python-backend/verify_data_integrity.py` - 數據完整性驗證腳本
5. `python-backend/README_DATA_FIX.md` - 數據修復指南（之前已創建）

## 修改的文件

1. `drizzle/schema.ts` - 添加 markets 表的結算欄位
2. `python-backend/orderbook_collector.py` - 修復數據覆蓋問題
3. `python-backend/sync_market_resolution.py` - 修復語法錯誤和欄位映射
4. `python-backend/address_analyzer.py` - 優化早期交易和時機精準度計算
5. `python-backend/cron_scheduler.py` - 添加新的定時任務
6. `python-backend/fix_trades_data.py` - 修復除零錯誤

## 下一步操作（需要手動執行）

### Phase 1: 修復交易數據質量

1. **運行數據診斷**：
   ```bash
   cd python-backend
   python fix_trades_data.py
   ```

2. **根據診斷結果決定是否清理數據**：
   - 如果無效數據 > 有效數據，腳本會提示刪除
   - 確認後會自動重置同步狀態

3. **重新收集交易數據**：
   ```bash
   python orderbook_collector.py
   ```
   **注意**：這可能需要數小時，建議在後台運行

4. **建立地址交易記錄**：
   ```bash
   python build_address_trades.py
   ```

5. **更新地址統計**：
   ```bash
   python discover_all_addresses.py
   ```

### Phase 2: 同步市場結算數據

1. **運行市場結算同步**：
   ```bash
   python sync_market_resolution.py
   ```

2. **重新計算勝率**：
   ```bash
   python calculate_win_rate.py
   ```
   或測試單個地址：
   ```bash
   python calculate_win_rate.py --address-id 1
   ```

### Phase 3: 更新可疑度分數

1. **重新計算所有地址的可疑度分數**：
   ```bash
   python update_all_suspicion_scores.py
   ```
   或測試單個地址：
   ```bash
   python update_all_suspicion_scores.py --address-id 1
   ```

### Phase 4: 驗證數據完整性

1. **運行數據完整性驗證**：
   ```bash
   python verify_data_integrity.py
   ```

### Phase 5: 啟動定時任務

1. **啟動定時任務調度器**：
   ```bash
   python cron_scheduler.py
   ```
   或運行一次所有任務（測試）：
   ```bash
   python cron_scheduler.py --once
   ```

## 預期結果

完成所有步驟後，系統應該具備：

- ✅ 完整的交易數據（包含地址和金額）
- ✅ 真實的地址勝率（基於市場結算結果）
- ✅ 準確的可疑度分數（基於真實交易數據）
- ✅ 可靠的地址分析和排行榜功能
- ✅ 自動化的數據同步和更新機制

## 注意事項

1. **數據收集時間**：重新收集所有歷史數據可能需要數小時
2. **API 限流**：Goldsky Subgraph 可能有請求限制，已實作重試機制和延遲
3. **數據一致性**：確保所有相關表的數據保持同步
4. **性能影響**：批量更新操作可能影響數據庫性能，建議在低峰期執行
5. **數據庫遷移**：需要運行數據庫遷移以添加新的 markets 表欄位：
   ```bash
   npm run db:push
   # 或
   npx drizzle-kit push
   ```

## 故障排除

### 問題：數據庫連接錯誤
- 檢查 `.env` 文件中的 `DATABASE_URL` 是否正確
- 確認數據庫服務正在運行

### 問題：GraphQL API 限流
- 收集器已實作重試機制和指數退避
- 如果持續遇到限流，可以增加重試延遲時間

### 問題：勝率計算不準確
- 確保市場結算數據已同步（運行 `sync_market_resolution.py`）
- 檢查 `address_trades` 表是否有完整的交易記錄
- 驗證 `markets` 表的 `resolved` 和 `winningOutcome` 欄位

### 問題：可疑度分數為 0
- 確保 `address_trades` 表有數據
- 檢查地址是否有足夠的交易記錄（至少 10 筆）
- 驗證價格變動檢測是否正常工作

## 相關文檔

- `README_DATA_FIX.md` - 詳細的數據修復指南
- `docs/suspicion-score-algorithm.md` - 可疑度算法說明
- `docs/phase1-implementation-plan.md` - Phase 1 實作計劃


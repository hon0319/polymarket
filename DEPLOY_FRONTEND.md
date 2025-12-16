# 快速部署前端指南

## 🎯 目標

將 Bentana Insights 前端部署到 Vercel，讓您可以通過網頁訪問可視化界面。

## ⚡ 5 分鐘快速部署

### 步驟 1：準備代碼（如果還沒推送到 GitHub）

```bash
# 進入項目目錄
cd polymarket-insights-main/polymarket-insights-main

# 初始化 Git（如果還沒有）
git init
git add .
git commit -m "準備部署前端"

# 推送到 GitHub（替換為您的 repo URL）
git remote add origin https://github.com/your-username/polymarket-insights.git
git push -u origin main
```

### 步驟 2：在 Vercel 部署

1. **訪問 Vercel**
   - 打開 https://vercel.com
   - 使用 GitHub 帳號登入

2. **導入項目**
   - 點擊「Add New...」→「Project」
   - 選擇您的 `polymarket-insights` repository
   - 點擊「Import」

3. **配置項目**
   - **Framework Preset**: 選擇「Vite」或保持「Other」
   - **Root Directory**: 如果您的 repo 結構是 `polymarket-insights-main/polymarket-insights-main`，則設置為該路徑，否則留空
   - **Build Command**: `pnpm install && pnpm build`
   - **Output Directory**: `dist/public`
   - **Install Command**: `pnpm install`

4. **環境變量**（可選）
   - 在「Environment Variables」中添加：
     - `VITE_APP_TITLE` = `Bentana Insights`
     - `VITE_APP_LOGO` = `/logo.svg`

5. **部署**
   - 點擊「Deploy」
   - 等待構建完成（約 2-3 分鐘）

### 步驟 3：配置 API 連接

部署完成後，需要更新 `vercel.json` 以連接您的後端：

1. **獲取後端 URL**
   - 如果您使用 Railway：在 Railway 項目中找到您的服務 URL
   - 格式類似：`https://your-project.railway.app`

2. **更新 vercel.json**
   - 在 GitHub 中編輯 `vercel.json`
   - 將 `https://your-railway-backend.railway.app` 替換為您的實際後端 URL
   - 提交更改，Vercel 會自動重新部署

### 步驟 4：測試

1. 訪問 Vercel 提供的 URL（例如：`https://your-project.vercel.app`）
2. 檢查頁面是否正常加載
3. 打開瀏覽器開發者工具（F12），檢查是否有錯誤

## 🔧 如果遇到問題

### 構建失敗

**檢查**：
- 確保使用 `pnpm`（不是 `npm`）
- 檢查 `package.json` 中的依賴
- 查看 Vercel 構建日誌中的錯誤信息

**解決**：
```bash
# 本地測試構建
cd polymarket-insights-main/polymarket-insights-main
pnpm install
pnpm build
```

### API 連接失敗

**檢查**：
- `vercel.json` 中的後端 URL 是否正確
- 後端服務是否正在運行
- 瀏覽器 Console 中的錯誤信息

**解決**：
- 更新 `vercel.json` 中的 `destination` URL
- 確認後端允許來自 Vercel 域名的請求

### 頁面空白

**檢查**：
- 瀏覽器 Console 是否有 JavaScript 錯誤
- Network 面板中資源是否正確加載

**解決**：
- 檢查構建是否成功
- 確認 `dist/public` 目錄中有文件

## 📝 本地開發

如果您想在本地運行前端：

```bash
# 安裝依賴
cd polymarket-insights-main/polymarket-insights-main
pnpm install

# 啟動開發服務器
pnpm dev
```

前端將在 `http://localhost:5173` 運行。

**注意**：本地開發時，前端會嘗試連接到本地後端（如果後端也在運行）。

## 🎉 完成！

部署完成後，您將獲得：
- ✅ 可訪問的前端網站
- ✅ 自動 HTTPS
- ✅ 全球 CDN 加速
- ✅ 自動部署（每次推送到 GitHub）

## 📞 需要幫助？

如果遇到問題，請檢查：
1. [完整部署指南](./FRONTEND_DEPLOYMENT.md)
2. [Vercel 文檔](https://vercel.com/docs)
3. 項目中的 `DEPLOYMENT_VERCEL_RAILWAY.md`



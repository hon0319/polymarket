# 🚀 快速開始 - 部署前端網站

## 最簡單的部署方法

### 選項 1：使用 Vercel（推薦，5 分鐘）

1. **確保代碼在 GitHub**
   - 如果還沒有，將代碼推送到 GitHub

2. **訪問 Vercel**
   - 打開 https://vercel.com
   - 使用 GitHub 登入

3. **導入項目**
   - 點擊「Add New...」→「Project」
   - 選擇您的 repository
   - 點擊「Import」

4. **配置（使用默認設置即可）**
   - Framework: Vite（自動檢測）
   - Build Command: `pnpm install && pnpm build`（已自動設置）
   - Output Directory: `dist/public`（已自動設置）

5. **部署**
   - 點擊「Deploy」
   - 等待 2-3 分鐘

6. **完成！**
   - 訪問 Vercel 提供的 URL
   - 您的網站已經上線！

### 選項 2：本地運行（開發測試）

```bash
# 1. 進入項目目錄
cd C:\Users\LOAT\Desktop\CODE\polymarket-insights-main\polymarket-insights-main

# 2. 安裝依賴
pnpm install

# 3. 啟動開發服務器
pnpm dev
```

然後訪問 `http://localhost:5173`

## ⚠️ 重要配置

### 連接後端 API

部署後，需要更新 `vercel.json` 中的後端 URL：

1. 打開 `vercel.json`
2. 找到這一行：
   ```json
   "destination": "https://your-railway-backend.railway.app/api/:path*"
   ```
3. 將 `https://your-railway-backend.railway.app` 替換為您的實際後端 URL
4. 提交更改，Vercel 會自動重新部署

### 如果沒有後端

如果您的後端還沒有部署，可以：
1. 先部署前端（會顯示連接錯誤，但頁面可以訪問）
2. 部署後端後，更新 `vercel.json`
3. 重新部署前端

## 📝 檢查清單

部署前：
- [ ] 代碼已推送到 GitHub
- [ ] 已創建 Vercel 帳號

部署後：
- [ ] 網站可以訪問
- [ ] 更新了後端 URL（如果有後端）
- [ ] 測試了主要功能

## 🆘 遇到問題？

查看詳細文檔：
- [完整部署指南](./FRONTEND_DEPLOYMENT.md)
- [快速部署指南](./DEPLOY_FRONTEND.md)
- [Vercel 文檔](https://vercel.com/docs)



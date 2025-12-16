# 前端部署指南

本指南將幫助您將 Bentana Insights 前端部署到 Vercel，並連接到您的後端服務。

## 📋 前置要求

- GitHub 帳號
- Vercel 帳號（免費）
- 已部署的後端服務（Railway 或其他平台）
- Node.js 和 pnpm 已安裝（本地測試用）

## 🚀 快速部署步驟

### 方法 1：從 GitHub 部署到 Vercel（推薦）

#### 步驟 1：準備 GitHub Repository

1. 確保您的代碼已推送到 GitHub
2. 如果還沒有，執行以下命令：

```bash
cd polymarket-insights-main/polymarket-insights-main
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/your-username/polymarket-insights.git
git push -u origin main
```

#### 步驟 2：在 Vercel 部署

1. 訪問 [Vercel](https://vercel.com)
2. 使用 GitHub 帳號登入
3. 點擊「Add New...」→「Project」
4. 選擇您的 `polymarket-insights` repository
5. 點擊「Import」

#### 步驟 3：配置構建設置

在 Vercel 項目配置頁面：

**Framework Preset:** Vite

**Root Directory:** `polymarket-insights-main/polymarket-insights-main`（如果您的 repo 結構是這樣）

**Build Command:**
```bash
pnpm install && pnpm build
```

**Output Directory:**
```
dist/public
```

**Install Command:**
```bash
pnpm install
```

#### 步驟 4：配置環境變量

在 Vercel → Settings → Environment Variables 中添加：

```
VITE_APP_TITLE=Bentana Insights
VITE_APP_LOGO=/logo.svg
```

**重要**：如果您的後端在 Railway 或其他平台，需要更新 `vercel.json` 中的 API 代理配置。

#### 步驟 5：更新 vercel.json

編輯 `vercel.json`，將後端 URL 更新為您的實際後端地址：

```json
{
  "rewrites": [
    {
      "source": "/api/:path*",
      "destination": "https://your-backend-url.railway.app/api/:path*"
    }
  ]
}
```

#### 步驟 6：部署

1. 點擊「Deploy」
2. 等待構建完成
3. 訪問 Vercel 提供的 URL

---

### 方法 2：本地開發和測試

#### 步驟 1：安裝依賴

```bash
cd polymarket-insights-main/polymarket-insights-main
pnpm install
```

#### 步驟 2：創建環境變量文件

在項目根目錄創建 `.env` 文件：

```env
VITE_APP_TITLE=Bentana Insights
VITE_APP_LOGO=/logo.svg
```

#### 步驟 3：啟動開發服務器

```bash
pnpm dev
```

前端將在 `http://localhost:5173` 運行。

**注意**：本地開發時，前端會連接到本地後端（如果後端也在運行）。確保後端在 `http://localhost:3000` 或更新 `vite.config.ts` 中的代理配置。

---

## 🔧 配置說明

### vercel.json 配置

```json
{
  "version": 2,
  "buildCommand": "pnpm install && pnpm build",
  "outputDirectory": "dist/public",
  "framework": "vite",
  "installCommand": "pnpm install",
  "rewrites": [
    {
      "source": "/api/:path*",
      "destination": "https://your-backend-url.railway.app/api/:path*"
    }
  ],
  "headers": [
    {
      "source": "/api/(.*)",
      "headers": [
        {
          "key": "Access-Control-Allow-Credentials",
          "value": "true"
        },
        {
          "key": "Access-Control-Allow-Origin",
          "value": "*"
        }
      ]
    }
  ]
}
```

### 環境變量

| 變量名 | 說明 | 必需 | 默認值 |
|--------|------|------|--------|
| `VITE_APP_TITLE` | 應用標題 | 否 | Bentana Insights |
| `VITE_APP_LOGO` | Logo 路徑 | 否 | /logo.svg |

---

## 🔍 故障排除

### 問題 1：構建失敗

**錯誤**：`Cannot find module` 或依賴錯誤

**解決方案**：
1. 確保使用 `pnpm` 而不是 `npm`
2. 檢查 `package.json` 中的依賴是否正確
3. 嘗試刪除 `node_modules` 和 `pnpm-lock.yaml`，然後重新安裝

### 問題 2：API 請求失敗

**錯誤**：`Failed to fetch` 或 CORS 錯誤

**解決方案**：
1. 檢查 `vercel.json` 中的 API 代理配置是否正確
2. 確認後端服務正在運行
3. 檢查後端的 CORS 設置

### 問題 3：頁面空白

**錯誤**：頁面加載但顯示空白

**解決方案**：
1. 打開瀏覽器開發者工具（F12）
2. 檢查 Console 是否有錯誤
3. 檢查 Network 面板，確認資源是否正確加載
4. 確認 `dist/public` 目錄中有構建產物

### 問題 4：樣式不正確

**錯誤**：頁面樣式混亂或缺失

**解決方案**：
1. 確認 Tailwind CSS 配置正確
2. 檢查 `index.css` 是否正確導入
3. 確認構建過程中沒有 CSS 相關錯誤

---

## 📝 部署檢查清單

### 部署前
- [ ] 代碼已推送到 GitHub
- [ ] 環境變量已配置
- [ ] `vercel.json` 已更新後端 URL
- [ ] 本地測試通過

### 部署後
- [ ] 前端頁面可以訪問
- [ ] API 請求成功
- [ ] 樣式正確顯示
- [ ] 沒有 Console 錯誤
- [ ] 功能正常運作

---

## 🎯 下一步

部署完成後，您可以：

1. **自定義域名**：在 Vercel 設置中添加您的自定義域名
2. **環境變量管理**：為不同環境（開發、預生產、生產）設置不同的環境變量
3. **監控和日誌**：使用 Vercel Analytics 監控應用性能
4. **CI/CD**：配置自動部署，每次推送到 main 分支時自動部署

---

## 📚 相關資源

- [Vercel 文檔](https://vercel.com/docs)
- [Vite 文檔](https://vitejs.dev)
- [React 文檔](https://react.dev)
- [部署指南](./DEPLOYMENT_VERCEL_RAILWAY.md)



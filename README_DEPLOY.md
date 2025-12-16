# 📦 部署說明

## 🎯 快速部署前端

### 最簡單的方法（推薦）

1. **推送到 GitHub**（如果還沒有）
   ```bash
   git add .
   git commit -m "準備部署"
   git push
   ```

2. **在 Vercel 部署**
   - 訪問 https://vercel.com
   - 使用 GitHub 登入
   - 點擊「Add New...」→「Project」
   - 選擇您的 repository
   - 點擊「Deploy」

3. **完成！**
   - Vercel 會自動構建和部署
   - 2-3 分鐘後，您的網站就上線了！

### 本地測試構建

在部署前，可以先測試構建是否成功：

**Windows (PowerShell):**
```powershell
.\test-build.ps1
```

**或者手動執行:**
```bash
pnpm install
pnpm build
```

如果構建成功，會在 `dist/public` 目錄生成文件。

## 📚 詳細文檔

- **快速開始**: [QUICK_START.md](./QUICK_START.md)
- **完整部署指南**: [FRONTEND_DEPLOYMENT.md](./FRONTEND_DEPLOYMENT.md)
- **快速部署**: [DEPLOY_FRONTEND.md](./DEPLOY_FRONTEND.md)

## ⚙️ 配置後端連接

部署後，需要更新 `vercel.json` 中的後端 URL：

```json
{
  "rewrites": [
    {
      "source": "/api/:path*",
      "destination": "https://您的後端URL/api/:path*"
    }
  ]
}
```

## 🆘 需要幫助？

1. 查看 [QUICK_START.md](./QUICK_START.md) 了解基本步驟
2. 查看 [FRONTEND_DEPLOYMENT.md](./FRONTEND_DEPLOYMENT.md) 了解詳細配置
3. 檢查 Vercel 構建日誌中的錯誤信息



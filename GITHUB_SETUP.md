# 🔗 GitHub 連接指南

本指南將幫助您將項目連接到 GitHub 並推送代碼。

## 📋 前置要求

### 1. 安裝 Git

如果您的系統還沒有安裝 Git：

**Windows:**
1. 下載 Git for Windows: https://git-scm.com/download/win
2. 運行安裝程序，使用默認設置
3. 安裝完成後，重新打開終端

**驗證安裝:**
```powershell
git --version
```

### 2. 創建 GitHub 帳號

如果還沒有 GitHub 帳號：
1. 訪問 https://github.com
2. 點擊「Sign up」註冊
3. 完成註冊流程

### 3. 配置 Git（首次使用）

```bash
git config --global user.name "您的名字"
git config --global user.email "您的郵箱"
```

## 🚀 連接步驟

### 方法 1：連接到現有 GitHub 倉庫

如果您已經在 GitHub 上創建了倉庫：

```bash
# 1. 進入項目目錄
cd C:\Users\LOAT\Desktop\CODE\polymarket-insights-main\polymarket-insights-main

# 2. 初始化 Git（如果還沒有）
git init

# 3. 添加所有文件
git add .

# 4. 創建首次提交
git commit -m "Initial commit: Bentana Insights project"

# 5. 添加遠程倉庫（替換為您的倉庫 URL）
git remote add origin https://github.com/您的用戶名/您的倉庫名.git

# 6. 推送到 GitHub
git branch -M main
git push -u origin main
```

### 方法 2：在 GitHub 上創建新倉庫

#### 步驟 1：在 GitHub 創建倉庫

1. 訪問 https://github.com
2. 點擊右上角的「+」→「New repository」
3. 填寫倉庫信息：
   - **Repository name**: `polymarket-insights`（或您喜歡的名稱）
   - **Description**: `Bentana Insights - Polymarket 預測市場分析平台`
   - **Visibility**: 選擇 Public 或 Private
   - **不要**勾選「Initialize this repository with a README」
4. 點擊「Create repository」

#### 步驟 2：連接本地項目

GitHub 會顯示連接指令，但這裡是完整步驟：

```bash
# 1. 進入項目目錄
cd C:\Users\LOAT\Desktop\CODE\polymarket-insights-main\polymarket-insights-main

# 2. 初始化 Git（如果還沒有）
git init

# 3. 添加所有文件
git add .

# 4. 創建首次提交
git commit -m "Initial commit: Bentana Insights project"

# 5. 添加遠程倉庫（替換為您的倉庫 URL）
git remote add origin https://github.com/您的用戶名/您的倉庫名.git

# 6. 推送到 GitHub
git branch -M main
git push -u origin main
```

## 🔐 認證方式

### 選項 1：使用 Personal Access Token（推薦）

1. **創建 Token:**
   - 訪問 https://github.com/settings/tokens
   - 點擊「Generate new token」→「Generate new token (classic)」
   - 填寫名稱，選擇過期時間
   - 勾選 `repo` 權限
   - 點擊「Generate token」
   - **重要**: 複製並保存 token（只顯示一次）

2. **使用 Token 推送:**
   ```bash
   git push -u origin main
   # 用戶名: 您的 GitHub 用戶名
   # 密碼: 貼上剛才複製的 token
   ```

### 選項 2：使用 GitHub CLI

1. **安裝 GitHub CLI:**
   - 下載: https://cli.github.com
   - 或使用: `winget install GitHub.cli`

2. **登入:**
   ```bash
   gh auth login
   ```

3. **推送:**
   ```bash
   git push -u origin main
   ```

### 選項 3：使用 SSH（進階）

1. **生成 SSH Key:**
   ```bash
   ssh-keygen -t ed25519 -C "您的郵箱"
   ```

2. **添加到 GitHub:**
   - 複製 `~/.ssh/id_ed25519.pub` 的內容
   - 訪問 https://github.com/settings/keys
   - 點擊「New SSH key」
   - 貼上 key 並保存

3. **使用 SSH URL:**
   ```bash
   git remote set-url origin git@github.com:您的用戶名/您的倉庫名.git
   ```

## 📝 完整操作流程

### 第一次連接

```bash
# 1. 進入項目目錄
cd C:\Users\LOAT\Desktop\CODE\polymarket-insights-main\polymarket-insights-main

# 2. 檢查 Git 狀態
git status

# 3. 如果還沒有初始化，執行：
git init

# 4. 添加所有文件
git add .

# 5. 創建提交
git commit -m "Initial commit: Bentana Insights project"

# 6. 添加遠程倉庫（替換為您的 URL）
git remote add origin https://github.com/您的用戶名/您的倉庫名.git

# 7. 推送到 GitHub
git branch -M main
git push -u origin main
```

### 後續更新

```bash
# 1. 查看更改
git status

# 2. 添加更改的文件
git add .

# 3. 提交更改
git commit -m "描述您的更改"

# 4. 推送到 GitHub
git push
```

## 🆘 常見問題

### 問題 1：Git 未安裝

**錯誤**: `git: command not found`

**解決方案**:
1. 下載並安裝 Git: https://git-scm.com/download/win
2. 重新打開終端

### 問題 2：認證失敗

**錯誤**: `Authentication failed`

**解決方案**:
1. 使用 Personal Access Token 而不是密碼
2. 確保 token 有 `repo` 權限
3. 檢查 token 是否過期

### 問題 3：遠程倉庫已存在

**錯誤**: `remote origin already exists`

**解決方案**:
```bash
# 查看現有遠程倉庫
git remote -v

# 移除現有遠程倉庫
git remote remove origin

# 添加新的遠程倉庫
git remote add origin https://github.com/您的用戶名/您的倉庫名.git
```

### 問題 4：推送被拒絕

**錯誤**: `failed to push some refs`

**解決方案**:
```bash
# 如果遠程倉庫有內容，先拉取
git pull origin main --allow-unrelated-histories

# 然後再推送
git push -u origin main
```

## ✅ 驗證連接

推送成功後，訪問您的 GitHub 倉庫頁面，應該能看到所有文件。

## 🎯 下一步

連接成功後，您可以：
1. 在 Vercel 部署前端（參考 `QUICK_START.md`）
2. 繼續開發並推送到 GitHub
3. 使用 GitHub Actions 設置 CI/CD

## 📚 相關資源

- [Git 官方文檔](https://git-scm.com/doc)
- [GitHub 文檔](https://docs.github.com)
- [GitHub CLI 文檔](https://cli.github.com/manual/)


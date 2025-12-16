# 🔗 GitHub 連接步驟（詳細版）

## ⚠️ 重要：重新打開終端

安裝 Git 後，**必須重新打開終端**才能使用 Git 命令。

1. 關閉當前的終端/PowerShell
2. 重新打開一個新的終端/PowerShell
3. 然後繼續下面的步驟

---

## 📝 步驟 1：配置 Git（首次使用）

打開新的終端，執行以下命令配置您的身份：

```powershell
git config --global user.name "您的名字"
git config --global user.email "您的GitHub郵箱"
```

**範例：**
```powershell
git config --global user.name "John Doe"
git config --global user.email "john@example.com"
```

---

## 📝 步驟 2：在 GitHub 創建倉庫

1. **訪問 GitHub**
   - 打開 https://github.com
   - 登入您的帳號（如果還沒有，先註冊）

2. **創建新倉庫**
   - 點擊右上角的「+」圖標
   - 選擇「New repository」

3. **填寫倉庫信息**
   - **Repository name**: `polymarket-insights`（或您喜歡的名稱）
   - **Description**: `Bentana Insights - Polymarket 預測市場分析平台`（可選）
   - **Visibility**: 
     - 選擇 **Public**（公開，免費）
     - 或 **Private**（私有，需要付費帳號）
   - ⚠️ **不要勾選**「Add a README file」
   - ⚠️ **不要勾選**「Add .gitignore」
   - ⚠️ **不要勾選**「Choose a license」

4. **創建倉庫**
   - 點擊綠色的「Create repository」按鈕

5. **複製倉庫 URL**
   - 創建後，GitHub 會顯示倉庫頁面
   - 點擊綠色的「Code」按鈕
   - 複製 HTTPS URL（例如：`https://github.com/您的用戶名/polymarket-insights.git`）
   - **保存這個 URL，下一步會用到**

---

## 📝 步驟 3：連接本地項目到 GitHub

在終端中執行以下命令（**替換為您的實際信息**）：

```powershell
# 1. 進入項目目錄
cd C:\Users\LOAT\Desktop\CODE\polymarket-insights-main\polymarket-insights-main

# 2. 驗證 Git 已安裝
git --version

# 3. 初始化 Git 倉庫（如果還沒有）
git init

# 4. 添加所有文件
git add .

# 5. 創建首次提交
git commit -m "Initial commit: Bentana Insights project"

# 6. 添加遠程倉庫（替換為您剛才複製的 URL）
git remote add origin https://github.com/您的用戶名/您的倉庫名.git

# 7. 設置主分支名稱
git branch -M main

# 8. 推送到 GitHub
git push -u origin main
```

---

## 🔐 步驟 4：認證（推送時會要求）

當執行 `git push` 時，會要求您輸入認證信息。

### 方法 1：使用 Personal Access Token（推薦）

**創建 Token：**

1. 訪問 https://github.com/settings/tokens
2. 點擊「Generate new token」→「Generate new token (classic)」
3. 填寫信息：
   - **Note**: `Bentana Insights`（描述用途）
   - **Expiration**: 選擇過期時間（建議 90 天或 No expiration）
   - **Select scopes**: 勾選 `repo`（完整倉庫權限）
4. 點擊「Generate token」
5. **重要**：立即複製 token（只顯示一次！）
6. 保存 token 到安全的地方

**使用 Token 推送：**

當 `git push` 要求認證時：
- **Username**: 輸入您的 GitHub 用戶名
- **Password**: 貼上剛才複製的 token（不是您的 GitHub 密碼！）

### 方法 2：使用 GitHub Desktop（圖形界面，更簡單）

如果您不熟悉命令行，可以使用 GitHub Desktop：

1. 下載 GitHub Desktop: https://desktop.github.com
2. 安裝並登入您的 GitHub 帳號
3. 在 GitHub Desktop 中：
   - File → Add Local Repository
   - 選擇項目目錄
   - 點擊「Publish repository」
   - 選擇倉庫名稱和可見性
   - 點擊「Publish Repository」

---

## ✅ 步驟 5：驗證連接

推送成功後：

1. **訪問您的 GitHub 倉庫**
   - 打開 https://github.com/您的用戶名/您的倉庫名
   - 應該能看到所有項目文件

2. **檢查文件**
   - 確認所有文件都已上傳
   - 檢查文件結構是否正確

---

## 🎯 完整命令範例

假設您的 GitHub 用戶名是 `john`，倉庫名是 `polymarket-insights`：

```powershell
# 配置 Git
git config --global user.name "John"
git config --global user.email "john@example.com"

# 進入項目目錄
cd C:\Users\LOAT\Desktop\CODE\polymarket-insights-main\polymarket-insights-main

# 初始化並推送
git init
git add .
git commit -m "Initial commit: Bentana Insights project"
git remote add origin https://github.com/john/polymarket-insights.git
git branch -M main
git push -u origin main
```

---

## 🆘 常見問題

### 問題 1：Git 命令找不到

**解決方案：**
- 重新打開終端
- 如果還是不行，檢查 Git 安裝路徑是否在 PATH 中
- 可能需要重啟電腦

### 問題 2：認證失敗

**解決方案：**
- 確保使用 Personal Access Token 而不是密碼
- 檢查 token 是否過期
- 確認 token 有 `repo` 權限

### 問題 3：遠程倉庫已存在

**錯誤**: `fatal: remote origin already exists`

**解決方案：**
```powershell
# 查看現有遠程倉庫
git remote -v

# 移除現有遠程倉庫
git remote remove origin

# 重新添加
git remote add origin https://github.com/您的用戶名/您的倉庫名.git
```

### 問題 4：推送被拒絕

**錯誤**: `failed to push some refs`

**解決方案：**
```powershell
# 如果遠程倉庫有內容，先拉取
git pull origin main --allow-unrelated-histories

# 解決可能的衝突後，再推送
git push -u origin main
```

---

## 📚 下一步

連接成功後，您可以：

1. **部署前端到 Vercel**
   - 查看 `QUICK_START.md`
   - Vercel 可以直接從 GitHub 部署

2. **繼續開發**
   - 每次更改後：
     ```powershell
     git add .
     git commit -m "描述您的更改"
     git push
     ```

3. **查看 GitHub 倉庫**
   - 訪問您的倉庫頁面
   - 查看提交歷史
   - 管理代碼

---

## 💡 提示

- **每次更改後都要提交和推送**，這樣代碼才會保存到 GitHub
- **使用有意義的提交信息**，方便以後查看歷史
- **定期推送**，避免本地代碼丟失
- **使用 Personal Access Token** 比密碼更安全


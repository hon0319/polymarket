# GitHub 連接腳本 - 簡化版
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "GitHub 連接助手" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 檢查 Git 配置
$userName = git config --global user.name 2>$null
$userEmail = git config --global user.email 2>$null

if (-not $userName -or -not $userEmail) {
    Write-Host "需要先配置 Git 用戶信息" -ForegroundColor Yellow
    Write-Host ""
    
    if (-not $userName) {
        $name = Read-Host "請輸入您的名字（用於 Git 提交）"
        if ($name) {
            git config --global user.name $name
            Write-Host "✓ 已設置用戶名: $name" -ForegroundColor Green
        }
    }
    
    if (-not $userEmail) {
        $email = Read-Host "請輸入您的郵箱（建議使用 GitHub 郵箱）"
        if ($email) {
            git config --global user.email $email
            Write-Host "✓ 已設置郵箱: $email" -ForegroundColor Green
        }
    }
    Write-Host ""
} else {
    Write-Host "✓ Git 用戶配置:" -ForegroundColor Green
    Write-Host "  用戶名: $userName" -ForegroundColor White
    Write-Host "  郵箱: $userEmail" -ForegroundColor White
    Write-Host ""
}

# 檢查是否已初始化
if (-not (Test-Path ".git")) {
    Write-Host "初始化 Git 倉庫..." -ForegroundColor Yellow
    git init
    Write-Host "✓ Git 倉庫已初始化" -ForegroundColor Green
    Write-Host ""
}

# 檢查遠程倉庫
$remoteUrl = git remote get-url origin 2>$null
if ($remoteUrl) {
    Write-Host "✓ 已設置遠程倉庫: $remoteUrl" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "需要設置 GitHub 遠程倉庫" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "請先完成以下步驟:" -ForegroundColor Cyan
    Write-Host "1. 訪問 https://github.com 並登入" -ForegroundColor White
    Write-Host "2. 點擊右上角 '+' → 'New repository'" -ForegroundColor White
    Write-Host "3. 填寫倉庫名稱（例如: polymarket-insights）" -ForegroundColor White
    Write-Host "4. 選擇 Public 或 Private" -ForegroundColor White
    Write-Host "5. 不要勾選任何初始化選項" -ForegroundColor White
    Write-Host "6. 點擊 'Create repository'" -ForegroundColor White
    Write-Host "7. 複製倉庫的 HTTPS URL" -ForegroundColor White
    Write-Host ""
    
    $repoUrl = Read-Host "請貼上您的 GitHub 倉庫 URL (例如: https://github.com/用戶名/倉庫名.git)"
    
    if ($repoUrl) {
        git remote add origin $repoUrl
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ 遠程倉庫已添加: $repoUrl" -ForegroundColor Green
            $remoteUrl = $repoUrl
        } else {
            Write-Host "✗ 添加遠程倉庫失敗" -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "⚠ 未提供 URL，跳過遠程倉庫設置" -ForegroundColor Yellow
        Write-Host "您可以稍後手動執行: git remote add origin [URL]" -ForegroundColor Gray
        exit 0
    }
}

Write-Host ""

# 添加文件
Write-Host "添加文件到 Git..." -ForegroundColor Yellow
git add .
Write-Host "✓ 文件已添加" -ForegroundColor Green
Write-Host ""

# 檢查是否有更改
$status = git status --porcelain
if ($status) {
    Write-Host "創建提交..." -ForegroundColor Yellow
    git commit -m "Initial commit: Bentana Insights project"
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ 提交成功" -ForegroundColor Green
    } else {
        Write-Host "✗ 提交失敗" -ForegroundColor Red
        exit 1
    }
    Write-Host ""
} else {
    Write-Host "✓ 沒有需要提交的更改" -ForegroundColor Green
    Write-Host ""
}

# 推送到 GitHub
Write-Host "是否要推送到 GitHub? (Y/N)" -ForegroundColor Cyan
$push = Read-Host

if ($push -eq "Y" -or $push -eq "y") {
    Write-Host ""
    Write-Host "推送到 GitHub..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "⚠ 重要提示:" -ForegroundColor Yellow
    Write-Host "推送時會要求認證，請使用 Personal Access Token" -ForegroundColor White
    Write-Host ""
    Write-Host "如果還沒有 Token，請:" -ForegroundColor Cyan
    Write-Host "1. 訪問 https://github.com/settings/tokens" -ForegroundColor White
    Write-Host "2. 點擊 'Generate new token' → 'Generate new token (classic)'" -ForegroundColor White
    Write-Host "3. 勾選 'repo' 權限" -ForegroundColor White
    Write-Host "4. 生成並複製 Token" -ForegroundColor White
    Write-Host ""
    Write-Host "推送時:" -ForegroundColor Cyan
    Write-Host "- Username: 您的 GitHub 用戶名" -ForegroundColor White
    Write-Host "- Password: 貼上 Token（不是密碼！）" -ForegroundColor White
    Write-Host ""
    
    # 設置主分支
    git branch -M main 2>$null
    
    # 推送
    git push -u origin main
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "✓ 推送成功！" -ForegroundColor Green
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "您的代碼已上傳到 GitHub" -ForegroundColor Green
        Write-Host "訪問您的倉庫查看: $remoteUrl" -ForegroundColor Cyan
    } else {
        Write-Host ""
        Write-Host "✗ 推送失敗" -ForegroundColor Red
        Write-Host ""
        Write-Host "可能的原因:" -ForegroundColor Yellow
        Write-Host "1. 認證失敗 - 請使用 Personal Access Token" -ForegroundColor White
        Write-Host "2. 遠程倉庫不存在 - 請先在 GitHub 創建倉庫" -ForegroundColor White
        Write-Host "3. 網絡問題 - 請檢查網絡連接" -ForegroundColor White
        Write-Host ""
        Write-Host "查看 GITHUB_CONNECT_STEPS.md 了解詳細說明" -ForegroundColor Cyan
    }
} else {
    Write-Host ""
    Write-Host "已跳過推送" -ForegroundColor Yellow
    Write-Host "您可以稍後執行: git push -u origin main" -ForegroundColor Gray
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "完成" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan


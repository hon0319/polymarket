# GitHub 連接腳本
# 幫助您將項目連接到 GitHub

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "GitHub 連接助手" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 檢查 Git 是否安裝
try {
    $gitVersion = git --version
    Write-Host "✓ Git 已安裝: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Git 未安裝" -ForegroundColor Red
    Write-Host ""
    Write-Host "請先安裝 Git:" -ForegroundColor Yellow
    Write-Host "1. 訪問 https://git-scm.com/download/win" -ForegroundColor White
    Write-Host "2. 下載並安裝 Git for Windows" -ForegroundColor White
    Write-Host "3. 重新運行此腳本" -ForegroundColor White
    exit 1
}

Write-Host ""

# 檢查是否在 Git 倉庫中
if (Test-Path ".git") {
    Write-Host "✓ 已初始化 Git 倉庫" -ForegroundColor Green
} else {
    Write-Host "初始化 Git 倉庫..." -ForegroundColor Yellow
    git init
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ Git 初始化失敗" -ForegroundColor Red
        exit 1
    }
    Write-Host "✓ Git 倉庫已初始化" -ForegroundColor Green
}

Write-Host ""

# 檢查遠程倉庫
$remoteUrl = git remote get-url origin 2>$null
if ($remoteUrl) {
    Write-Host "✓ 已設置遠程倉庫: $remoteUrl" -ForegroundColor Green
    Write-Host ""
    Write-Host "當前遠程倉庫配置:" -ForegroundColor Cyan
    git remote -v
} else {
    Write-Host "⚠ 尚未設置遠程倉庫" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "請提供您的 GitHub 倉庫 URL:" -ForegroundColor Cyan
    Write-Host "格式: https://github.com/用戶名/倉庫名.git" -ForegroundColor Gray
    Write-Host "或: git@github.com:用戶名/倉庫名.git" -ForegroundColor Gray
    Write-Host ""
    $repoUrl = Read-Host "GitHub 倉庫 URL"
    
    if ($repoUrl) {
        git remote add origin $repoUrl
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ 遠程倉庫已添加: $repoUrl" -ForegroundColor Green
        } else {
            Write-Host "✗ 添加遠程倉庫失敗" -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "⚠ 未提供 URL，跳過遠程倉庫設置" -ForegroundColor Yellow
    }
}

Write-Host ""

# 檢查是否有未提交的更改
$status = git status --porcelain
if ($status) {
    Write-Host "發現未提交的更改" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "是否要添加並提交所有更改? (Y/N)" -ForegroundColor Cyan
    $commit = Read-Host
    
    if ($commit -eq "Y" -or $commit -eq "y") {
        Write-Host ""
        Write-Host "添加文件..." -ForegroundColor Yellow
        git add .
        
        Write-Host "創建提交..." -ForegroundColor Yellow
        $commitMessage = Read-Host "提交信息 (默認: Update project)"
        if (-not $commitMessage) {
            $commitMessage = "Update project"
        }
        git commit -m $commitMessage
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ 提交成功" -ForegroundColor Green
        } else {
            Write-Host "✗ 提交失敗" -ForegroundColor Red
        }
    }
} else {
    Write-Host "✓ 沒有未提交的更改" -ForegroundColor Green
}

Write-Host ""

# 檢查是否可以推送到遠程
if ($remoteUrl) {
    Write-Host "是否要推送到 GitHub? (Y/N)" -ForegroundColor Cyan
    $push = Read-Host
    
    if ($push -eq "Y" -or $push -eq "y") {
        Write-Host ""
        Write-Host "推送到 GitHub..." -ForegroundColor Yellow
        Write-Host "注意: 如果是第一次推送，可能需要認證" -ForegroundColor Gray
        Write-Host ""
        
        # 設置 main 分支
        git branch -M main 2>$null
        
        # 推送到遠程
        git push -u origin main
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "✓ 推送成功！" -ForegroundColor Green
        } else {
            Write-Host ""
            Write-Host "✗ 推送失敗" -ForegroundColor Red
            Write-Host ""
            Write-Host "可能的原因:" -ForegroundColor Yellow
            Write-Host "1. 認證失敗 - 請使用 Personal Access Token" -ForegroundColor White
            Write-Host "2. 遠程倉庫不存在 - 請先在 GitHub 創建倉庫" -ForegroundColor White
            Write-Host "3. 權限不足 - 檢查倉庫權限設置" -ForegroundColor White
            Write-Host ""
            Write-Host "查看 GITHUB_SETUP.md 了解詳細說明" -ForegroundColor Cyan
        }
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "完成" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "下一步:" -ForegroundColor Yellow
Write-Host "1. 如果推送成功，訪問您的 GitHub 倉庫查看" -ForegroundColor White
Write-Host "2. 查看 GITHUB_SETUP.md 了解詳細配置" -ForegroundColor White
Write-Host "3. 查看 QUICK_START.md 了解如何部署前端" -ForegroundColor White


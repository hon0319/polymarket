# 測試前端構建腳本
# 用於驗證前端是否可以正常構建

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "測試前端構建" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 檢查是否在正確的目錄
if (-not (Test-Path "package.json")) {
    Write-Host "錯誤: 找不到 package.json" -ForegroundColor Red
    Write-Host "請確保在項目根目錄運行此腳本" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ 找到 package.json" -ForegroundColor Green

# 檢查 pnpm 是否安裝
try {
    $pnpmVersion = pnpm --version
    Write-Host "✓ pnpm 已安裝 (版本: $pnpmVersion)" -ForegroundColor Green
} catch {
    Write-Host "錯誤: 未安裝 pnpm" -ForegroundColor Red
    Write-Host "請運行: npm install -g pnpm" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "安裝依賴..." -ForegroundColor Yellow
pnpm install

if ($LASTEXITCODE -ne 0) {
    Write-Host "錯誤: 依賴安裝失敗" -ForegroundColor Red
    exit 1
}

Write-Host "✓ 依賴安裝完成" -ForegroundColor Green
Write-Host ""

Write-Host "開始構建..." -ForegroundColor Yellow
pnpm build

if ($LASTEXITCODE -ne 0) {
    Write-Host "錯誤: 構建失敗" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✓ 構建成功！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "構建產物位於: dist/public" -ForegroundColor Cyan
Write-Host ""
Write-Host "下一步:" -ForegroundColor Yellow
Write-Host "1. 檢查 dist/public 目錄中的文件" -ForegroundColor White
Write-Host "2. 如果構建成功，可以部署到 Vercel" -ForegroundColor White
Write-Host "3. 查看 QUICK_START.md 了解部署步驟" -ForegroundColor White



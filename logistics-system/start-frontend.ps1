# 启动前端服务

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  装备物流管理系统 - 前端服务启动" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查Node.js
Write-Host "检查 Node.js..." -ForegroundColor Green
$nodeVersion = node --version 2>$null
if (-Not $nodeVersion) {
    Write-Host "错误: 未安装 Node.js！" -ForegroundColor Red
    Write-Host "请从 https://nodejs.org/ 下载并安装 Node.js" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "按回车键退出"
    exit 1
}
Write-Host "Node.js 版本: $nodeVersion" -ForegroundColor Green

# 进入frontend目录
Set-Location frontend

# 检查依赖
Write-Host ""
Write-Host "检查依赖..." -ForegroundColor Green
if (-Not (Test-Path "node_modules")) {
    Write-Host "正在安装依赖，这可能需要几分钟..." -ForegroundColor Yellow
    Write-Host ""
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "依赖安装失败！" -ForegroundColor Red
        Read-Host "按回车键退出"
        exit 1
    }
    Write-Host "依赖安装完成！" -ForegroundColor Green
} else {
    Write-Host "依赖已安装" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  前端服务启动中..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "前端地址: http://localhost:3000" -ForegroundColor Yellow
Write-Host ""
Write-Host "测试账号:" -ForegroundColor Gray
Write-Host "  管理员: admin / admin123" -ForegroundColor Gray
Write-Host "  大队长: brigade_leader / password123" -ForegroundColor Gray
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Gray
Write-Host ""

# 启动服务
npm run dev

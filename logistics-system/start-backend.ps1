# 启动后端服务
# 使用虚拟环境

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  装备物流管理系统 - 后端服务启动" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查虚拟环境是否存在
if (-Not (Test-Path "backend\venv\Scripts\Activate.ps1")) {
    Write-Host "错误: 虚拟环境不存在！" -ForegroundColor Red
    Write-Host "请先运行: cd backend && py -m venv venv" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "按回车键退出"
    exit 1
}

# 进入backend目录
Set-Location backend

Write-Host "1. 激活虚拟环境..." -ForegroundColor Green
.\venv\Scripts\Activate.ps1

Write-Host "2. 检查依赖..." -ForegroundColor Green
$needInstall = $false
if (-Not (Test-Path "venv\Lib\site-packages\fastapi")) {
    Write-Host "   需要安装依赖" -ForegroundColor Yellow
    $needInstall = $true
}

if ($needInstall) {
    Write-Host "3. 安装依赖..." -ForegroundColor Green
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "依赖安装失败！" -ForegroundColor Red
        Read-Host "按回车键退出"
        exit 1
    }
} else {
    Write-Host "   依赖已安装" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  后端服务启动中..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "API地址: http://localhost:8000" -ForegroundColor Yellow
Write-Host "API文档: http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "ReDoc:   http://localhost:8000/redoc" -ForegroundColor Yellow
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Gray
Write-Host ""

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 同时启动前后端服务
# 会打开两个新的PowerShell窗口

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  装备物流管理系统 - 完整启动" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$currentPath = Get-Location

Write-Host "1. 启动后端服务（新窗口）..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-File", "$currentPath\start-backend.ps1"
Start-Sleep -Seconds 2

Write-Host "2. 启动前端服务（新窗口）..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-File", "$currentPath\start-frontend.ps1"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  服务启动完成！" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "已打开两个新窗口:" -ForegroundColor Yellow
Write-Host "  窗口1: 后端服务 (http://localhost:8000)" -ForegroundColor Gray
Write-Host "  窗口2: 前端服务 (http://localhost:3000)" -ForegroundColor Gray
Write-Host ""
Write-Host "等待服务启动后，访问:" -ForegroundColor Yellow
Write-Host "  前端: http://localhost:3000" -ForegroundColor Cyan
Write-Host "  API文档: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "提示: 在各自窗口中按 Ctrl+C 停止服务" -ForegroundColor Gray
Write-Host ""

Read-Host "按回车键关闭此窗口"

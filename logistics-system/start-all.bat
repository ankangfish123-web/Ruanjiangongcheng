@echo off
chcp 65001 >nul
title 装备物流管理系统 - 完整启动

echo ========================================
echo   装备物流管理系统 - 完整启动
echo ========================================
echo.

echo [1] 启动后端服务（新窗口）...
start "后端服务" cmd /k "start-backend.bat"
timeout /t 2 /nobreak >nul

echo [2] 启动前端服务（新窗口）...
start "前端服务" cmd /k "start-frontend.bat"

echo.
echo ========================================
echo   服务启动完成！
echo ========================================
echo.
echo 已打开两个新窗口:
echo   窗口1: 后端服务 (http://localhost:8000)
echo   窗口2: 前端服务 (http://localhost:3000)
echo.
echo 等待服务启动后，访问:
echo   前端: http://localhost:3000
echo   API文档: http://localhost:8000/docs
echo.
echo 提示: 在各自窗口中按 Ctrl+C 停止服务
echo.

pause

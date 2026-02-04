@echo off
chcp 65001 >nul
title 装备物流管理系统 - 前端服务

echo ========================================
echo   装备物流管理系统 - 前端服务启动
echo ========================================
echo.

:: 检查Node.js
echo 检查 Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未安装 Node.js！
    echo 请从 https://nodejs.org/ 下载并安装 Node.js
    echo.
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('node --version') do set NODE_VERSION=%%i
echo Node.js 版本: %NODE_VERSION%

:: 进入frontend目录
cd frontend

:: 检查依赖
echo.
echo 检查依赖...
if not exist "node_modules" (
    echo 正在安装依赖，这可能需要几分钟...
    echo.
    call npm install
    if errorlevel 1 (
        echo [错误] 依赖安装失败！
        pause
        exit /b 1
    )
    echo 依赖安装完成！
) else (
    echo 依赖已安装
)

echo.
echo ========================================
echo   前端服务启动中...
echo ========================================
echo.
echo 前端地址: http://localhost:3000
echo.
echo 测试账号:
echo   管理员: admin / admin123
echo   大队长: brigade_leader / password123
echo.
echo 按 Ctrl+C 停止服务
echo.

:: 启动服务
npm run dev

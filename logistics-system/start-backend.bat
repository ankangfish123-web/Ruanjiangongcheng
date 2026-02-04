@echo off
chcp 65001 >nul
title 装备物流管理系统 - 后端服务

echo ========================================
echo   装备物流管理系统 - 后端服务启动
echo ========================================
echo.

:: 检查虚拟环境
if not exist "backend\venv\Scripts\activate.bat" (
    echo [错误] 虚拟环境不存在！
    echo 请先运行: cd backend ^&^& py -m venv venv
    echo.
    pause
    exit /b 1
)

:: 进入backend目录
cd backend

echo [1] 激活虚拟环境...
call venv\Scripts\activate.bat

echo [2] 检查依赖...
if not exist "venv\Lib\site-packages\fastapi" (
    echo    需要安装依赖
    echo [3] 安装依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败！
        pause
        exit /b 1
    )
) else (
    echo    依赖已安装
)

echo.
echo ========================================
echo   后端服务启动中...
echo ========================================
echo.
echo API地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo ReDoc:   http://localhost:8000/redoc
echo.
echo 按 Ctrl+C 停止服务
echo.

:: 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

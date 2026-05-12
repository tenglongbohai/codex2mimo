@echo off
echo ===================================
echo   codex2mimo - Codex 模型转换代理
echo ===================================
echo.

REM 检查依赖
python -c "import fastapi, uvicorn, httpx" 2>nul
if errorlevel 1 (
    echo 正在安装依赖...
    pip install fastapi uvicorn httpx
)

echo 启动代理中... (按 Ctrl+C 停止)
echo.
python proxy.py
pause

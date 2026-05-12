#!/bin/bash
echo "==================================="
echo "  codex2mimo - Codex 模型转换代理"
echo "==================================="
echo ""

# 检查依赖
python3 -c "import fastapi, uvicorn, httpx" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "正在安装依赖..."
    pip3 install fastapi uvicorn httpx
fi

echo "启动代理中... (按 Ctrl+C 停止)"
echo ""
python3 proxy.py

#!/bin/bash

# 快速啟動腳本

echo "====================================="
echo "股票追蹤系統 - 快速啟動"
echo "====================================="
echo ""

cd "$(dirname "$0")"

echo "正在啟動開發服務器..."
echo ""
echo "網站將運行在: http://localhost:8000"
echo "管理後台: http://localhost:8000/admin"
echo ""
echo "管理員帳號:"
echo "  帳號: admin"
echo "  密碼: admin123"
echo ""
echo "按 Ctrl+C 停止服務器"
echo "====================================="
echo ""

source venv/bin/activate
python manage.py runserver

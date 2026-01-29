#!/bin/bash

# 股票追蹤系統測試腳本

echo "====================================="
echo "股票追蹤系統 - 功能測試"
echo "====================================="
echo ""

# 進入專案目錄
cd "$(dirname "$0")"

# 啟動虛擬環境
source venv/bin/activate

echo "✓ 虛擬環境已啟動"
echo ""

# 測試 1: 檢查資料庫
echo "【測試 1】檢查資料庫..."
python manage.py showmigrations | grep -q "\[X\]"
if [ $? -eq 0 ]; then
    echo "✓ 資料庫遷移已完成"
else
    echo "✗ 資料庫遷移未完成"
fi
echo ""

# 測試 2: 檢查股票資料
echo "【測試 2】檢查股票資料..."
STOCK_COUNT=$(python manage.py shell -c "from stocks.models import Stock; print(Stock.objects.count())")
echo "   股票總數: $STOCK_COUNT"
if [ "$STOCK_COUNT" -gt 0 ]; then
    echo "✓ 股票資料已匯入"
else
    echo "✗ 股票資料未匯入"
fi
echo ""

# 測試 3: 檢查 Celery 配置
echo "【測試 3】檢查 Celery 配置..."
python manage.py shell -c "from stockTrackProject.celery import app; print('Celery App:', app.main)" > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✓ Celery 配置正確"
else
    echo "✗ Celery 配置錯誤"
fi
echo ""

# 測試 4: 檢查爬蟲功能
echo "【測試 4】檢查爬蟲模組..."
python -c "from stocks.crawler import GoodInfoCrawler; print('✓ 爬蟲模組載入成功')" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✓ 爬蟲模組正常"
else
    echo "✗ 爬蟲模組錯誤"
fi
echo ""

# 測試 5: 檢查模板
echo "【測試 5】檢查網頁模板..."
if [ -f "stocks/templates/stocks/base.html" ]; then
    echo "✓ 模板文件存在"
else
    echo "✗ 模板文件缺失"
fi
echo ""

# 測試 6: 檢查管理後台
echo "【測試 6】檢查管理後台..."
python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); print('管理員數量:', User.objects.filter(is_superuser=True).count())"
echo ""

echo "====================================="
echo "測試完成！"
echo "====================================="
echo ""
echo "下一步："
echo "1. 啟動開發服務器: python manage.py runserver"
echo "2. 訪問網站: http://localhost:8000"
echo "3. 訪問管理後台: http://localhost:8000/admin"
echo "   帳號: admin"
echo "   密碼: admin123"
echo ""

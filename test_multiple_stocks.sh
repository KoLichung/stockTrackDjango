#!/bin/bash

# 測試多支股票的爬蟲功能
# 使用 Yahoo Finance

echo "════════════════════════════════════════════════"
echo "  測試多支股票爬蟲（Yahoo Finance）"
echo "════════════════════════════════════════════════"
echo ""

# 測試的股票代碼
STOCKS=("2330" "2317" "2454" "2881" "2882")

# 計數器
SUCCESS=0
FAILED=0

for STOCK in "${STOCKS[@]}"
do
    echo "────────────────────────────────────────────────"
    echo "正在測試股票: $STOCK"
    echo "────────────────────────────────────────────────"
    
    # 執行爬蟲
    OUTPUT=$(python manage.py test_crawler_yahoo $STOCK 2>&1)
    
    # 檢查是否成功
    if echo "$OUTPUT" | grep -q "✓ 成功取得資料"; then
        echo "✅ 成功"
        SUCCESS=$((SUCCESS + 1))
    else
        echo "❌ 失敗"
        FAILED=$((FAILED + 1))
        echo "$OUTPUT"
    fi
    
    # 等待 3 秒避免請求過快
    if [ "$STOCK" != "${STOCKS[-1]}" ]; then
        echo "等待 3 秒..."
        sleep 3
    fi
    echo ""
done

echo "════════════════════════════════════════════════"
echo "  測試完成"
echo "════════════════════════════════════════════════"
echo "成功: $SUCCESS"
echo "失敗: $FAILED"
echo "總計: ${#STOCKS[@]}"
echo ""
echo "查看結果："
echo "  http://localhost:8000/admin/stocks/stockdailydata/"
echo ""
echo "查看資料："
python -c "
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stockTrackProject.settings')
django.setup()
from stocks.models import StockDailyData
from datetime import date
print('\n今日爬取成功的股票：')
print('─' * 60)
for d in StockDailyData.objects.filter(date=date.today(), crawl_status='success').order_by('stock__stock_code'):
    print(f'{d.stock.stock_code} {d.stock.stock_name:8s} | 股價 {d.closing_price:8} | 市值 {d.market_cap:10.2f}億')
print('─' * 60)
"

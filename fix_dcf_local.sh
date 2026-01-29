#!/bin/bash

# 顏色定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
cat << "EOF"
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║       修復 DCF 估值 & 更新 Models                        ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

echo -e "${YELLOW}本腳本將執行以下操作：${NC}"
echo "  1. 清理 dcf_valuation 資料（移除 \$15 改為 15）"
echo "  2. 刪除 field_5 ~ field_10 欄位"
echo "  3. dcf_valuation 從 CharField 改為 IntegerField"
echo "  4. 修正價差計算（DCF估值 - 股價）"
echo ""
echo -e "${RED}⚠️  警告：此操作會修改資料庫結構！${NC}"
echo -e "${YELLOW}是否繼續？(y/n)${NC}"
read -r confirm

if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
    echo -e "${RED}已取消操作${NC}"
    exit 0
fi

echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 1: 清理 DCF 估值資料${NC}"
echo -e "${BLUE}========================================${NC}"
python manage.py clean_dcf_valuation

if [ $? -ne 0 ]; then
    echo -e "${RED}✗ 資料清理失敗${NC}"
    exit 1
fi

echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 2: 生成資料庫遷移檔案${NC}"
echo -e "${BLUE}========================================${NC}"
python manage.py makemigrations

if [ $? -ne 0 ]; then
    echo -e "${RED}✗ 生成遷移檔案失敗${NC}"
    exit 1
fi

echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 3: 執行資料庫遷移${NC}"
echo -e "${BLUE}========================================${NC}"
python manage.py migrate

if [ $? -ne 0 ]; then
    echo -e "${RED}✗ 執行遷移失敗${NC}"
    exit 1
fi

echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 4: 驗證資料${NC}"
echo -e "${BLUE}========================================${NC}"
echo "檢查前 10 筆股票的 DCF 估值："
python manage.py shell << 'PYEOF'
from stocks.models import Stock
stocks = Stock.objects.exclude(dcf_valuation__isnull=True)[:10]
print("\n股票代碼 | 公司名稱 | DCF估值 | 類型")
print("-" * 60)
for stock in stocks:
    print(f"{stock.stock_code:8} | {stock.stock_name:20} | {stock.dcf_valuation:8} | {type(stock.dcf_valuation).__name__}")
print("")
PYEOF

echo ""
echo -e "${GREEN}"
cat << "EOF"
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║               ✅ 所有操作完成！                          ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

echo -e "${YELLOW}【已完成的修改】${NC}"
echo "  ✓ dcf_valuation: CharField → IntegerField"
echo "  ✓ 資料清理: \$15 → 15"
echo "  ✓ 刪除欄位: field_5 ~ field_10"
echo "  ✓ 價差計算: 改為 DCF估值 - 股價"
echo ""
echo -e "${YELLOW}【下一步】${NC}"
echo "  1. 測試網頁: python manage.py runserver"
echo "  2. 檢查股票列表: http://localhost:8000/"
echo "  3. 部署到遠端: ./update.sh"
echo ""

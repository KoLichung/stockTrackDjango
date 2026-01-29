#!/bin/bash

# 設定遠端伺服器資訊
REMOTE_USER="root"
REMOTE_HOST="45.76.162.18"
REMOTE_DIR="/root/stockTrackDjango"
SSH_CONN="${REMOTE_USER}@${REMOTE_HOST}"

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
║       🚀 遠端修復 DCF 估值 & 更新 Models                ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

echo -e "${YELLOW}目標伺服器：${REMOTE_HOST}${NC}"
echo ""
echo -e "${YELLOW}本腳本將執行以下操作：${NC}"
echo "  1. 同步代碼到遠端"
echo "  2. 清理 dcf_valuation 資料（\$15 → 15）"
echo "  3. 刪除 field_5 ~ field_10 欄位"
echo "  4. dcf_valuation 從 CharField 改為 IntegerField"
echo "  5. 修正價差計算（DCF估值 - 股價）"
echo "  6. 重啟服務"
echo ""
echo -e "${RED}⚠️  警告：此操作會修改遠端資料庫結構！${NC}"
echo -e "${YELLOW}是否繼續？(y/n)${NC}"
read -r confirm

if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
    echo -e "${RED}已取消操作${NC}"
    exit 0
fi

# 1. 檢查 SSH 連線
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 1: 檢查 SSH 連線${NC}"
echo -e "${BLUE}========================================${NC}"
ssh -q ${SSH_CONN} exit
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ SSH 連線失敗${NC}"
    exit 1
fi
echo -e "${GREEN}✅ SSH 連線成功${NC}"

# 2. 備份遠端資料庫
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 2: 備份遠端資料庫${NC}"
echo -e "${BLUE}========================================${NC}"
ssh ${SSH_CONN} << EOF
    cd ${REMOTE_DIR}
    if [ -f db.sqlite3 ]; then
        BACKUP_NAME="db.sqlite3.backup.\$(date +%Y%m%d_%H%M%S)"
        cp db.sqlite3 \${BACKUP_NAME}
        echo "✅ 資料庫已備份到 \${BACKUP_NAME}"
    else
        echo "⚠️  資料庫檔案不存在"
    fi
EOF

# 3. 同步代碼到遠端
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 3: 同步代碼到遠端${NC}"
echo -e "${BLUE}========================================${NC}"

# 排除資料庫檔案
rsync -avz --progress \
    --exclude 'venv/' \
    --exclude '__pycache__/' \
    --exclude '*.pyc' \
    --exclude '.git/' \
    --exclude '*.log' \
    --exclude 'db.sqlite3' \
    --exclude 'db.sqlite3.*' \
    --exclude '.DS_Store' \
    ./ ${SSH_CONN}:${REMOTE_DIR}/

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ 代碼同步失敗${NC}"
    exit 1
fi
echo -e "${GREEN}✅ 代碼同步成功${NC}"

# 4. 在遠端執行修復操作
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 4: 在遠端執行修復操作${NC}"
echo -e "${BLUE}========================================${NC}"

ssh ${SSH_CONN} << 'ENDSSH'
    set -e  # 出錯立即停止
    cd /root/stockTrackDjango
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "4.1 清理 DCF 估值資料"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    docker compose -f docker-compose.prod.yml run --rm web python manage.py clean_dcf_valuation
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "4.2 生成資料庫遷移檔案"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    docker compose -f docker-compose.prod.yml run --rm web python manage.py makemigrations
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "4.3 執行資料庫遷移"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    docker compose -f docker-compose.prod.yml run --rm web python manage.py migrate
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "4.4 驗證資料"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    docker compose -f docker-compose.prod.yml run --rm web python manage.py shell << 'PYEOF'
from stocks.models import Stock
stocks = Stock.objects.exclude(dcf_valuation__isnull=True)[:10]
print("\n股票代碼 | 公司名稱             | DCF估值 | 類型")
print("-" * 60)
for stock in stocks:
    print(f"{stock.stock_code:8} | {stock.stock_name:20} | {stock.dcf_valuation:8} | {type(stock.dcf_valuation).__name__}")
print("")
PYEOF
    
    echo ""
    echo "✅ 資料庫修復完成"
ENDSSH

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ 遠端執行失敗${NC}"
    echo -e "${YELLOW}您可以登入遠端檢查錯誤：${NC}"
    echo "    ssh ${SSH_CONN}"
    echo "    cd ${REMOTE_DIR}"
    exit 1
fi

# 5. 重啟服務
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 5: 重啟服務${NC}"
echo -e "${BLUE}========================================${NC}"

ssh ${SSH_CONN} << 'ENDSSH'
    cd /root/stockTrackDjango
    docker compose -f docker-compose.prod.yml restart web
    echo "✅ Web 服務已重啟"
ENDSSH

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ 服務重啟失敗${NC}"
    exit 1
fi

# 6. 檢查服務狀態
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 6: 檢查服務狀態${NC}"
echo -e "${BLUE}========================================${NC}"

ssh ${SSH_CONN} << 'ENDSSH'
    cd /root/stockTrackDjango
    docker compose -f docker-compose.prod.yml ps
ENDSSH

echo ""
echo -e "${GREEN}"
cat << "EOF"
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║               ✅ 遠端修復完成！                          ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

echo -e "${YELLOW}【已完成的修改】${NC}"
echo "  ✓ dcf_valuation: CharField → IntegerField"
echo "  ✓ 資料清理: \$15 → 15"
echo "  ✓ 刪除欄位: field_5 ~ field_10"
echo "  ✓ 價差計算: 改為 DCF估值 - 股價"
echo "  ✓ Web 服務已重啟"
echo ""
echo -e "${YELLOW}【驗證網站】${NC}"
echo "  🌐 http://45.76.162.18:8000/"
echo ""
echo -e "${YELLOW}【價差說明】${NC}"
echo "  🟢 正數（綠色）= DCF估值 > 股價 = 被低估 = 好"
echo "  🔴 負數（紅色）= DCF估值 < 股價 = 被高估 = 不好"
echo ""
echo -e "${YELLOW}【資料庫備份】${NC}"
echo "  如果需要還原，請登入遠端："
echo "    ssh ${SSH_CONN}"
echo "    cd ${REMOTE_DIR}"
echo "    ls -lh db.sqlite3.backup.*"
echo ""

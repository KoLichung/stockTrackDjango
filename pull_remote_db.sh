#!/bin/bash

# 設定遠端伺服器資訊
REMOTE_USER="root"
REMOTE_HOST="45.76.162.18"
REMOTE_DIR="/root/stockTrackDjango"
SSH_CONN="${REMOTE_USER}@${REMOTE_HOST}"
LOCAL_BACKUP_DIR="./db_backups"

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
║       📥 拉取遠端資料庫備份                             ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

# 1. 檢查 SSH 連線
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 1: 檢查 SSH 連線${NC}"
echo -e "${BLUE}========================================${NC}"
ssh -q ${SSH_CONN} exit
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ SSH 連線失敗${NC}"
    exit 1
fi
echo -e "${GREEN}✅ SSH 連線成功${NC}"

# 2. 建立本地備份目錄
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 2: 建立本地備份目錄${NC}"
echo -e "${BLUE}========================================${NC}"
mkdir -p ${LOCAL_BACKUP_DIR}
echo -e "${GREEN}✅ 目錄已建立: ${LOCAL_BACKUP_DIR}${NC}"

# 3. 在遠端建立備份
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 3: 在遠端建立資料庫備份${NC}"
echo -e "${BLUE}========================================${NC}"

BACKUP_NAME="db_remote_$(date +%Y%m%d_%H%M%S).sqlite3"

ssh ${SSH_CONN} << EOF
    cd ${REMOTE_DIR}
    if [ -f db.sqlite3 ]; then
        cp db.sqlite3 ${BACKUP_NAME}
        echo "✅ 遠端備份已建立: ${BACKUP_NAME}"
        echo "   檔案大小: \$(du -h ${BACKUP_NAME} | cut -f1)"
    else
        echo "❌ 遠端資料庫檔案不存在"
        exit 1
    fi
EOF

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ 遠端備份建立失敗${NC}"
    exit 1
fi

# 4. 下載備份到本地
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 4: 下載備份到本地${NC}"
echo -e "${BLUE}========================================${NC}"

scp ${SSH_CONN}:${REMOTE_DIR}/${BACKUP_NAME} ${LOCAL_BACKUP_DIR}/

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ 下載失敗${NC}"
    exit 1
fi

echo -e "${GREEN}✅ 下載成功${NC}"

# 5. 清理遠端臨時備份
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}步驟 5: 清理遠端臨時備份${NC}"
echo -e "${BLUE}========================================${NC}"

ssh ${SSH_CONN} << EOF
    cd ${REMOTE_DIR}
    rm -f ${BACKUP_NAME}
    echo "✅ 遠端臨時檔案已清理"
EOF

# 6. 顯示結果
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}本地備份檔案${NC}"
echo -e "${BLUE}========================================${NC}"
ls -lh ${LOCAL_BACKUP_DIR}/${BACKUP_NAME}

echo ""
echo -e "${GREEN}"
cat << "EOF"
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║               ✅ 備份下載完成！                          ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

echo -e "${YELLOW}【備份檔案位置】${NC}"
echo "  📁 ${LOCAL_BACKUP_DIR}/${BACKUP_NAME}"
echo ""

echo -e "${YELLOW}【如何使用此備份】${NC}"
echo ""
echo "1. 覆蓋本地資料庫（⚠️  會刪除本地資料）："
echo "   cp ${LOCAL_BACKUP_DIR}/${BACKUP_NAME} db.sqlite3"
echo ""
echo "2. 檢查備份內容："
echo "   sqlite3 ${LOCAL_BACKUP_DIR}/${BACKUP_NAME}"
echo "   sqlite> .tables"
echo "   sqlite> SELECT COUNT(*) FROM stocks_stock;"
echo "   sqlite> .quit"
echo ""
echo "3. 查看所有備份："
echo "   ls -lh ${LOCAL_BACKUP_DIR}/"
echo ""
echo "4. 還原到遠端（⚠️  會覆蓋遠端資料）："
echo "   scp ${LOCAL_BACKUP_DIR}/${BACKUP_NAME} ${SSH_CONN}:${REMOTE_DIR}/db.sqlite3"
echo ""

echo -e "${YELLOW}【歷史備份】${NC}"
BACKUP_COUNT=$(ls -1 ${LOCAL_BACKUP_DIR}/ 2>/dev/null | wc -l)
echo "  總共有 ${BACKUP_COUNT} 個備份檔案"
echo ""
if [ ${BACKUP_COUNT} -gt 0 ]; then
    echo "  最近 5 個備份："
    ls -1t ${LOCAL_BACKUP_DIR}/ | head -5 | while read file; do
        size=$(du -h "${LOCAL_BACKUP_DIR}/${file}" | cut -f1)
        echo "    • ${file} (${size})"
    done
fi
echo ""

#!/bin/bash

# 股票追蹤系統 - 自動部署腳本
# 使用方式: ./deploy.sh

set -e  # 遇到錯誤立即停止

echo "════════════════════════════════════════════════════════════"
echo "  股票追蹤系統 - Docker 部署腳本"
echo "════════════════════════════════════════════════════════════"
echo ""

# 伺服器資訊
SERVER_IP="45.76.162.18"
SERVER_USER="root"
PROJECT_NAME="stockTrackDjango"
REMOTE_DIR="/root/${PROJECT_NAME}"

echo "📡 伺服器：${SERVER_USER}@${SERVER_IP}"
echo "📁 部署目錄：${REMOTE_DIR}"
echo ""

# 檢查本機資料庫
if [ ! -f "db.sqlite3" ]; then
    echo "⚠️  警告：找不到 db.sqlite3 檔案"
    echo "   建議先在本機執行："
    echo "   python manage.py migrate"
    echo "   python manage.py import_csv"
    echo ""
    read -p "是否繼續部署？(y/N) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "部署已取消"
        exit 1
    fi
else
    echo "✓ 找到本機資料庫 db.sqlite3"
    echo ""
fi

# 檢查 SSH 連線
echo "1️⃣  檢查 SSH 連線..."
if ssh -o ConnectTimeout=5 ${SERVER_USER}@${SERVER_IP} "echo '連線成功'" 2>/dev/null; then
    echo "   ✓ SSH 連線正常"
else
    echo "   ✗ SSH 連線失敗，請檢查："
    echo "     - IP 地址是否正確"
    echo "     - SSH 密碼或金鑰"
    echo "     - 防火牆設定"
    exit 1
fi
echo ""

# 建立遠端目錄
echo "2️⃣  建立遠端目錄..."
ssh ${SERVER_USER}@${SERVER_IP} "mkdir -p ${REMOTE_DIR}"
echo "   ✓ 目錄已建立"
echo ""

# 複製專案檔案（包含資料庫）
echo "3️⃣  複製專案檔案到伺服器（包含資料庫）..."
rsync -avz --progress \
    --exclude='venv/' \
    --exclude='__pycache__/' \
    --exclude='*.pyc' \
    --exclude='.git/' \
    --exclude='*.log' \
    --exclude='.DS_Store' \
    ./ ${SERVER_USER}@${SERVER_IP}:${REMOTE_DIR}/
echo "   ✓ 檔案複製完成（包含 db.sqlite3）"
echo ""

# 在伺服器上執行初始化
echo "4️⃣  在伺服器上執行初始化..."
ssh ${SERVER_USER}@${SERVER_IP} << 'ENDSSH'
cd /root/stockTrackDjango

echo "   🔒 設定防火牆..."
# 安裝並啟用 UFW
apt-get install -y ufw

# 允許 SSH（避免鎖住自己）
ufw allow 22/tcp

# 允許 HTTP（Port 8000）
ufw allow 8000/tcp

# 啟用防火牆（使用 --force 避免互動式確認）
ufw --force enable

# 顯示防火牆狀態
ufw status
echo "   ✓ 防火牆已設定（Port 22, 8000 已開放）"

echo ""
echo "   📦 安裝 Docker 和 Docker Compose..."
# 更新套件列表
apt-get update

# 安裝 Docker
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
    echo "   ✓ Docker 安裝完成"
else
    echo "   ✓ Docker 已安裝"
fi

# 安裝 Docker Compose
if ! command -v docker-compose &> /dev/null; then
    apt-get install -y docker-compose-plugin
    echo "   ✓ Docker Compose 安裝完成"
else
    echo "   ✓ Docker Compose 已安裝"
fi

# 啟動 Docker 服務
systemctl start docker
systemctl enable docker
echo "   ✓ Docker 服務已啟動"

echo ""
echo "   🔨 建置 Docker 映像..."
docker compose build

echo ""
echo "   🚀 啟動服務..."
docker compose up -d

echo ""
echo "   ⏳ 等待服務啟動（10 秒）..."
sleep 10

echo ""
echo "   📊 執行資料庫遷移（確保結構一致）..."
docker compose exec -T web python manage.py migrate

echo ""
echo "   ⏰ 設置 Celery Beat 定時任務..."
docker compose exec -T web python manage.py setup_periodic_tasks --run-if-missed

echo ""
echo "   ℹ️  已使用本機資料庫（db.sqlite3），包含所有股票資料"
echo "   ℹ️  無需重新匯入 CSV 或建立管理員帳號"

ENDSSH

echo ""
echo "════════════════════════════════════════════════════════════"
echo "  ✅ 部署完成！"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "📊 服務狀態："
ssh ${SERVER_USER}@${SERVER_IP} "cd ${REMOTE_DIR} && docker compose ps"
echo ""
echo "🌐 訪問網站："
echo "   http://${SERVER_IP}:8000/"
echo ""
echo "🔧 Django Admin："
echo "   http://${SERVER_IP}:8000/admin/"
echo "   帳號：使用本機的管理員帳號"
echo ""
echo "🔒 防火牆："
echo "   Port 22 (SSH) - 已開放"
echo "   Port 8000 (HTTP) - 已開放"
echo ""
echo "📝 查看日誌："
echo "   ssh ${SERVER_USER}@${SERVER_IP}"
echo "   cd ${REMOTE_DIR}"
echo "   docker compose logs -f"
echo ""
echo "🔄 重新啟動："
echo "   ssh ${SERVER_USER}@${SERVER_IP}"
echo "   cd ${REMOTE_DIR}"
echo "   docker compose restart"
echo ""

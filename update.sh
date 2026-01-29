#!/bin/bash

# 設定遠端伺服器資訊
REMOTE_USER="root"
REMOTE_HOST="45.76.162.18"
REMOTE_DIR="/root/stockTrackDjango"
SSH_CONN="${REMOTE_USER}@${REMOTE_HOST}"

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║                                                           ║"
echo "║         🔄 更新遠端伺服器程式碼 (${REMOTE_HOST})          ║"
echo "║                                                           ║"
echo "╚═══════════════════════════════════════════════════════════╝"

# 1. 檢查 SSH 連線
echo -e "\n--- 1. 檢查 SSH 連線 ---"
ssh -q ${SSH_CONN} exit
if [ $? -ne 0 ]; then
    echo "❌ SSH 連線失敗。請檢查 SSH 金鑰或密碼，並確保伺服器可連線。"
    exit 1
fi
echo "✅ SSH 連線成功。"

# 2. 備份遠端資料庫（安全起見）
echo -e "\n--- 2. 備份遠端資料庫 ---"
ssh ${SSH_CONN} << EOF
    cd ${REMOTE_DIR}
    if [ -f db.sqlite3 ]; then
        BACKUP_NAME="db.sqlite3.backup.\$(date +%Y%m%d_%H%M%S)"
        cp db.sqlite3 \${BACKUP_NAME}
        echo "✅ 資料庫已備份為: \${BACKUP_NAME}"
    else
        echo "⚠️ 未找到遠端資料庫檔案，跳過備份。"
    fi
EOF

# 3. 複製專案檔案到伺服器（排除資料庫）
echo -e "\n--- 3. 複製更新的程式碼到伺服器 ---"
rsync -avz --progress \
    --exclude='venv/' \
    --exclude='__pycache__/' \
    --exclude='*.pyc' \
    --exclude='.git/' \
    --exclude='.vscode/' \
    --exclude='.idea/' \
    --exclude='*.log' \
    --exclude='*.env' \
    --exclude='data/' \
    --exclude='db.sqlite3' \
    --exclude='db.sqlite3.backup.*' \
    ./ ${SSH_CONN}:${REMOTE_DIR}/
if [ $? -ne 0 ]; then
    echo "❌ 檔案複製失敗。"
    exit 1
fi
echo "✅ 程式碼已成功更新到遠端伺服器。"

# 4. 重新建置 Docker 映像
echo -e "\n--- 4. 重新建置 Docker 映像 ---"
ssh ${SSH_CONN} "cd ${REMOTE_DIR} && docker compose -f docker-compose.prod.yml build"
if [ $? -ne 0 ]; then
    echo "❌ Docker 映像建置失敗。"
    exit 1
fi
echo "✅ Docker 映像建置成功。"

# 5. 執行資料庫遷移（如果有新的 migration）
echo -e "\n--- 5. 執行資料庫遷移 ---"
ssh ${SSH_CONN} "cd ${REMOTE_DIR} && docker compose -f docker-compose.prod.yml run --rm web python manage.py migrate"
if [ $? -ne 0 ]; then
    echo "❌ 資料庫遷移失敗。"
    exit 1
fi
echo "✅ 資料庫遷移成功。"

# 5.5. 設置定時任務並檢查是否需要立即執行
# echo -e "\n--- 5.5. 設置 Celery Beat 定時任務 ---"
# ssh ${SSH_CONN} "cd ${REMOTE_DIR} && docker compose -f docker-compose.prod.yml run --rm web python manage.py setup_periodic_tasks --run-if-missed"
# if [ $? -ne 0 ]; then
#     echo "⚠️ 定時任務設置失敗（可能無影響）。"
# else
#     echo "✅ 定時任務設置成功。"
# fi

# 6. 收集靜態檔案
echo -e "\n--- 6. 收集靜態檔案 ---"
ssh ${SSH_CONN} "cd ${REMOTE_DIR} && docker compose -f docker-compose.prod.yml run --rm web python manage.py collectstatic --noinput"
if [ $? -ne 0 ]; then
    echo "⚠️ 靜態檔案收集失敗（可能無影響）。"
else
    echo "✅ 靜態檔案收集成功。"
fi

# 7. 重新啟動服務
echo -e "\n--- 7. 重新啟動所有服務 ---"
ssh ${SSH_CONN} "cd ${REMOTE_DIR} && docker compose -f docker-compose.prod.yml down"
echo "⏸️  服務已停止。"

ssh ${SSH_CONN} "cd ${REMOTE_DIR} && docker compose -f docker-compose.prod.yml up -d"
if [ $? -ne 0 ]; then
    echo "❌ 服務啟動失敗。"
    exit 1
fi
echo "✅ 所有服務已重新啟動。"

# 8. 檢查服務狀態
echo -e "\n--- 8. 檢查服務狀態 ---"
ssh ${SSH_CONN} "cd ${REMOTE_DIR} && docker compose -f docker-compose.prod.yml ps"

# 9. 顯示最近的日誌
echo -e "\n--- 9. 最近的服務日誌 ---"
echo "（按 Ctrl+C 可隨時停止查看日誌）"
sleep 2
ssh ${SSH_CONN} "cd ${REMOTE_DIR} && docker compose -f docker-compose.prod.yml logs --tail=30 web"

echo -e "\n╔═══════════════════════════════════════════════════════════╗"
echo "║                                                           ║"
echo "║          🎉 更新完成！服務已在 ${REMOTE_HOST} 重新啟動！  ║"
echo "║                                                           ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""
echo "📍 網站：http://${REMOTE_HOST}:8000/"
echo "📊 股票列表：http://${REMOTE_HOST}:8000/list/"
echo "🔧 Admin：http://${REMOTE_HOST}:8000/admin/"
echo ""
echo "💡 提示："
echo "   - 查看即時日誌：ssh ${SSH_CONN} 'cd ${REMOTE_DIR} && docker compose -f docker-compose.prod.yml logs -f web'"
echo "   - 查看所有容器狀態：ssh ${SSH_CONN} 'cd ${REMOTE_DIR} && docker compose -f docker-compose.prod.yml ps'"
echo "   - 資料庫備份位置：${REMOTE_DIR}/db.sqlite3.backup.*"
echo ""

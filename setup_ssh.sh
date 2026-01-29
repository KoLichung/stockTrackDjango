#!/bin/bash

# 設定遠端伺服器資訊
REMOTE_USER="root"
REMOTE_HOST="45.76.162.18"
SSH_CONN="${REMOTE_USER}@${REMOTE_HOST}"

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║                                                           ║"
echo "║           🔑 設定 SSH 密鑰認證（免密碼登入）            ║"
echo "║                                                           ║"
echo "╚═══════════════════════════════════════════════════════════╝"

# 檢查本地是否已有 SSH 密鑰
if [ ! -f ~/.ssh/id_rsa.pub ]; then
    echo -e "\n--- 1. 生成 SSH 密鑰 ---"
    echo "正在生成新的 SSH 密鑰..."
    ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa -N ""
    if [ $? -eq 0 ]; then
        echo "✅ SSH 密鑰已生成。"
    else
        echo "❌ SSH 密鑰生成失敗。"
        exit 1
    fi
else
    echo "✅ 本地已有 SSH 密鑰。"
fi

# 複製公鑰到遠端伺服器
echo -e "\n--- 2. 複製公鑰到遠端伺服器 ---"
echo "請輸入遠端伺服器的密碼："
ssh-copy-id -i ~/.ssh/id_rsa.pub ${SSH_CONN}
if [ $? -eq 0 ]; then
    echo "✅ 公鑰已成功複製到遠端伺服器。"
else
    echo "❌ 公鑰複製失敗。"
    exit 1
fi

# 測試連線
echo -e "\n--- 3. 測試 SSH 連線 ---"
ssh -o BatchMode=yes -o ConnectTimeout=5 ${SSH_CONN} "echo '✅ SSH 連線成功！無需密碼！'"
if [ $? -eq 0 ]; then
    echo "✅ SSH 密鑰認證設定成功！"
else
    echo "❌ SSH 連線測試失敗。"
    exit 1
fi

echo -e "\n╔═══════════════════════════════════════════════════════════╗"
echo "║                                                           ║"
echo "║          🎉 設定完成！現在可以免密碼使用：               ║"
echo "║             ./deploy.sh                                   ║"
echo "║             ./update.sh                                   ║"
echo "║                                                           ║"
echo "╚═══════════════════════════════════════════════════════════╝"

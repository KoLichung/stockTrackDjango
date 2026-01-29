# 部署指南 - Vultr Ubuntu 24

## 伺服器資訊
- **IP**: 45.76.162.18
- **系統**: Ubuntu 24.04
- **用戶**: root

## 快速部署（自動化）

### 方法 1：使用自動部署腳本（推薦）

```bash
# 1. 賦予執行權限
chmod +x deploy.sh

# 2. 執行部署腳本
./deploy.sh
```

腳本會自動完成：
- ✅ 檢查 SSH 連線
- ✅ 複製專案檔案到伺服器
- ✅ 安裝 Docker 和 Docker Compose
- ✅ 建置並啟動所有服務
- ✅ 執行資料庫遷移
- ✅ 匯入 CSV 資料
- ✅ 建立管理員帳號

---

## 手動部署（逐步操作）

### 步驟 1：連線到伺服器

```bash
ssh root@45.76.162.18
```

### 步驟 2：安裝 Docker

```bash
# 更新套件列表
apt-get update

# 安裝 Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
rm get-docker.sh

# 安裝 Docker Compose
apt-get install -y docker-compose-plugin

# 啟動 Docker
systemctl start docker
systemctl enable docker

# 驗證安裝
docker --version
docker compose version
```

### 步驟 3：複製專案到伺服器

在本地執行：

```bash
# 複製整個專案
rsync -avz --progress \
    --exclude='venv/' \
    --exclude='__pycache__/' \
    --exclude='*.pyc' \
    --exclude='*.sqlite3' \
    --exclude='.git/' \
    ./ root@45.76.162.18:/root/stockTrackDjango/
```

### 步驟 4：在伺服器上啟動服務

```bash
# SSH 到伺服器
ssh root@45.76.162.18

# 進入專案目錄
cd /root/stockTrackDjango

# 建置 Docker 映像
docker compose build

# 啟動所有服務（背景執行）
docker compose up -d

# 查看服務狀態
docker compose ps

# 查看日誌
docker compose logs -f
```

### 步驟 5：初始化資料庫

```bash
# 執行資料庫遷移
docker compose exec web python manage.py migrate

# 匯入 CSV 資料
docker compose exec web python manage.py import_csv

# 建立管理員帳號
docker compose exec web python manage.py createsuperuser
```

---

## 訪問網站

部署完成後，可以透過以下方式訪問：

- **主頁**: http://45.76.162.18:8000/
- **股票列表**: http://45.76.162.18:8000/list/
- **Django Admin**: http://45.76.162.18:8000/admin/

---

## 服務管理

### 查看服務狀態

```bash
docker compose ps
```

### 查看日誌

```bash
# 所有服務
docker compose logs -f

# 特定服務
docker compose logs -f web
docker compose logs -f celery_worker
docker compose logs -f celery_beat
```

### 重新啟動服務

```bash
# 重啟所有服務
docker compose restart

# 重啟特定服務
docker compose restart web
docker compose restart celery_worker
```

### 停止服務

```bash
# 停止所有服務
docker compose stop

# 停止並移除容器
docker compose down

# 停止並移除容器和資料卷
docker compose down -v
```

### 更新程式碼

```bash
# 在本地
rsync -avz --progress \
    --exclude='venv/' \
    --exclude='*.sqlite3' \
    ./ root@45.76.162.18:/root/stockTrackDjango/

# 在伺服器上
ssh root@45.76.162.18
cd /root/stockTrackDjango
docker compose restart web
```

---

## 定時爬蟲設定

系統已設定為**每天下午 2:00** 自動爬取所有股票資料。

查看 Celery Beat 狀態：

```bash
docker compose logs -f celery_beat
```

手動觸發爬取（在 Django shell 中）：

```bash
docker compose exec web python manage.py shell
```

```python
from stocks.tasks import crawl_all_stocks
crawl_all_stocks.delay()
```

---

## 測試爬蟲

### 測試單一股票

```bash
docker compose exec web python manage.py test_crawler_yahoo 2330
```

### 查看爬取結果

訪問：http://45.76.162.18:8000/admin/stocks/stockdailydata/

---

## 防火牆設定

確保伺服器防火牆允許以下端口：

```bash
# Ubuntu UFW
ufw allow 8000/tcp
ufw allow 22/tcp
ufw enable
ufw status
```

或在 Vultr 控制面板設定防火牆規則：
- 允許 TCP 8000（HTTP）
- 允許 TCP 22（SSH）

---

## 備份與還原

### 備份資料庫

```bash
# 備份 SQLite 資料庫
docker compose exec web python manage.py dumpdata > backup.json

# 複製到本地
scp root@45.76.162.18:/root/stockTrackDjango/backup.json ./
```

### 還原資料庫

```bash
# 複製備份檔案到伺服器
scp backup.json root@45.76.162.18:/root/stockTrackDjango/

# 還原
docker compose exec web python manage.py loaddata backup.json
```

---

## 常見問題

### 1. 無法訪問網站

檢查防火牆設定：
```bash
ufw status
```

檢查服務是否運行：
```bash
docker compose ps
```

### 2. Celery 任務未執行

查看 Celery Worker 日誌：
```bash
docker compose logs -f celery_worker
```

重啟 Celery：
```bash
docker compose restart celery_worker celery_beat
```

### 3. 記憶體不足

查看容器資源使用：
```bash
docker stats
```

重啟服務：
```bash
docker compose restart
```

---

## 監控與維護

### 磁碟空間

```bash
df -h
```

### Docker 清理

```bash
# 清理未使用的映像
docker image prune -a

# 清理未使用的容器
docker container prune

# 清理所有未使用的資源
docker system prune -a
```

---

## 聯絡資訊

如有問題，請查看：
- 日誌：`docker compose logs -f`
- README.md
- QUICK_START.txt

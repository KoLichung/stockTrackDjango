# 部署指南

## Docker 部署（推薦）

### 初次部署

1. **確保已安裝 Docker 和 Docker Compose**
```bash
docker --version
docker-compose --version
```

2. **啟動所有服務**
```bash
docker-compose up -d
```

3. **執行資料庫遷移**
```bash
docker-compose exec web python manage.py migrate
```

4. **匯入 CSV 資料**
```bash
docker-compose exec web python manage.py import_csv
```

5. **建立管理員帳號**
```bash
docker-compose exec web python manage.py createsuperuser
```

6. **訪問系統**
- 首頁: http://localhost:8000
- 管理後台: http://localhost:8000/admin

### 日常操作

**查看服務狀態**
```bash
docker-compose ps
```

**查看日誌**
```bash
# 所有服務
docker-compose logs -f

# 特定服務
docker-compose logs -f web
docker-compose logs -f celery_worker
docker-compose logs -f celery_beat
```

**停止服務**
```bash
docker-compose down
```

**重啟服務**
```bash
docker-compose restart
```

**更新程式碼後重新部署**
```bash
docker-compose down
docker-compose up -d --build
```

---

## 本地開發部署

### 系統需求
- Python 3.11+
- Redis Server

### 安裝步驟

1. **創建虛擬環境**
```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. **安裝依賴**
```bash
pip install -r requirements.txt
```

3. **執行遷移**
```bash
python manage.py migrate
```

4. **匯入資料**
```bash
python manage.py import_csv
```

5. **建立管理員**
```bash
python manage.py createsuperuser
# 或使用預設帳號（僅開發環境）
echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@example.com', 'admin123')" | python manage.py shell
```

6. **啟動 Redis**

macOS (使用 Homebrew):
```bash
brew services start redis
```

Linux:
```bash
sudo systemctl start redis
```

Windows:
下載並啟動 Redis for Windows

7. **啟動 Django（終端 1）**
```bash
python manage.py runserver
```

8. **啟動 Celery Worker（終端 2）**
```bash
celery -A stockTrackProject worker -l info
```

9. **啟動 Celery Beat（終端 3）**
```bash
celery -A stockTrackProject beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

### 快速啟動（僅 Web）

```bash
./start.sh
```

這會啟動 Django 開發服務器，但不包含 Celery 背景任務。

---

## 生產環境部署

### 安全性設定

1. **修改 `settings.py`**
```python
# 關閉 DEBUG
DEBUG = False

# 設定允許的域名
ALLOWED_HOSTS = ['your-domain.com', 'www.your-domain.com']

# 修改 SECRET_KEY
SECRET_KEY = 'your-secure-secret-key-here'

# 使用環境變數
import os
SECRET_KEY = os.environ.get('SECRET_KEY')
```

2. **設定環境變數**
```bash
export SECRET_KEY='your-secure-secret-key'
export DEBUG=False
export ALLOWED_HOSTS='your-domain.com,www.your-domain.com'
```

3. **修改 Redis 連線（如使用外部 Redis）**
```python
# settings.py
CELERY_BROKER_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
```

### 使用 Gunicorn

1. **安裝 Gunicorn**
```bash
pip install gunicorn
```

2. **修改 `docker-compose.yml`**
```yaml
web:
  command: gunicorn stockTrackProject.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

### 設定 Nginx 反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static/ {
        alias /path/to/staticfiles/;
    }
}
```

---

## 資料備份

### 備份資料庫

**Docker 環境**
```bash
docker-compose exec web python manage.py dumpdata > backup.json
```

**本地環境**
```bash
python manage.py dumpdata > backup.json
```

### 恢復資料庫

```bash
python manage.py loaddata backup.json
```

### 備份 SQLite 檔案

```bash
cp db.sqlite3 db.sqlite3.backup
```

---

## 疑難排解

### Celery 無法連接 Redis

**檢查 Redis 狀態**
```bash
redis-cli ping
# 應該回應 PONG
```

**修改連線設定**
```python
# settings.py
CELERY_BROKER_URL = 'redis://localhost:6379/0'  # 本地
# 或
CELERY_BROKER_URL = 'redis://redis:6379/0'  # Docker
```

### 爬蟲無法取得資料

1. 檢查網路連線
2. 確認 User-Agent 是否正常
3. 檢視 Celery worker 日誌
4. 手動測試爬蟲:
```python
python manage.py shell
from stocks.crawler import GoodInfoCrawler
crawler = GoodInfoCrawler()
data = crawler.crawl_stock('2330')
print(data)
```

### Docker 容器無法啟動

```bash
# 查看詳細錯誤
docker-compose logs

# 清理並重建
docker-compose down -v
docker-compose up -d --build
```

---

## 監控與維護

### 定期檢查任務執行狀態

進入 Django Admin > Django Celery Beat > Periodic tasks
查看排程任務的執行歷史與狀態。

### 檢查爬取成功率

進入 Django Admin > Stocks > Stock daily datas
篩選 `crawl_status` 查看成功/失敗比例。

### 清理舊資料

```python
# Django shell
from stocks.models import StockDailyData
from datetime import timedelta
from django.utils import timezone

# 刪除 90 天前的資料
old_date = timezone.now() - timedelta(days=90)
StockDailyData.objects.filter(date__lt=old_date).delete()
```

---

## 效能優化

### 資料庫優化

如資料量大，建議改用 PostgreSQL:

1. 安裝 psycopg2
```bash
pip install psycopg2-binary
```

2. 修改 `settings.py`
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'stocktrack',
        'USER': 'postgres',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Celery Worker 數量

根據 CPU 核心數調整:
```bash
celery -A stockTrackProject worker -l info --concurrency=4
```

---

## 更新紀錄

- 2026-01-29: 初始版本
  - 完成基本功能開發
  - 支援 Docker 部署
  - 實作自動排程爬蟲

# 測試指南

## 測試爬蟲功能

有兩種方式測試爬蟲：

### 方法 1: 簡單測試（推薦，無需 Redis）

直接執行命令，不需要啟動 Redis 或 Celery：

```bash
# 測試台積電（預設）
python manage.py test_crawler

# 測試其他股票
python manage.py test_crawler 2330
python manage.py test_crawler 3130

# 或使用腳本
./test_crawler_simple.sh 2330
```

### 方法 2: 使用 Celery（需要 Redis）

這個方法會使用實際的 Celery 任務系統。

**步驟 1: 啟動 Redis**

macOS (使用 Homebrew):
```bash
brew install redis
brew services start redis
```

或手動啟動：
```bash
redis-server
```

**步驟 2: 啟動 Celery Worker（另開終端）**
```bash
cd /Users/kolichung/djangoProjects/stockTrackDjango
source venv/bin/activate
celery -A stockTrackProject worker -l info
```

**步驟 3: 執行測試**
```bash
python manage.py shell

# 在 shell 中執行
from stocks.tasks import test_crawl_single_stock
test_crawl_single_stock.delay('2330')
```

---

## 查看測試結果

### 方法 1: 網頁查看

1. 啟動 Django 服務器：
```bash
./start.sh
```

2. 訪問管理後台：
   - http://localhost:8000/admin
   - 帳號：admin
   - 密碼：admin123

3. 查看 "Stock daily datas" 看爬取結果

### 方法 2: 命令行查看

```bash
python manage.py shell

# 查看最新爬取的資料
from stocks.models import StockDailyData
latest = StockDailyData.objects.order_by('-created_at')[:5]
for data in latest:
    print(f"{data.stock.stock_code} {data.stock.stock_name} - {data.closing_price} ({data.date})")
```

---

## 常見問題

### Q: Redis 連接錯誤
```
redis.exceptions.ConnectionError: Error 8 connecting to redis
```

**解決方法**：
- 使用方法 1（`python manage.py test_crawler`）不需要 Redis
- 或啟動 Redis：`brew services start redis`

### Q: 爬蟲無法取得資料

**可能原因**：
1. 網路連線問題
2. GoodInfo 網站結構改變
3. 被網站封鎖（頻率太高）

**解決方法**：
1. 檢查網路連線
2. 查看錯誤訊息
3. 調整爬蟲邏輯（`stocks/crawler.py`）

### Q: 股票列表沒有顯示股價

這是正常的！股價需要執行爬蟲後才會有資料：

```bash
# 測試單一股票
python manage.py test_crawler 2330

# 刷新網頁查看
```

---

## 自動化測試

### 測試爬取前 10 家公司

```bash
python manage.py shell

from stocks.models import Stock
from stocks.crawler import crawl_and_save_stock
import time

# 取得前 10 家
stocks = Stock.objects.all()[:10]

for stock in stocks:
    print(f"爬取: {stock.stock_code} {stock.stock_name}")
    success, message = crawl_and_save_stock(stock.stock_code)
    print(f"  結果: {message}")
    time.sleep(20)  # 等待 20 秒避免被封鎖
```

---

## 定時任務測試

確認 Celery Beat 排程是否正常：

```bash
# 啟動 Celery Beat（需先啟動 Redis 和 Worker）
celery -A stockTrackProject beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

查看排程：
- 進入 Admin: http://localhost:8000/admin
- Django Celery Beat > Periodic tasks
- 確認 "crawl-all-stocks-daily" 任務存在且啟用

---

## 效能測試

估算全部爬取時間：

```
802 家公司 × 20 秒/家 = 16,040 秒 ≈ 4.5 小時
```

建議：
- 從下午 2:00 開始
- 約晚上 6:30 完成
- 避免重複執行

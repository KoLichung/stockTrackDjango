# 股票追蹤系統 (Stock Tracking System)

一個專為單一使用者設計的股票追蹤與資料爬取系統，整合 Django、Celery 與 GoodInfo 網站爬蟲。

## 功能特色

✅ **CSV 資料匯入**
- 從 3 個 CSV 檔案匯入股票資料
- 自動去重（優先順序：competence > not-competence > opportunity）
- 保留完整的數字與文字敘述

✅ **自動爬取股價資訊**（使用 Yahoo Finance）
- 每天下午 2:00 自動開始爬取
- 每 3 秒爬取一家公司（穩定可靠、資料完整）
- 爬取欄位：**股價、本益比、每股淨值、股本、市值**（完整資料！）
- 支援上市 (.TW) 和上櫃 (.TWO) 股票
- 測試命令：`python manage.py test_crawler_yahoo 2330`

✅ **網頁介面**
- 首頁：統計資訊與最近更新
- 股票清單：搜尋、篩選、分頁顯示
- 股票詳情：完整資訊與歷史數據

✅ **管理後台**
- Django Admin 完整管理功能
- 可手動編輯股票資料
- 查看爬取紀錄

## 技術架構

- **後端框架**: Django 5.1.5
- **任務排程**: Celery + Redis
- **網頁爬蟲**: BeautifulSoup4 + Requests
- **資料庫**: SQLite3
- **容器化**: Docker + Docker Compose

## 快速開始

### 方法 1: 使用 Docker（推薦）

1. **啟動所有服務**
```bash
docker-compose up -d
```

2. **執行資料庫遷移**
```bash
docker-compose exec web python manage.py migrate
```

3. **匯入 CSV 資料**
```bash
docker-compose exec web python manage.py import_csv
```

4. **建立管理員帳號**
```bash
docker-compose exec web python manage.py createsuperuser
```

5. **訪問系統**
- 網站首頁: http://localhost:8000
- 管理後台: http://localhost:8000/admin

### 方法 2: 本地開發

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
```

6. **啟動 Redis（需另開終端）**
```bash
redis-server
```

7. **啟動 Django**
```bash
python manage.py runserver
```

8. **啟動 Celery Worker（需另開終端）**
```bash
celery -A stockTrackProject worker -l info
```

9. **啟動 Celery Beat（需另開終端）**
```bash
celery -A stockTrackProject beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

## 管理命令

### 匯入 CSV 資料
```bash
python manage.py import_csv
```

### 測試爬取單一股票

#### 方法 1：使用管理命令（推薦，無需 Redis）
```bash
# 測試台積電（使用 Yahoo Finance，資料完整！）
python manage.py test_crawler_yahoo 2330

# 測試鴻海
python manage.py test_crawler_yahoo 2317

# 測試聯發科
python manage.py test_crawler_yahoo 2454
```

#### 方法 2：使用 Celery 任務（需要 Redis）
```python
# 在 Django shell 中執行
python manage.py shell

from stocks.tasks import test_crawl_single_stock
result = test_crawl_single_stock.delay('2330')  # 台積電
```

**可取得資料**（Yahoo Finance）：
- ✅ 股價（即時）
- ✅ 本益比 (PER)
- ✅ 每股淨值（元）
- ✅ 股本（億）
- ✅ 市值（億）

**支援市場**：
- ✅ 上市股票 (.TW)
- ✅ 上櫃股票 (.TWO)

### 手動觸發全部爬取
```python
from stocks.tasks import crawl_all_stocks
result = crawl_all_stocks.delay()
```

## Docker 服務說明

- **web**: Django 網站服務 (port 8000)
- **redis**: Redis 訊息代理 (port 6379)
- **celery_worker**: Celery 工作處理器
- **celery_beat**: Celery 定時任務排程器

### Docker 常用命令

```bash
# 啟動所有服務
docker-compose up -d

# 查看服務狀態
docker-compose ps

# 查看日誌
docker-compose logs -f

# 停止所有服務
docker-compose down

# 重建並啟動
docker-compose up -d --build
```

## 資料庫結構

### Stock（股票基本資料）
- 股票代碼、公司名稱
- DCF 估值、評估日期
- 企業基本面、管理團隊評價
- 財務健全度、股權集中度
- 盈餘分配方式、備註

### StockDailyData（每日股價數據）
- 日期、股價（成交價）
- PBR（股價淨值比）
- PER（本益比）
- 資本額、市值
- 爬取狀態、錯誤訊息

## 爬蟲排程

預設排程：**每天下午 14:00** 開始執行

- 自動爬取所有股票
- 每 20 秒爬一家公司
- 約需時間：802 家 × 20 秒 ≈ 4.5 小時

## 注意事項

⚠️ **爬蟲注意事項**
1. GoodInfo 會封鎖頻繁請求的 IP
2. 請勿手動密集爬取
3. 爬蟲邏輯可能需要根據網站結構調整

⚠️ **資料備份**
- SQLite 資料庫位於 `db.sqlite3`
- 建議定期備份

## 專案結構

```
stockTrackDjango/
├── data/                          # CSV 原始資料
├── stocks/                        # Django App
│   ├── models.py                  # 資料模型
│   ├── views.py                   # 視圖邏輯
│   ├── admin.py                   # 管理後台
│   ├── crawler.py                 # 爬蟲邏輯
│   ├── tasks.py                   # Celery 任務
│   ├── templates/                 # 網頁模板
│   └── management/commands/       # 管理命令
├── stockTrackProject/             # Django 專案設定
│   ├── settings.py                # 設定檔
│   ├── celery.py                  # Celery 配置
│   └── urls.py                    # URL 路由
├── requirements.txt               # Python 依賴
├── Dockerfile                     # Docker 映像
├── docker-compose.yml             # Docker Compose 配置
└── README.md                      # 本文件
```

## 開發建議

### 調整爬蟲邏輯
如果 GoodInfo 網站結構改變，請修改 `stocks/crawler.py` 中的 `_extract_data()` 方法。

### 修改排程時間
在 `stockTrackProject/settings.py` 中修改 `CELERY_BEAT_SCHEDULE`：

```python
CELERY_BEAT_SCHEDULE = {
    'crawl-all-stocks-daily': {
        'task': 'stocks.tasks.crawl_all_stocks',
        'schedule': crontab(hour=14, minute=0),  # 修改此處
    },
}
```

## 疑難排解

### 爬蟲無法取得資料
1. 使用 Yahoo Finance 爬蟲（推薦，資料最完整）：
   ```bash
   python manage.py test_crawler_yahoo 2330
   ```
2. 檢查網路連線
3. 確認股票代碼是否存在於資料庫中
4. 檢視詳細日誌（已包含診斷資訊）
5. 參考 `YAHOO_CRAWLER_SUCCESS.txt` 查看使用說明

**資料來源比較**：
- ✅ **Yahoo Finance**：股價、本益比、每股淨值、股本、市值（最完整！）
- ❌ 其他來源：已移除（資料不完整或有反爬蟲限制）

### Docker 服務無法啟動
```bash
# 清理並重建
docker-compose down -v
docker-compose up -d --build
```

### 資料庫錯誤
```bash
# 重置資料庫
rm db.sqlite3
python manage.py migrate
python manage.py import_csv
```

## 相關文檔

### 爬蟲相關（重要！）
- **[YAHOO_CRAWLER_SUCCESS.txt](./YAHOO_CRAWLER_SUCCESS.txt)** - ⭐ Yahoo Finance 爬蟲成功報告（最新！）
- **[CRAWLER_SUMMARY.txt](./CRAWLER_SUMMARY.txt)** - 早期爬蟲測試結果摘要
- **[CRAWLER_STATUS.md](./CRAWLER_STATUS.md)** - 爬蟲詳細狀態報告
- **[CRAWLER_GUIDE.md](./CRAWLER_GUIDE.md)** - 爬蟲使用指南

### 其他文檔
- **[TESTING.md](./TESTING.md)** - 完整測試說明
- **[DEPLOYMENT.md](./DEPLOYMENT.md)** - 部署指南
- **[projectPlan.md](./projectPlan.md)** - 專案計畫

## 授權

本專案僅供個人學習與研究使用。

## 聯絡資訊

如有問題請聯繫專案開發者。

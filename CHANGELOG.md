# 更新日誌

## 2026-01-29 - 系統優化更新

### 修正問題

1. **Python 3.14 兼容性問題**
   - 升級 Django 從 5.1.5 到 5.2.10
   - 升級 django-celery-beat 從 2.7.0 到 2.8.1
   - 解決 Admin 頁面的 `'super' object has no attribute 'dicts'` 錯誤

2. **資料清理**
   - 修正 414 筆資料：將 evaluation_date 欄位中的 $ 符號數據移至 dcf_valuation
   - 執行命令：`python manage.py clean_data`

### 功能更新

1. **首頁改版**
   - 首頁 (`/`) 直接顯示股票清單頁面
   - 原有的 index 頁面不再使用

2. **股票清單增強**
   - 新增欄位：
     - **股價**：顯示最新爬取的成交價
     - **價差**：股價 - DCF估值（紅色為正值，綠色為負值）
     - **市值**：顯示最新的市值數據（億元）
   - 每頁顯示從 50 筆增加到 **150 筆**
   - 類別標籤簡化：「競爭力」、「非核心」、「機會」

3. **排序功能**
   - 所有數值欄位可點擊排序（升序/降序）
   - 支援排序的欄位：
     - 股票代碼
     - 公司名稱
     - DCF估值
     - 股價
     - 價差
     - 市值

4. **篩選功能**
   - 可按類別篩選（有競爭力/非核心競爭力/機會股）
   - 關鍵字搜尋（股票代碼或公司名稱）
   - 篩選和排序可同時使用

### 資料統計

- 總股票數：802 家
- 有 DCF 估值：795 筆
- 有評估日期：27 筆

### 技術更新

- Django: 5.1.5 → 5.2.10
- django-celery-beat: 2.7.0 → 2.8.1
- 新增管理命令：`clean_data`

### 使用方法

```bash
# 快速啟動
./start.sh

# 或使用 Docker
docker-compose up -d

# 訪問系統
http://localhost:8000

# 管理後台
http://localhost:8000/admin
帳號: admin
密碼: admin123
```

### 注意事項

⚠️ 股價、價差、市值欄位需要爬蟲執行後才會有數據
- 手動觸發爬蟲測試：
  ```python
  python manage.py shell
  from stocks.tasks import test_crawl_single_stock
  test_crawl_single_stock.delay('2330')  # 測試台積電
  ```

- 自動排程：每天下午 14:00 開始執行

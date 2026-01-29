# 股票追蹤系統專案計劃

## 專案概述
- **目的**：為單一使用者建立股票追蹤管理網站
- **使用者數量**：1 人

---

## 資料處理需求

### 現有資料
- **位置**：`data/` 目錄
- **檔案**：3 個 CSV 檔案
  - Taiwan Stocks - competence.csv
  - Taiwan Stocks - not-competence.csv
  - Taiwan Stocks - opportunity.csv
  
### 資料處理規則
- 保留所有數字內容與文字敘述
- 三個檔案中公司有重複，**去重後僅保留一筆**
- 轉換並儲存至 **SQLite3** 資料庫

---

## 網路爬蟲功能

### 目標網站
- **GoodInfo 台灣股市資訊網**
- 範例：`https://goodinfo.tw/tw/StockDetail.asp?STOCK_ID=3130`

### 爬取欄位
1. 股價（成交價）
2. PBR（股價淨值比）
3. PER（本益比）
4. 資本額
5. 市值

### 爬蟲策略（避免 IP 封鎖）
- **技術方案**：使用 Celery Worker 進行任務排程
- **速率限制**：
  - 每 20 秒爬取 1 家公司
  - 每分鐘 3 家公司
  - 每小時 180 家公司
- **執行頻率**：每天爬取一次所有公司
- **開始時間**：每天下午 2:00 PM

---

## 技術架構

### 容器化部署
- **前端網站**：Docker 容器
- **背景服務**：Docker 容器（Celery Worker）

### 資料庫
- SQLite3

---

## 實作待辦

- [ ] 設計資料庫 Schema
- [ ] 實作 CSV 資料匯入與去重邏輯
- [ ] 開發 GoodInfo 爬蟲
- [ ] 設定 Celery 任務排程（每天 14:00 開始）
- [ ] 建立 Django 網站介面
- [ ] 撰寫 Dockerfile 與 docker-compose.yml
- [ ] 測試與部署
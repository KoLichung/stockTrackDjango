# 爬蟲調試指南

## 現在再次測試

更新後的爬蟲會顯示詳細的執行過程：

```bash
./test_crawler_simple.sh 2330
```

## 查看詳細輸出

現在會顯示：

1. **HTTP 請求資訊**
   - 目標 URL
   - User-Agent
   - HTTP 狀態碼
   - 回應大小

2. **HTML 解析結果**
   - 網頁標題
   - 找到的元素數量

3. **資料提取過程**
   - 每個欄位的搜尋結果
   - 找到的文字內容
   - 提取的數值

4. **調試 HTML 檔案**
   - 自動保存到 `/tmp/goodinfo_XXXX_debug.html`
   - 可以用瀏覽器打開檢查

## 常見問題診斷

### 1. 找到 0 個相關元素

**可能原因**：
- 網站結構改變
- 需要 JavaScript 渲染（GoodInfo 可能需要）
- 被網站封鎖

**解決方法**：
```bash
# 檢查保存的 HTML
open /tmp/goodinfo_2330_debug.html

# 搜尋關鍵字確認內容
grep -i "成交價" /tmp/goodinfo_2330_debug.html
grep -i "市值" /tmp/goodinfo_2330_debug.html
```

### 2. HTTP 狀態碼錯誤

**403 Forbidden**：
- User-Agent 被封鎖
- IP 被封鎖
- 需要 Cookie

**解決方法**：
1. 嘗試不同的 User-Agent
2. 增加延遲時間
3. 使用 Selenium 模擬瀏覽器

### 3. 網頁需要 JavaScript

GoodInfo 可能需要 JavaScript 渲染。

**確認方法**：
```bash
# 檢查 HTML 是否包含實際內容
open /tmp/goodinfo_2330_debug.html
# 如果只看到少量 JavaScript 代碼，就需要使用 Selenium
```

**解決方法**：需要改用 Selenium + Chrome Driver

## 修改爬蟲邏輯

如果需要修改爬蟲，編輯這個檔案：
```
stocks/crawler.py
```

### 修改搜尋關鍵字

例如，如果 GoodInfo 使用「收盤價」而不是「成交價」：

```python
# 找到這行
price_elements = soup.find_all(text=re.compile(r'成交|股價|收盤'))

# 改為
price_elements = soup.find_all(text=re.compile(r'收盤價|現價'))
```

### 修改提取邏輯

如果資料在不同的 HTML 結構中：

```python
# 原本的邏輯
if parent and parent.next_sibling:
    price_text = parent.next_sibling.get_text(strip=True)

# 可能需要改為
if parent:
    # 尋找特定的 class 或 id
    price_elem = parent.find_next('td', class_='price')
    if price_elem:
        price_text = price_elem.get_text(strip=True)
```

## 使用 Selenium（進階）

如果 GoodInfo 需要 JavaScript，需要安裝 Selenium：

```bash
pip install selenium webdriver-manager
```

修改 `crawler.py`：

```python
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By

def crawl_with_selenium(stock_code):
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    
    try:
        url = f'https://goodinfo.tw/tw/StockDetail.asp?STOCK_ID={stock_code}'
        driver.get(url)
        
        # 等待頁面載入
        import time
        time.sleep(3)
        
        # 提取資料
        price_elem = driver.find_element(By.XPATH, "//td[contains(text(), '成交價')]")
        # ... 繼續提取
        
    finally:
        driver.quit()
```

## 測試其他網站

如果 GoodInfo 太難爬，可以考慮其他來源：

1. **台灣證券交易所** - https://www.twse.com.tw
2. **Yahoo Finance** - https://tw.stock.yahoo.com
3. **證券櫃檯買賣中心** - https://www.tpex.org.tw

## 快速測試流程

```bash
# 1. 執行測試
./test_crawler_simple.sh 2330

# 2. 查看 HTML
open /tmp/goodinfo_2330_debug.html

# 3. 搜尋關鍵內容
grep -i "台積電" /tmp/goodinfo_2330_debug.html
grep -i "stock" /tmp/goodinfo_2330_debug.html

# 4. 如果有內容，檢查結構
# 在瀏覽器中開啟 HTML，查看元素結構

# 5. 修改 stocks/crawler.py

# 6. 重新測試
./test_crawler_simple.sh 2330
```

## 聯絡與支援

如果需要進一步協助：

1. 提供測試輸出的完整 log
2. 分享保存的 HTML 檔案內容片段
3. 說明預期取得的資料格式

"""
Yahoo Finance 台灣股市爬蟲
"""
import requests
import logging
from decimal import Decimal, InvalidOperation
from bs4 import BeautifulSoup
import re

logger = logging.getLogger(__name__)


class YahooFinanceCrawler:
    """Yahoo Finance 台灣股市爬蟲"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7',
        })
    
    def crawl_stock(self, stock_code, market='TW'):
        """
        爬取股票資訊
        
        Args:
            stock_code: 股票代碼
            market: 市場類別 ('TW' 上市, 'TWO' 上櫃)
        
        Returns:
            dict: {
                'closing_price': Decimal,  # 股價
                'per': Decimal,            # 本益比
                'capital': Decimal,        # 股本(億)
                'market_cap': Decimal,     # 市值(億)
                'book_value_per_share': Decimal,  # 每股淨值
            }
        """
        try:
            # 嘗試上市股票 (.TW)
            url = f'https://tw.stock.yahoo.com/quote/{stock_code}.{market}/profile'
            
            print(f"\n{'='*60}")
            print(f"使用 Yahoo Finance 爬取: {stock_code}")
            print(f"URL: {url}")
            print(f"{'='*60}\n")
            
            # 發送請求
            print("1. 發送 HTTP 請求...")
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            print(f"   ✓ HTTP 狀態碼: {response.status_code}")
            print(f"   ✓ 回應大小: {len(response.content)} bytes")
            
            # 解析 HTML
            print("\n2. 解析 HTML...")
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 取得股票名稱確認
            title = soup.find('title')
            if title:
                print(f"   ✓ 網頁標題: {title.get_text(strip=True)[:50]}")
            
            # 提取資料
            print("\n3. 提取資料...")
            data = self._extract_data(soup, stock_code)
            
            if data and any(data.values()):
                print(f"\n✓ 成功取得資料")
                return data
            else:
                print(f"\n✗ 未取得任何資料")
                return None
                
        except Exception as e:
            print(f"\n✗ 錯誤: {e}")
            logger.error(f"爬取 {stock_code} 時發生錯誤: {e}", exc_info=True)
            return None
    
    def _extract_data(self, soup, stock_code):
        """從 HTML 中提取股票資料"""
        data = {
            'closing_price': None,
            'per': None,
            'pbr': None,
            'capital': None,
            'market_cap': None,
            'book_value_per_share': None,
        }
        
        try:
            # 方法 1: 從頁面主要區域提取股價和本益比
            print("\n   查找股價...")
            # 股價通常在 class 包含 price 的 span 或 div 中
            price_candidates = soup.find_all(['span', 'div'], class_=re.compile(r'(price|Fz\(32px\)|Fw\(b\))'))
            for elem in price_candidates:
                text = elem.get_text(strip=True)
                # 移除逗號並嘗試轉換為數字
                text_clean = text.replace(',', '').replace('$', '')
                try:
                    price = Decimal(text_clean)
                    if 10 < price < 10000:  # 合理的股價範圍
                        data['closing_price'] = price
                        print(f"   ✓ 股價: {price}")
                        break
                except (ValueError, InvalidOperation):
                    continue
            
            # 從股價區域附近查找本益比
            print("\n   查找本益比（從頁面頂部）...")
            # 本益比通常在股價附近，格式類似「29.74 (183.46)本益比 (同業平均)」
            main_content = soup.find('body')
            if main_content:
                text = main_content.get_text()
                # 查找「本益比」關鍵字附近的數字
                per_pattern = r'([\d\.]+)\s*(?:\([\d\.]+\))?\s*本益比'
                match = re.search(per_pattern, text)
                if match:
                    try:
                        per_value = Decimal(match.group(1))
                        if 0 < per_value < 1000:
                            data['per'] = per_value
                            print(f"   ✓ 本益比 (PER): {per_value}")
                    except (ValueError, InvalidOperation):
                        pass
            
            # 從頁面查找每股淨值
            print("\n   查找每股淨值...")
            full_text = soup.get_text()
            # 格式：「每股淨值 92.96 元」
            book_value_pattern = r'每股淨值\s*([\d,\.]+)\s*元'
            match = re.search(book_value_pattern, full_text)
            if match:
                try:
                    book_value = Decimal(match.group(1).replace(',', ''))
                    if 0 < book_value < 10000:  # 合理範圍
                        data['book_value_per_share'] = book_value
                        print(f"   ✓ 每股淨值: {book_value} 元")
                except (ValueError, InvalidOperation):
                    pass
            
            # 方法 2: 從整個頁面文本提取市值
            if not data['market_cap']:
                print("\n   查找市值（從整個頁面）...")
                full_text = soup.get_text()
                # 精確匹配「市值 (百萬)」或「市值(百萬)」後面的數字
                # 格式：市值 (百萬)47,197,193.68
                market_cap_pattern = r'市值\s*\(?\s*百萬\s*\)?\s*([\d,\.]+)'
                match = re.search(market_cap_pattern, full_text)
                if match:
                    try:
                        market_cap_million = Decimal(match.group(1).replace(',', ''))
                        # 百萬轉億：除以 100
                        market_cap_billion = market_cap_million / Decimal('100')
                        data['market_cap'] = market_cap_billion
                        print(f"   ✓ 市值: {market_cap_billion:.2f} 億（來源：{market_cap_million:.2f} 百萬）")
                    except (ValueError, InvalidOperation):
                        pass
            
            # 方法 3: 從表格中提取股本
            if not data['capital']:
                print("\n   查找股本...")
                full_text = soup.get_text()
                # 精確匹配「股本」後面的大數字
                stock_pattern = r'股本([\d,]+)'
                match = re.search(stock_pattern, full_text)
                if match:
                    try:
                        capital_num = Decimal(match.group(1).replace(',', ''))
                        if capital_num > 1000000:  # 股本通常很大
                            # 轉換為億：股本 / 10 / 100000000
                            capital_billion = capital_num / Decimal('10') / Decimal('100000000')
                            data['capital'] = capital_billion
                            print(f"   ✓ 股本: {capital_billion:.2f} 億")
                    except (ValueError, InvalidOperation):
                        pass
            
            # 如果還沒找到股價，從更廣的範圍查找
            if not data['closing_price']:
                print("\n   使用備用方法查找股價...")
                # 尋找所有可能包含股價的大數字
                all_text = soup.get_text()
                # 查找獨立的數字（前後有空格或標點）
                price_pattern = r'(?:^|\s)(\d{1,4}(?:,\d{3})*(?:\.\d{2})?)(?:\s|$)'
                matches = re.findall(price_pattern, all_text)
                for match in matches:
                    try:
                        price = Decimal(match.replace(',', ''))
                        if 10 < price < 10000:
                            data['closing_price'] = price
                            print(f"   ✓ 股價（備用方法）: {price}")
                            break
                    except (ValueError, InvalidOperation):
                        continue
            
            return data
            
        except Exception as e:
            logger.error(f"提取資料時發生錯誤: {e}", exc_info=True)
            return data
    
    def close(self):
        """關閉 session"""
        self.session.close()


def crawl_and_save_stock_yahoo(stock_code):
    """
    使用 Yahoo Finance 爬取並儲存股票資料
    
    Returns:
        tuple: (success: bool, message: str)
    """
    from stocks.models import Stock, StockDailyData
    from datetime import date
    
    try:
        # 檢查股票是否存在
        try:
            stock = Stock.objects.get(stock_code=stock_code)
        except Stock.DoesNotExist:
            return False, f"股票 {stock_code} 不存在於資料庫中"
        
        # 爬取資料（先嘗試上市 .TW，失敗則嘗試上櫃 .TWO）
        crawler = YahooFinanceCrawler()
        data = crawler.crawl_stock(stock_code, market='TW')
        
        # 如果上市沒有資料，嘗試上櫃
        if not data or not any(data.values()):
            print("\n   上市股票未找到，嘗試上櫃股票...")
            data = crawler.crawl_stock(stock_code, market='TWO')
        
        crawler.close()
        
        if not data or not any(data.values()):
            StockDailyData.objects.update_or_create(
                stock=stock,
                date=date.today(),
                defaults={
                    'crawl_status': 'failed',
                    'error_message': '無法爬取資料（Yahoo Finance）'
                }
            )
            return False, f"無法從 Yahoo Finance 爬取股票 {stock_code} 的資料"
        
        # 儲存資料
        daily_data, created = StockDailyData.objects.update_or_create(
            stock=stock,
            date=date.today(),
            defaults={
                'closing_price': data.get('closing_price'),
                'pbr': data.get('pbr'),
                'per': data.get('per'),
                'capital': data.get('capital'),
                'market_cap': data.get('market_cap'),
                'book_value_per_share': data.get('book_value_per_share'),
                'crawl_status': 'success',
                'error_message': None
            }
        )
        
        action = "新增" if created else "更新"
        
        # 顯示摘要
        print("\n" + "="*60)
        print("資料儲存摘要:")
        print("="*60)
        print(f"股票代碼: {stock_code}")
        print(f"公司名稱: {stock.stock_name}")
        print(f"股價: {data.get('closing_price', 'N/A')}")
        print(f"本益比: {data.get('per', 'N/A')}")
        print(f"每股淨值: {data.get('book_value_per_share', 'N/A')} 元" if data.get('book_value_per_share') else "每股淨值: N/A")
        print(f"股本: {data.get('capital', 'N/A')} 億" if data.get('capital') else "股本: N/A")
        print(f"市值: {data.get('market_cap', 'N/A')} 億" if data.get('market_cap') else "市值: N/A")
        print(f"動作: {action}")
        print("="*60)
        
        return True, f"{action}股票 {stock_code} 的資料成功（使用 Yahoo Finance）"
        
    except Exception as e:
        logger.error(f"處理股票 {stock_code} 時發生錯誤: {e}", exc_info=True)
        return False, f"處理股票 {stock_code} 時發生錯誤: {str(e)}"

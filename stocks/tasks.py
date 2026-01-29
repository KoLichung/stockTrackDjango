"""
Celery 任務
"""
import logging
import time
from celery import shared_task
from .models import Stock
from .yahoo_crawler import crawl_and_save_stock_yahoo

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def crawl_stock_task(self, stock_code):
    """
    爬取單一股票的任務（使用 Yahoo Finance）
    
    Args:
        stock_code: 股票代碼
    """
    try:
        success, message = crawl_and_save_stock_yahoo(stock_code)
        if success:
            logger.info(message)
        else:
            logger.warning(message)
        return {'stock_code': stock_code, 'success': success, 'message': message}
    except Exception as e:
        logger.error(f"任務執行失敗: {stock_code} - {e}")
        # 重試
        raise self.retry(exc=e, countdown=60)


@shared_task
def crawl_all_stocks():
    """
    爬取所有股票的主任務（使用 Yahoo Finance）
    
    這個任務會：
    1. 取得所有股票清單
    2. 每 3 秒爬取一家公司（避免請求過快）
    3. 記錄爬取進度
    """
    logger.info("開始執行每日股票爬取任務（使用 Yahoo Finance）")
    
    # 取得所有股票
    stocks = Stock.objects.all().order_by('stock_code')
    total_count = stocks.count()
    
    logger.info(f"共有 {total_count} 家公司待爬取")
    
    success_count = 0
    failed_count = 0
    
    for index, stock in enumerate(stocks, 1):
        logger.info(f"[{index}/{total_count}] 正在爬取: {stock.stock_code} {stock.stock_name}")
        
        try:
            # 執行爬取（使用 Yahoo Finance）
            success, message = crawl_and_save_stock_yahoo(stock.stock_code)
            
            if success:
                success_count += 1
                logger.info(f"✓ {message}")
            else:
                failed_count += 1
                logger.warning(f"✗ {message}")
            
            # 等待 3 秒再爬下一家（避免請求過快）
            if index < total_count:  # 最後一家不用等待
                logger.debug(f"等待 3 秒...")
                time.sleep(3)
                
        except Exception as e:
            failed_count += 1
            logger.error(f"爬取 {stock.stock_code} 時發生錯誤: {e}", exc_info=True)
            # 發生錯誤也要等待，避免短時間內大量請求
            if index < total_count:
                time.sleep(3)
    
    # 任務完成
    logger.info(f"每日股票爬取任務完成！")
    logger.info(f"  成功: {success_count} 家")
    logger.info(f"  失敗: {failed_count} 家")
    logger.info(f"  總計: {total_count} 家")
    
    return {
        'total': total_count,
        'success': success_count,
        'failed': failed_count,
    }


@shared_task
def test_crawl_single_stock(stock_code='2330'):
    """
    測試任務：爬取單一股票（預設台積電，使用 Yahoo Finance）
    """
    logger.info(f"測試爬取股票: {stock_code}")
    success, message = crawl_and_save_stock_yahoo(stock_code)
    logger.info(f"結果: {message}")
    return {'stock_code': stock_code, 'success': success, 'message': message}

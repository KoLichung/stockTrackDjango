from django.core.management.base import BaseCommand
from stocks.yahoo_crawler import crawl_and_save_stock_yahoo


class Command(BaseCommand):
    help = '測試 Yahoo Finance 爬蟲'

    def add_arguments(self, parser):
        parser.add_argument(
            'stock_code',
            type=str,
            nargs='?',
            default='2330',
            help='股票代碼（預設：2330 台積電）'
        )

    def handle(self, *args, **options):
        stock_code = options['stock_code']
        
        self.stdout.write(self.style.SUCCESS(f'使用 Yahoo Finance 測試爬取股票: {stock_code}'))
        self.stdout.write('=' * 50)
        
        success, message = crawl_and_save_stock_yahoo(stock_code)
        
        self.stdout.write('')
        if success:
            self.stdout.write(self.style.SUCCESS(f'✓ {message}'))
        else:
            self.stdout.write(self.style.ERROR(f'✗ {message}'))
        
        self.stdout.write('=' * 50)
        self.stdout.write('\n提示：')
        self.stdout.write('  - 查看爬取結果: http://localhost:8000/admin/stocks/stockdailydata/')
        self.stdout.write(f'  - 查看股票詳情: http://localhost:8000/detail/{stock_code}/')
        self.stdout.write('\n註：Yahoo Finance 提供完整的股價、本益比、股本、市值資料')

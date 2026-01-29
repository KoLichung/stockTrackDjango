import re
from django.core.management.base import BaseCommand
from stocks.models import Stock


class Command(BaseCommand):
    help = '清理資料：將帶 $ 符號的 DCF 估值數據修正'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('開始清理資料...'))
        
        # 找出所有 evaluation_date 包含 $ 的記錄
        stocks_with_price_in_date = Stock.objects.filter(evaluation_date__icontains='$')
        count = stocks_with_price_in_date.count()
        
        self.stdout.write(f'找到 {count} 筆需要修正的資料')
        
        fixed_count = 0
        
        for stock in stocks_with_price_in_date:
            # 如果 evaluation_date 包含 $ 符號
            if '$' in str(stock.evaluation_date):
                # 將 evaluation_date 的值移到 dcf_valuation
                stock.dcf_valuation = stock.evaluation_date
                # 清空 evaluation_date
                stock.evaluation_date = ''
                stock.save()
                
                self.stdout.write(
                    f'  ✓ 修正: {stock.stock_code} {stock.stock_name} - DCF估值: {stock.dcf_valuation}'
                )
                fixed_count += 1
        
        self.stdout.write(self.style.SUCCESS(f'\n修正完成！共修正 {fixed_count} 筆資料'))
        
        # 顯示一些統計資訊
        total_with_dcf = Stock.objects.exclude(dcf_valuation__isnull=True).exclude(dcf_valuation='').count()
        total_with_date = Stock.objects.exclude(evaluation_date__isnull=True).exclude(evaluation_date='').count()
        
        self.stdout.write(f'\n統計資訊：')
        self.stdout.write(f'  - 有 DCF 估值的股票: {total_with_dcf} 筆')
        self.stdout.write(f'  - 有評估日期的股票: {total_with_date} 筆')

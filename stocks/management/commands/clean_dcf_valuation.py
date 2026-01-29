"""
清理 DCF 估值資料，移除 $ 符號並轉換為整數
"""
from django.core.management.base import BaseCommand
from stocks.models import Stock


class Command(BaseCommand):
    help = '清理 DCF 估值資料，移除 $ 符號並轉換為整數'

    def handle(self, *args, **options):
        self.stdout.write('=' * 60)
        self.stdout.write('開始清理 DCF 估值資料')
        self.stdout.write('=' * 60)
        
        stocks = Stock.objects.all()
        total = stocks.count()
        cleaned = 0
        errors = 0
        
        self.stdout.write(f'\n總共 {total} 筆股票資料\n')
        
        for stock in stocks:
            if stock.dcf_valuation:
                try:
                    original = stock.dcf_valuation
                    
                    # 如果已經是整數，跳過
                    if isinstance(original, int):
                        continue
                    
                    # 清理字串值
                    if isinstance(original, str):
                        cleaned_value = original.replace('$', '').replace(',', '').strip()
                        
                        # 如果清理後是空字串，設為 None
                        if not cleaned_value:
                            stock.dcf_valuation = None
                            stock.save()
                            self.stdout.write(
                                self.style.WARNING(
                                    f'✓ {stock.stock_code} {stock.stock_name}: '
                                    f'"{original}" → None (空值)'
                                )
                            )
                            cleaned += 1
                            continue
                        
                        # 轉換為整數
                        try:
                            int_value = int(float(cleaned_value))
                            stock.dcf_valuation = int_value
                            stock.save()
                            
                            if original != str(int_value):
                                self.stdout.write(
                                    self.style.SUCCESS(
                                        f'✓ {stock.stock_code} {stock.stock_name}: '
                                        f'"{original}" → {int_value}'
                                    )
                                )
                                cleaned += 1
                        except ValueError:
                            self.stdout.write(
                                self.style.ERROR(
                                    f'✗ {stock.stock_code} {stock.stock_name}: '
                                    f'無法轉換 "{original}" 為整數'
                                )
                            )
                            errors += 1
                
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(
                            f'✗ {stock.stock_code} {stock.stock_name}: 錯誤 - {str(e)}'
                        )
                    )
                    errors += 1
        
        self.stdout.write('\n' + '=' * 60)
        self.stdout.write('清理完成')
        self.stdout.write('=' * 60)
        self.stdout.write(f'總計: {total} 筆')
        self.stdout.write(self.style.SUCCESS(f'已清理: {cleaned} 筆'))
        if errors > 0:
            self.stdout.write(self.style.ERROR(f'錯誤: {errors} 筆'))
        self.stdout.write('')

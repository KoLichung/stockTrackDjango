import csv
from pathlib import Path
from django.core.management.base import BaseCommand
from django.conf import settings
from stocks.models import Stock


class Command(BaseCommand):
    help = '從 CSV 檔案匯入股票資料（自動去重）'

    def handle(self, *args, **options):
        base_dir = settings.BASE_DIR
        data_dir = base_dir / 'data'
        
        # 定義檔案路徑與來源優先順序
        csv_files = [
            ('competence', data_dir / 'Taiwan Stocks - competence.csv', 5),  # 跳過前 5 行
            ('not-competence', data_dir / 'Taiwan Stocks - not-competence.csv', 3),  # 跳過前 3 行
            ('opportunity', data_dir / 'Taiwan Stocks - opportunity.csv', 0),  # 無表頭
        ]
        
        # 用字典儲存股票資料，key 為股票代碼，value 為 (資料, 優先順序)
        stocks_data = {}
        source_priority = {'competence': 1, 'not-competence': 2, 'opportunity': 3}
        
        self.stdout.write(self.style.SUCCESS('開始讀取 CSV 檔案...'))
        
        for source, file_path, skip_rows in csv_files:
            if not file_path.exists():
                self.stdout.write(self.style.WARNING(f'找不到檔案: {file_path}'))
                continue
            
            self.stdout.write(f'正在讀取: {file_path.name}')
            
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                
                # 跳過表頭行
                for _ in range(skip_rows):
                    next(reader, None)
                
                row_count = 0
                for row in reader:
                    # 跳過空行或無效行
                    if not row or len(row) < 2:
                        continue
                    
                    stock_code = row[0].strip() if row[0] else ''
                    stock_name = row[1].strip() if row[1] else ''
                    
                    # 跳過空的股票代碼或標題行
                    if not stock_code or not stock_code.isdigit():
                        continue
                    
                    # 確保有 17 個欄位（補齊空白）
                    while len(row) < 17:
                        row.append('')
                    
                    # 準備資料
                    stock_data = {
                        'stock_code': stock_code,
                        'stock_name': stock_name,
                        'dcf_valuation': row[2].strip() if row[2] else None,
                        'evaluation_date': row[3].strip() if row[3] else None,
                        'field_5': row[4].strip() if row[4] else None,
                        'field_6': row[5].strip() if row[5] else None,
                        'field_7': row[6].strip() if row[6] else None,
                        'price_diff': row[7].strip() if row[7] else None,
                        'field_9': row[8].strip() if row[8] else None,
                        'field_10': row[9].strip() if row[9] else None,
                        'business_fundamentals': row[10].strip() if row[10] else None,
                        'management_team': row[11].strip() if row[11] else None,
                        'financial_health': row[12].strip() if row[12] else None,
                        'ownership_concentration': row[13].strip() if row[13] else None,
                        'dividend_policy': row[14].strip() if row[14] else None,
                        'note_1': row[15].strip() if row[15] else None,
                        'note_2': row[16].strip() if row[16] else None,
                        'source': source,
                    }
                    
                    # 去重邏輯：優先順序低的才保留
                    current_priority = source_priority[source]
                    if stock_code in stocks_data:
                        existing_priority = stocks_data[stock_code][1]
                        if current_priority < existing_priority:
                            stocks_data[stock_code] = (stock_data, current_priority)
                            self.stdout.write(f'  更新: {stock_code} {stock_name} (來源: {source})')
                        else:
                            self.stdout.write(f'  略過: {stock_code} {stock_name} (已有更高優先順序資料)')
                    else:
                        stocks_data[stock_code] = (stock_data, current_priority)
                    
                    row_count += 1
                
                self.stdout.write(self.style.SUCCESS(f'  讀取了 {row_count} 筆資料'))
        
        # 匯入資料庫
        self.stdout.write(self.style.SUCCESS(f'\n開始匯入資料庫，共 {len(stocks_data)} 家公司...'))
        
        created_count = 0
        updated_count = 0
        
        for stock_code, (stock_data, _) in stocks_data.items():
            obj, created = Stock.objects.update_or_create(
                stock_code=stock_code,
                defaults=stock_data
            )
            
            if created:
                created_count += 1
            else:
                updated_count += 1
        
        self.stdout.write(self.style.SUCCESS(f'\n匯入完成！'))
        self.stdout.write(self.style.SUCCESS(f'  新增: {created_count} 筆'))
        self.stdout.write(self.style.SUCCESS(f'  更新: {updated_count} 筆'))
        self.stdout.write(self.style.SUCCESS(f'  總計: {Stock.objects.count()} 筆'))

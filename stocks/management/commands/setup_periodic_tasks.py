"""
初始化 Celery Beat 定時任務
"""
from django.core.management.base import BaseCommand
from django_celery_beat.models import PeriodicTask, CrontabSchedule
from django.utils import timezone
from datetime import datetime, time
import json


class Command(BaseCommand):
    help = '設置 Celery Beat 定時任務 - 每天下午 2 點爬取所有股票'

    def add_arguments(self, parser):
        parser.add_argument(
            '--run-if-missed',
            action='store_true',
            help='如果今天還沒執行過且已過下午2點，立即執行一次'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('開始設置定時任務...'))
        
        # 創建或獲取 crontab schedule（每天下午 2:00）
        schedule, created = CrontabSchedule.objects.get_or_create(
            minute='0',
            hour='14',
            day_of_week='*',
            day_of_month='*',
            month_of_year='*',
            timezone='Asia/Taipei'
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'✓ 創建新的排程: 每天 14:00'))
        else:
            self.stdout.write(self.style.SUCCESS(f'✓ 使用現有排程: 每天 14:00'))
        
        # 創建或更新定時任務
        task, created = PeriodicTask.objects.get_or_create(
            name='每日股票爬取任務',
            defaults={
                'task': 'stocks.tasks.crawl_all_stocks',
                'crontab': schedule,
                'enabled': True,
            }
        )
        
        if not created:
            # 更新現有任務
            task.task = 'stocks.tasks.crawl_all_stocks'
            task.crontab = schedule
            task.enabled = True
            task.save()
            self.stdout.write(self.style.SUCCESS(f'✓ 更新現有任務'))
        else:
            self.stdout.write(self.style.SUCCESS(f'✓ 創建新任務'))
        
        self.stdout.write(self.style.SUCCESS('\n' + '='*60))
        self.stdout.write(self.style.SUCCESS('定時任務設置完成！'))
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write(f'任務名稱: {task.name}')
        self.stdout.write(f'任務函數: {task.task}')
        self.stdout.write(f'執行時間: 每天 14:00 (台北時間)')
        self.stdout.write(f'狀態: {"啟用" if task.enabled else "停用"}')
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write(self.style.SUCCESS('\n💡 提示：'))
        self.stdout.write('  - 在 Django Admin 查看: http://your-server:8000/admin/django_celery_beat/periodictask/')
        self.stdout.write('  - 如需立即執行一次: python manage.py shell')
        self.stdout.write('    >>> from stocks.tasks import crawl_all_stocks')
        self.stdout.write('    >>> crawl_all_stocks.delay()')
        
        # 檢查是否需要立即執行
        if options['run_if_missed']:
            self.stdout.write('\n' + '='*60)
            self.stdout.write(self.style.WARNING('檢查今天是否已執行過...'))
            
            now = timezone.now()
            today_start = timezone.make_aware(datetime.combine(now.date(), time.min))
            
            # 檢查今天是否有成功的執行記錄
            from stocks.models import StockDailyData
            today_count = StockDailyData.objects.filter(
                date=now.date(),
                crawl_status='success'
            ).count()
            
            target_time = timezone.make_aware(datetime.combine(now.date(), time(14, 0)))
            
            if today_count == 0 and now >= target_time:
                self.stdout.write(self.style.WARNING(f'✗ 今天還沒執行過，且已過下午 2 點'))
                self.stdout.write(self.style.SUCCESS('⚡ 立即啟動爬取任務...'))
                
                from stocks.tasks import crawl_all_stocks
                result = crawl_all_stocks.delay()
                
                self.stdout.write(self.style.SUCCESS(f'✓ 任務已加入隊列: {result.id}'))
            elif today_count > 0:
                self.stdout.write(self.style.SUCCESS(f'✓ 今天已執行過 ({today_count} 筆資料)'))
            else:
                self.stdout.write(self.style.SUCCESS(f'✓ 尚未到執行時間（下午 2 點）'))
            
            self.stdout.write('='*60)

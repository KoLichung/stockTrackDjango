"""
Celery 配置文件
"""
import os
from celery import Celery
from celery.schedules import crontab

# 設定 Django settings 模組
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stockTrackProject.settings')

app = Celery('stockTrackProject')

# 從 Django settings 讀取配置，前綴為 CELERY_
app.config_from_object('django.conf:settings', namespace='CELERY')

# 自動發現各 app 中的 tasks
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Debug 測試任務"""
    print(f'Request: {self.request!r}')

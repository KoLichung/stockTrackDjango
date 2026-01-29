# 載入 Celery app，確保 Django 啟動時 Celery 也會啟動
from .celery import app as celery_app

__all__ = ('celery_app',)

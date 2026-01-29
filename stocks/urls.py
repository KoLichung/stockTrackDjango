from django.urls import path
from . import views

app_name = 'stocks'

urlpatterns = [
    path('', views.stock_list, name='index'),  # 首頁直接顯示股票清單
    path('list/', views.stock_list, name='stock_list'),  # 保留舊路徑以防萬一
    path('detail/<str:stock_code>/', views.stock_detail, name='stock_detail'),
    path('update-valuation/<str:stock_code>/', views.update_valuation, name='update_valuation'),  # AJAX 更新估值
]

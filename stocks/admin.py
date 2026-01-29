from django.contrib import admin
from .models import Stock, StockDailyData


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ['stock_code', 'stock_name', 'dcf_valuation', 'evaluation_date', 'source', 'created_at']
    list_filter = ['source', 'created_at']
    search_fields = ['stock_code', 'stock_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('基本資訊', {
            'fields': ('stock_code', 'stock_name', 'source')
        }),
        ('估值資訊', {
            'fields': ('dcf_valuation', 'evaluation_date')
        }),
        ('質性分析', {
            'fields': ('business_fundamentals', 'management_team', 'financial_health', 'ownership_concentration', 'dividend_policy')
        }),
        ('備註', {
            'fields': ('note_1', 'note_2')
        }),
        ('系統資訊', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(StockDailyData)
class StockDailyDataAdmin(admin.ModelAdmin):
    list_display = ['stock', 'date', 'closing_price', 'per', 'book_value_per_share', 'capital', 'display_market_cap', 'crawl_status']
    list_filter = ['crawl_status', 'date', 'created_at']
    search_fields = ['stock__stock_code', 'stock__stock_name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'
    
    fieldsets = (
        ('基本資訊', {
            'fields': ('stock', 'date')
        }),
        ('股價數據', {
            'fields': ('closing_price', 'per', 'book_value_per_share', 'capital', 'market_cap')
        }),
        ('爬取狀態', {
            'fields': ('crawl_status', 'error_message')
        }),
        ('系統資訊', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def display_market_cap(self, obj):
        """顯示格式化的市值（兩位小數）"""
        if obj.market_cap:
            return f"{obj.market_cap:.2f}"
        return "-"
    display_market_cap.short_description = '市值（億）'
    display_market_cap.admin_order_field = 'market_cap'
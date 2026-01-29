from django.db import models


class Stock(models.Model):
    """股票基本資料（從 CSV 匯入）"""
    
    # 基本資訊
    stock_code = models.CharField(max_length=10, unique=True, verbose_name='股票代碼')
    stock_name = models.CharField(max_length=100, verbose_name='公司名稱')
    
    # 估值資訊
    dcf_valuation = models.IntegerField(blank=True, null=True, verbose_name='DCF估值')
    evaluation_date = models.CharField(max_length=20, blank=True, null=True, verbose_name='評估日期')
    
    # 質性分析欄位
    business_fundamentals = models.TextField(blank=True, null=True, verbose_name='企業基本面')
    management_team = models.TextField(blank=True, null=True, verbose_name='管理團隊')
    financial_health = models.CharField(max_length=100, blank=True, null=True, verbose_name='財務健全度')
    ownership_concentration = models.CharField(max_length=100, blank=True, null=True, verbose_name='股權集中度')
    dividend_policy = models.TextField(blank=True, null=True, verbose_name='盈餘分配方式')
    
    # 備註欄位
    note_1 = models.TextField(blank=True, null=True, verbose_name='備註1')
    note_2 = models.TextField(blank=True, null=True, verbose_name='備註2')
    
    # 來源標記（用於去重優先順序）
    source = models.CharField(
        max_length=20,
        choices=[
            ('competence', '有競爭力'),
            ('not-competence', '非核心競爭力'),
            ('opportunity', '機會股'),
        ],
        verbose_name='資料來源'
    )
    
    # 時間戳記
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='建立時間')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新時間')
    
    class Meta:
        verbose_name = '股票'
        verbose_name_plural = '股票清單'
        ordering = ['stock_code']
    
    def __str__(self):
        return f"{self.stock_code} {self.stock_name}"


class StockDailyData(models.Model):
    """每日爬取的股價數據"""
    
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='daily_data', verbose_name='股票')
    
    # 爬取的數據
    date = models.DateField(verbose_name='日期')
    closing_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='股價(成交價)')
    pbr = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='PBR(股價淨值比)')
    per = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='PER(本益比)')
    capital = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True, verbose_name='資本額(億)')
    market_cap = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True, verbose_name='市值(億)')
    book_value_per_share = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='每股淨值(元)')
    
    # 爬取狀態
    crawl_status = models.CharField(
        max_length=20,
        choices=[
            ('success', '成功'),
            ('failed', '失敗'),
            ('pending', '待處理'),
        ],
        default='pending',
        verbose_name='爬取狀態'
    )
    error_message = models.TextField(blank=True, null=True, verbose_name='錯誤訊息')
    
    # 時間戳記
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='建立時間')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新時間')
    
    class Meta:
        verbose_name = '每日股價數據'
        verbose_name_plural = '每日股價數據'
        ordering = ['-date', 'stock__stock_code']
        unique_together = ['stock', 'date']
    
    def __str__(self):
        return f"{self.stock.stock_code} {self.date}"

from django.shortcuts import render, get_object_or_404
from django.db.models import Q, OuterRef, Subquery
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from datetime import date
import json
from .models import Stock, StockDailyData


def stock_list(request):
    """股票清單頁面"""
    # 取得搜尋關鍵字
    query = request.GET.get('q', '')
    source = request.GET.get('source', '')
    sort_by = request.GET.get('sort', 'stock_code')  # 排序欄位
    
    # 取得最新的股價資料（子查詢）
    latest_data = StockDailyData.objects.filter(
        stock=OuterRef('pk'),
        crawl_status='success'
    ).order_by('-date')
    
    # 查詢股票並附加最新股價資料
    stocks = Stock.objects.annotate(
        latest_price=Subquery(latest_data.values('closing_price')[:1]),
        latest_market_cap=Subquery(latest_data.values('market_cap')[:1]),
        latest_date=Subquery(latest_data.values('date')[:1]),
    )
    
    if query:
        stocks = stocks.filter(
            Q(stock_code__icontains=query) | 
            Q(stock_name__icontains=query)
        )
    
    if source:
        stocks = stocks.filter(source=source)
    
    # 排序
    valid_sort_fields = ['stock_code', 'stock_name', 'dcf_valuation', 'latest_price', 'latest_market_cap', 'price_diff']
    if sort_by.lstrip('-') in valid_sort_fields:
        stocks = stocks.order_by(sort_by)
    else:
        stocks = stocks.order_by('stock_code')
    
    # 取得所有股票（不分頁）
    all_stocks = list(stocks)
    
    # 為每個股票計算價差（DCF估值 - 股價）
    for stock in all_stocks:
        try:
            if stock.latest_price and stock.dcf_valuation:
                stock.calculated_price_diff = stock.dcf_valuation - float(stock.latest_price)
            else:
                stock.calculated_price_diff = None
        except (ValueError, AttributeError, TypeError):
            stock.calculated_price_diff = None
    
    context = {
        'stocks': all_stocks,
        'query': query,
        'source': source,
        'sort_by': sort_by,
        'total_count': len(all_stocks),
    }
    
    return render(request, 'stocks/stock_list.html', context)


def stock_detail(request, stock_code):
    """股票詳細資料頁面"""
    stock = get_object_or_404(Stock, stock_code=stock_code)
    
    # 取得歷史數據（最新的 30 筆）
    daily_data = StockDailyData.objects.filter(stock=stock).order_by('-date')[:30]
    
    context = {
        'stock': stock,
        'daily_data': daily_data,
    }
    
    return render(request, 'stocks/stock_detail.html', context)


def index(request):
    """首頁"""
    # 統計資訊
    total_stocks = Stock.objects.count()
    competence_count = Stock.objects.filter(source='competence').count()
    not_competence_count = Stock.objects.filter(source='not-competence').count()
    opportunity_count = Stock.objects.filter(source='opportunity').count()
    
    # 最近更新的股票（有爬取資料的）
    recent_updates = StockDailyData.objects.filter(
        crawl_status='success'
    ).select_related('stock').order_by('-updated_at')[:10]
    
    context = {
        'total_stocks': total_stocks,
        'competence_count': competence_count,
        'not_competence_count': not_competence_count,
        'opportunity_count': opportunity_count,
        'recent_updates': recent_updates,
    }
    
    return render(request, 'stocks/index.html', context)


@require_POST
@login_required
def update_valuation(request, stock_code):
    """更新股票估值（AJAX）"""
    try:
        # 解析 JSON 請求
        data = json.loads(request.body)
        dcf_valuation = data.get('dcf_valuation', '').strip()
        
        # 查找股票
        stock = get_object_or_404(Stock, stock_code=stock_code)
        
        # 更新估值
        if dcf_valuation:
            # 移除可能的 $ 符號並轉換為整數
            dcf_valuation_clean = dcf_valuation.replace('$', '').replace(',', '').strip()
            stock.dcf_valuation = int(dcf_valuation_clean)
        else:
            stock.dcf_valuation = None
        
        stock.save()
        
        return JsonResponse({
            'success': True,
            'message': f'股票 {stock_code} 估值已更新為 {dcf_valuation}',
            'stock_code': stock_code,
            'dcf_valuation': dcf_valuation
        })
    
    except Stock.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': f'股票 {stock_code} 不存在'
        }, status=404)
    
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': '無效的 JSON 格式'
        }, status=400)
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

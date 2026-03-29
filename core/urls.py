"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum
from apps.authentication.views import UnifiedLoginView, UnifiedLogoutView


def health_check(request):
    return HttpResponse("OK")

@login_required
def home(request):
    from apps.supply_chain.models import (
        Item, Partner, InboundOrder, OutboundOrder
    )

    items_count = Item.objects.count()
    partners_count = Partner.objects.count()
    inbound_count = InboundOrder.objects.count()
    outbound_count = OutboundOrder.objects.count()
    low_stock_count = Item.objects.filter(
        quantity__lte=F('min_stock_level')
    ).count()
    total_stock_value = Item.objects.aggregate(
        total=Sum('sale_price')
    )['total'] or 0

    # Últimas movimentações para timeline
    recent_inbound = InboundOrder.objects.select_related(
        'partner'
    ).order_by('-received_date')[:3]
    recent_outbound = OutboundOrder.objects.select_related(
        'partner'
    ).order_by('-shipped_date')[:3]

    context = {
        'items_count': items_count,
        'partners_count': partners_count,
        'inbound_count': inbound_count,
        'outbound_count': outbound_count,
        'low_stock_count': low_stock_count,
        'total_stock_value': total_stock_value,
        'recent_inbound': recent_inbound,
        'recent_outbound': recent_outbound,
    }
    return render(request, 'index.html', context)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('health/', health_check, name='health'),
    path('login/', UnifiedLoginView.as_view(), name='login'),
    path('logout/', UnifiedLogoutView.as_view(), name='logout'),
    path('api/v1/', include('apps.authentication.urls')),
    path('supply/', include('apps.supply_chain.urls')),
    path('', home, name='home'),
]

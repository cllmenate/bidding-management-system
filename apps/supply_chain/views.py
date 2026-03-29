from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum
from django.shortcuts import render
from django.utils import timezone

from .models import (
    InboundOrder,
    Item,
    OutboundOrder,
    Partner,
)


@login_required
def dashboard(request):
    now = timezone.now()
    week_ago = now - timedelta(days=7)

    # Contagens gerais
    items_count = Item.objects.count()
    partners_count = Partner.objects.count()
    inbound_count = InboundOrder.objects.count()
    outbound_count = OutboundOrder.objects.count()
    low_stock_count = Item.objects.filter(
        quantity__lte=F('min_stock_level')
    ).count()

    # Métricas da última semana
    items_last_week = Item.objects.filter(
        created_at__gte=week_ago
    ).count()
    partners_last_week = Partner.objects.filter(
        created_at__gte=week_ago
    ).count()

    # Itens recentes
    recent_items = Item.objects.select_related(
        'item_model'
    ).order_by('-created_at')[:5]

    # Últimas movimentações
    recent_inbound = InboundOrder.objects.select_related(
        'partner', 'shipment'
    ).order_by('-received_date')[:5]
    recent_outbound = OutboundOrder.objects.select_related(
        'partner', 'shipment'
    ).order_by('-shipped_date')[:5]

    context = {
        'items_count': items_count,
        'partners_count': partners_count,
        'inbound_count': inbound_count,
        'outbound_count': outbound_count,
        'low_stock_count': low_stock_count,
        'items_last_week': items_last_week,
        'partners_last_week': partners_last_week,
        'recent_items': recent_items,
        'recent_inbound': recent_inbound,
        'recent_outbound': recent_outbound,
    }
    return render(request, 'supply_chain/dashboard.html', context)


@login_required
def item_list(request):
    items = Item.objects.select_related(
        'item_model__category',
        'item_model__brand',
        'unit_measure',
    ).order_by('-created_at')
    return render(request, 'supply_chain/item_list.html', {'items': items})


@login_required
def partner_list(request):
    partners = Partner.objects.prefetch_related(
        'addresses', 'contacts'
    ).order_by('-created_at')
    context = {
        'partners': partners,
        'total_suppliers': Partner.objects.filter(
            partner_type__in=['SUPPLIER', 'BOTH']
        ).count(),
        'total_customers': Partner.objects.filter(
            partner_type__in=['CUSTOMER', 'BOTH']
        ).count(),
        'total_carriers': Partner.objects.filter(
            partner_type__in=['CARRIER', 'BOTH']
        ).count(),
    }
    return render(request, 'supply_chain/partner_list.html', context)


@login_required
def order_list(request):
    tab = request.GET.get('tab', 'inbound')

    inbound_orders = InboundOrder.objects.select_related(
        'partner', 'shipment__carrier', 'shipment__route', 'received_by'
    ).prefetch_related('items').order_by('-received_date')

    outbound_orders = OutboundOrder.objects.select_related(
        'partner', 'shipment__carrier', 'shipment__route', 'shipped_by'
    ).prefetch_related('items').order_by('-shipped_date')

    inbound_total_freight = InboundOrder.objects.filter(
        shipment__isnull=False
    ).aggregate(
        total=Sum('shipment__freight_value')
    )['total'] or 0
    outbound_total_freight = OutboundOrder.objects.filter(
        shipment__isnull=False
    ).aggregate(
        total=Sum('shipment__freight_value')
    )['total'] or 0

    context = {
        'tab': tab,
        'inbound_orders': inbound_orders,
        'outbound_orders': outbound_orders,
        'inbound_count': inbound_orders.count(),
        'outbound_count': outbound_orders.count(),
        'inbound_total_freight': inbound_total_freight,
        'outbound_total_freight': outbound_total_freight,
    }
    return render(request, 'supply_chain/order_list.html', context)

from django.contrib import admin
from apps.infrastructure.admin import (
    TenantAwareModelAdmin,
    TenantAwareTabularInline,
)
from apps.supply_chain.models import (
    Partner,
    Address,
    Contact,
    Route,
    Packaging,
    ItemVolume,
    Shipment,
    UnitOfMeasure,
    ItemModelBrand,
    ItemModelCategory,
    ItemModel,
    Item,
    ItemFile,
    InboundOrder,
    InboundOrderItem,
    OutboundOrder,
    OutboundOrderItem,
)


class AddressInline(TenantAwareTabularInline):
    model = Address
    extra = 1


class ContactInline(TenantAwareTabularInline):
    model = Contact
    extra = 1


@admin.register(Partner)
class PartnerAdmin(TenantAwareModelAdmin):
    inlines = [AddressInline, ContactInline]
    list_display = (
        'name',
        'cnpj_cpf',
        'partner_type',
        'phone',
        'credit_score',
        'is_active',
    )
    list_filter = (
        'partner_type',
        'is_active',
        'created_at',
    )
    search_fields = (
        'name',
        'cnpj_cpf',
    )


@admin.register(Route)
class RouteAdmin(TenantAwareModelAdmin):
    list_display = (
        'name',
        'origin',
        'destination',
        'estimated_days',
        'distance_km',
        'is_active',
    )
    search_fields = ('name',)


@admin.register(Packaging)
class PackagingAdmin(TenantAwareModelAdmin):
    list_display = ('name', 'length', 'width', 'height', 'is_active')
    search_fields = ('name',)


@admin.register(UnitOfMeasure)
class UnitOfMeasureAdmin(TenantAwareModelAdmin):
    list_display = (
        'name',
        'symbol',
        'is_active',
    )
    list_filter = (
        'is_active',
    )
    search_fields = (
        'name',
        'symbol',
    )


@admin.register(ItemModelBrand)
class ItemModelBrandAdmin(TenantAwareModelAdmin):
    list_display = (
        'name',
        'is_active',
    )
    list_filter = (
        'is_active',
    )
    search_fields = (
        'name',
    )


@admin.register(ItemModelCategory)
class ItemModelCategoryAdmin(TenantAwareModelAdmin):
    list_display = (
        'name',
        'is_active',
    )
    list_filter = (
        'is_active',
    )
    search_fields = (
        'name',
    )


@admin.register(ItemModel)
class ItemModelAdmin(TenantAwareModelAdmin):
    list_display = (
        'name',
        'brand',
        'category',
        'reference_price',
        'is_active',
    )
    list_filter = (
        'brand',
        'category',
        'is_active',
    )
    search_fields = (
        'name',
        'brand__name',
        'category__name',
    )


class ItemVolumeInline(TenantAwareTabularInline):
    model = ItemVolume
    extra = 1


@admin.register(Item)
class ItemAdmin(TenantAwareModelAdmin):
    inlines = [ItemVolumeInline]
    list_display = (
        'sku',
        'name',
        'item_model',
        'item_type',
        'quantity',
        'cost_price',
        'sale_price',
        'is_active',
    )
    list_filter = (
        'item_type',
        'item_model__brand',
        'item_model__category',
        'is_active',
    )
    search_fields = (
        'name',
        'sku',
        'item_model__name',
        'item_model__brand__name',
    )
    readonly_fields = ('sku',)


@admin.register(ItemFile)
class ItemFileAdmin(TenantAwareModelAdmin):
    list_display = (
        'item',
        'name',
        'is_active',
    )
    list_filter = (
        'is_active',
    )
    search_fields = (
        'item__name',
        'name',
    )


@admin.register(Shipment)
class ShipmentAdmin(TenantAwareModelAdmin):
    list_display = (
        'carrier',
        'route',
        'freight_value',
        'tracking_code',
        'is_active',
    )
    list_filter = (
        'carrier',
        'route',
        'is_active',
    )
    search_fields = (
        'carrier__name',
        'route__name',
        'tracking_code',
    )


class InboundOrderItemInline(TenantAwareTabularInline):
    model = InboundOrderItem
    extra = 1


@admin.register(InboundOrder)
class InboundOrderAdmin(TenantAwareModelAdmin):
    inlines = [InboundOrderItemInline]
    list_display = (
        'order_number',
        'order_type',
        'partner',
        'shipment',
        'received_date',
        'is_active',
    )
    list_filter = (
        'order_type',
        'partner',
        'received_date',
        'is_active',
    )
    search_fields = (
        'order_number',
        'partner__name',
    )


@admin.register(InboundOrderItem)
class InboundOrderItemAdmin(TenantAwareModelAdmin):
    list_display = (
        'inbound_order',
        'item',
        'quantity',
        'cost_price',
        'batch_number',
        'expiry_date',
    )
    list_filter = (
        'inbound_order__order_type',
        'expiry_date',
        'is_active',
    )
    search_fields = (
        'inbound_order__order_number',
        'item__name',
    )


class OutboundOrderItemInline(TenantAwareTabularInline):
    model = OutboundOrderItem
    extra = 1


@admin.register(OutboundOrder)
class OutboundOrderAdmin(TenantAwareModelAdmin):
    inlines = [OutboundOrderItemInline]
    list_display = (
        'order_number',
        'order_type',
        'partner',
        'shipment',
        'shipped_date',
        'is_active',
    )
    list_filter = (
        'order_type',
        'partner',
        'shipped_date',
        'is_active',
    )
    search_fields = (
        'order_number',
        'partner__name',
    )


@admin.register(OutboundOrderItem)
class OutboundOrderItemAdmin(TenantAwareModelAdmin):
    list_display = (
        'outbound_order',
        'item',
        'quantity',
        'sale_price',
        'batch_number',
        'expiry_date',
    )
    list_filter = (
        'outbound_order__order_type',
        'expiry_date',
        'is_active',
    )
    search_fields = (
        'outbound_order__order_number',
        'item__name',
    )

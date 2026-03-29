from django import forms

from apps.supply_chain.models import (
    Partner,
    UnitOfMeasure,
    ItemModelBrand,
    ItemModelCategory,
    ItemModel,
    Item,
    Shipment,
    InboundOrder,
    InboundOrderItem,
    OutboundOrder,
    OutboundOrderItem,
)


class PartnerForm(forms.ModelForm):
    class Meta:
        model = Partner
        fields = ["name", "cnpj_cpf", "partner_type", "phone", "credit_score"]


class UnitOfMeasureForm(forms.ModelForm):
    class Meta:
        model = UnitOfMeasure
        fields = ["name", "symbol"]


class ItemModelBrandForm(forms.ModelForm):
    class Meta:
        model = ItemModelBrand
        fields = ["name"]


class ItemModelCategoryForm(forms.ModelForm):
    class Meta:
        model = ItemModelCategory
        fields = ["name"]


class ItemModelForm(forms.ModelForm):
    class Meta:
        model = ItemModel
        fields = ["name", "brand", "category", "reference_price"]


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = [
            "name",
            "item_model",
            "item_type",
            "cost_price",
            "sale_price",
            "serial_number",
            "batch_number",
            "ncm",
            "unit_measure",
            "density",
            "min_stock_level",
        ]


class ShipmentForm(forms.ModelForm):
    class Meta:
        model = Shipment
        fields = [
            "carrier",
            "route",
            "freight_value",
            "tracking_code",
            "notes",
        ]


class InboundOrderForm(forms.ModelForm):
    class Meta:
        model = InboundOrder
        fields = [
            "order_number",
            "order_type",
            "partner",
            "received_date",
            "invoice_number",
            "received_by",
            "shipment",
        ]


class InboundOrderItemForm(forms.ModelForm):
    class Meta:
        model = InboundOrderItem
        fields = [
            "inbound_order",
            "item",
            "quantity",
            "cost_price",
            "batch_number",
            "expiry_date",
        ]


class OutboundOrderForm(forms.ModelForm):
    class Meta:
        model = OutboundOrder
        fields = [
            "order_number",
            "order_type",
            "partner",
            "shipped_date",
            "invoice_number",
            "shipped_by",
            "shipment",
        ]


class OutboundOrderItemForm(forms.ModelForm):
    class Meta:
        model = OutboundOrderItem
        fields = [
            "outbound_order",
            "item",
            "quantity",
            "sale_price",
            "batch_number",
            "expiry_date",
        ]

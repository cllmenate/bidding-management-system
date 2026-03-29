from django.core.exceptions import ValidationError
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import InboundOrderItem, OutboundOrderItem


@receiver(post_save, sender=InboundOrderItem)
def update_stock_on_inbound(sender, instance, created, **kwargs):
    """Soma a quantidade recebida ao estoque do item."""
    if created and instance.quantity > 0:
        item = instance.item
        item.quantity += instance.quantity
        item.save(update_fields=["quantity", "updated_at"])


@receiver(post_save, sender=OutboundOrderItem)
def update_stock_on_outbound(sender, instance, created, **kwargs):
    """Subtrai a quantidade enviada do estoque do item."""
    if created and instance.quantity > 0:
        item = instance.item
        item.quantity -= instance.quantity
        item.save(update_fields=["quantity", "updated_at"])


@receiver(pre_save, sender=OutboundOrderItem)
def validate_stock_on_outbound(sender, instance, **kwargs):
    if instance.item.quantity < instance.quantity:
        raise ValidationError(
            f"Estoque insuficiente! Item: {instance.item.sku} - "
            f"Quantidade: {instance.item.quantity} - "
            f"Quantidade solicitada: {instance.quantity}"
        )

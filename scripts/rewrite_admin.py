import os

file_path = 'c:/Users/Nattam/Documents/Projetos/bidding-management-system/apps/supply_chain/admin.py'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('from django.contrib import admin', 'from django.contrib import admin\nfrom unfold.admin import ModelAdmin, TabularInline')
content = content.replace('admin.ModelAdmin', 'ModelAdmin')

inbound_inline = '''class InboundOrderItemInline(TabularInline):
    model = InboundOrderItem
    extra = 1


@admin.register(InboundOrder)
class InboundOrderAdmin(ModelAdmin):
    inlines = [InboundOrderItemInline]'''

content = content.replace('@admin.register(InboundOrder)\nclass InboundOrderAdmin(ModelAdmin):', inbound_inline)

outbound_inline = '''class OutboundOrderItemInline(TabularInline):
    model = OutboundOrderItem
    extra = 1


@admin.register(OutboundOrder)
class OutboundOrderAdmin(ModelAdmin):
    inlines = [OutboundOrderItemInline]'''

content = content.replace('@admin.register(OutboundOrder)\nclass OutboundOrderAdmin(ModelAdmin):', outbound_inline)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

from django.urls import path
from . import views

app_name = 'supply_chain'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('items/', views.item_list, name='item_list'),
    path('partners/', views.partner_list, name='partner_list'),
    path('orders/', views.order_list, name='order_list'),
]

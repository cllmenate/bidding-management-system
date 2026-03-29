import factory
from factory.django import DjangoModelFactory

from apps.supply_chain.models import (
    Partner, UnitOfMeasure, ItemModelBrand, ItemModelCategory,
    ItemModel, Item, Shipment, Route,
    InboundOrder, InboundOrderItem,
    OutboundOrder, OutboundOrderItem
)
from tests.factories.infrastructure_factories import TenantFactory, UserFactory


class PartnerFactory(DjangoModelFactory):
    class Meta:
        model = Partner

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Faker('company')
    cnpj_cpf = factory.Faker('numerify', text='##############')
    partner_type = 'SUPPLIER'
    credit_score = 100


class CarrierPartnerFactory(DjangoModelFactory):
    """Partner do tipo CARRIER (Transportadora)."""
    class Meta:
        model = Partner

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Faker('company')
    cnpj_cpf = factory.Faker('numerify', text='##############')
    partner_type = 'CARRIER'
    phone = factory.Faker('phone_number')


class CustomerPartnerFactory(DjangoModelFactory):
    """Partner do tipo CUSTOMER (Cliente/Órgão)."""
    class Meta:
        model = Partner

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Faker('company')
    cnpj_cpf = factory.Faker('numerify', text='##############')
    partner_type = 'CUSTOMER'
    credit_score = 100


class RouteFactory(DjangoModelFactory):
    class Meta:
        model = Route

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Faker('city')
    origin = factory.Faker('city')
    destination = factory.Faker('city')
    estimated_days = factory.Faker('random_int', min=1, max=10)


class UnitOfMeasureFactory(DjangoModelFactory):
    class Meta:
        model = UnitOfMeasure

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Faker('word')
    symbol = factory.Faker('lexify', text='???')


class ItemModelBrandFactory(DjangoModelFactory):
    class Meta:
        model = ItemModelBrand

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Faker('company')


class ItemModelCategoryFactory(DjangoModelFactory):
    class Meta:
        model = ItemModelCategory

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Faker('word')


class ItemModelFactory(DjangoModelFactory):
    class Meta:
        model = ItemModel

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Faker('word')
    brand = factory.SubFactory(ItemModelBrandFactory)
    category = factory.SubFactory(ItemModelCategoryFactory)
    reference_price = factory.Faker(
        'pydecimal', left_digits=4, right_digits=2, positive=True
    )


class ItemFactory(DjangoModelFactory):
    class Meta:
        model = Item

    tenant = factory.SubFactory(TenantFactory)
    # SKU é auto-gerado se deixado em branco
    sku = ''
    name = factory.Faker('word')
    item_model = factory.SubFactory(ItemModelFactory)
    item_type = 'FINAL_PRODUCT'
    quantity = 100
    cost_price = factory.Faker(
        'pydecimal', left_digits=3, right_digits=2, positive=True
    )
    sale_price = factory.Faker(
        'pydecimal', left_digits=3, right_digits=2, positive=True
    )
    ncm = factory.Faker('numerify', text='########')
    unit_measure = factory.SubFactory(UnitOfMeasureFactory)
    density = 1.0


class ShipmentFactory(DjangoModelFactory):
    class Meta:
        model = Shipment

    tenant = factory.SubFactory(TenantFactory)
    carrier = factory.SubFactory(CarrierPartnerFactory)
    route = factory.SubFactory(RouteFactory)
    freight_value = factory.Faker(
        'pydecimal', left_digits=3, right_digits=2, positive=True
    )


class InboundOrderFactory(DjangoModelFactory):
    class Meta:
        model = InboundOrder

    tenant = factory.SubFactory(TenantFactory)
    order_number = factory.Faker('uuid4')
    order_type = 'PURCHASE'
    partner = factory.SubFactory(PartnerFactory)
    received_by = factory.SubFactory(UserFactory)


class InboundOrderItemFactory(DjangoModelFactory):
    class Meta:
        model = InboundOrderItem

    tenant = factory.SubFactory(TenantFactory)
    inbound_order = factory.SubFactory(InboundOrderFactory)
    item = factory.SubFactory(ItemFactory)
    quantity = factory.Faker(
        'pydecimal', left_digits=3, right_digits=3, positive=True
    )
    cost_price = factory.Faker(
        'pydecimal', left_digits=3, right_digits=2, positive=True
    )


class OutboundOrderFactory(DjangoModelFactory):
    class Meta:
        model = OutboundOrder

    tenant = factory.SubFactory(TenantFactory)
    order_number = factory.Faker('uuid4')
    order_type = 'SALE'
    partner = factory.SubFactory(CustomerPartnerFactory)
    shipped_by = factory.SubFactory(UserFactory)


class OutboundOrderItemFactory(DjangoModelFactory):
    class Meta:
        model = OutboundOrderItem

    tenant = factory.SubFactory(TenantFactory)
    outbound_order = factory.SubFactory(OutboundOrderFactory)
    item = factory.SubFactory(ItemFactory)
    quantity = factory.Faker(
        'pydecimal', left_digits=3, right_digits=3, positive=True
    )
    sale_price = factory.Faker(
        'pydecimal', left_digits=3, right_digits=2, positive=True
    )

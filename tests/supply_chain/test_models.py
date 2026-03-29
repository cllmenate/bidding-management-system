import pytest
from decimal import Decimal

from apps.supply_chain.models import (
    Partner, UnitOfMeasure, ItemModelBrand, ItemModelCategory,
    ItemModel, Item, Shipment,
    InboundOrder, InboundOrderItem,
    OutboundOrder, OutboundOrderItem
)
from tests.factories.supply_chain_factories import (
    PartnerFactory, CarrierPartnerFactory, CustomerPartnerFactory,
    UnitOfMeasureFactory, ItemModelBrandFactory,
    ItemModelCategoryFactory, ItemModelFactory, ItemFactory,
    ShipmentFactory, RouteFactory,
    InboundOrderFactory, InboundOrderItemFactory,
    OutboundOrderFactory, OutboundOrderItemFactory
)


@pytest.mark.django_db
class TestPartnerModel:

    def test_supplier_creation(self):
        partner = PartnerFactory(name="Fornecedor Teste")
        assert partner.name == "Fornecedor Teste"
        assert partner.partner_type == "SUPPLIER"
        assert str(partner) == "Fornecedor Teste [Fornecedor]"

    def test_carrier_creation(self):
        carrier = CarrierPartnerFactory(name="Transportes ABC")
        assert carrier.partner_type == "CARRIER"
        assert str(carrier) == "Transportes ABC [Transportadora]"

    def test_customer_creation(self):
        customer = CustomerPartnerFactory(name="Prefeitura SP")
        assert customer.partner_type == "CUSTOMER"
        assert str(customer) == "Prefeitura SP [Cliente (Órgão)]"


@pytest.mark.django_db
class TestItemModels:

    def test_unit_of_measure_creation(self):
        uom = UnitOfMeasureFactory(name="Quilograma", symbol="kg")
        assert f"{uom.name} [{uom.symbol}]" in str(uom)

    def test_item_model_brand_category(self):
        brand = ItemModelBrandFactory(name="Marca A")
        category = ItemModelCategoryFactory(name="Categoria 1")
        item_model = ItemModelFactory(
            name="Massa de Tomate", brand=brand, category=category
        )

        assert item_model.brand == brand
        assert item_model.category == category
        expected_str = (
            f"[{brand.name}] [{category.name}] "
            f"{item_model.name}: {item_model.reference_price}"
        )
        assert str(item_model) == expected_str


@pytest.mark.django_db
class TestItemAutoSKU:

    def test_auto_sku_generation(self):
        """SKU é gerado automaticamente se não fornecido."""
        brand = ItemModelBrandFactory(name="Palmeiron")
        category = ItemModelCategoryFactory(name="Molhos")
        item_model = ItemModelFactory(
            name="Molho de Tomate", brand=brand, category=category
        )
        item = ItemFactory(
            item_model=item_model,
            item_type="FINAL_PRODUCT",
            sku="",
        )
        assert item.sku != ""
        assert item.sku.startswith("PRD-PAL-MOL-")

    def test_custom_sku_preserved(self):
        """SKU manual é mantido se fornecido."""
        item = ItemFactory(sku="CUSTOM-001")
        assert item.sku == "CUSTOM-001"

    def test_current_stock_property(self):
        item = ItemFactory(quantity=50)
        assert item.current_stock == 50
        assert "[" in str(item) and "]" in str(item)


@pytest.mark.django_db
class TestShipmentModel:

    def test_shipment_creation(self):
        shipment = ShipmentFactory()
        assert shipment.carrier.partner_type == "CARRIER"
        assert shipment.route is not None
        assert str(shipment.carrier.name) in str(shipment)

    def test_shipment_without_route(self):
        shipment = ShipmentFactory(route=None)
        assert "Sem rota" in str(shipment)


@pytest.mark.django_db
class TestOrderModels:

    def test_inbound_order_creation(self):
        order = InboundOrderFactory(order_type="PURCHASE")
        assert order.get_order_type_display() == "Compra"
        assert str(order) == f"Compra - {order.order_number}"

    def test_outbound_order_creation(self):
        order = OutboundOrderFactory(order_type="SALE")
        assert order.get_order_type_display() == "Venda"
        assert str(order) == f"Venda - {order.order_number}"

    def test_inbound_order_item_creation(self):
        item = ItemFactory(sku="SKU-IN-001")
        order_item = InboundOrderItemFactory(
            item=item, quantity=Decimal("10.000"), cost_price=Decimal("5.00")
        )
        assert str(order_item) == "SKU-IN-001 - 10.000 @ 5.00"

    def test_outbound_order_item_creation(self):
        item = ItemFactory(sku="SKU-OUT-001")
        order_item = OutboundOrderItemFactory(
            item=item, quantity=Decimal("5.000"), sale_price=Decimal("15.00")
        )
        assert str(order_item) == "SKU-OUT-001 - 5.000 @ 15.00"

    def test_order_with_shipment(self):
        shipment = ShipmentFactory()
        inbound = InboundOrderFactory(shipment=shipment)
        assert inbound.shipment == shipment
        assert inbound.shipment.carrier.partner_type == "CARRIER"


@pytest.mark.django_db
@pytest.mark.signals
class TestStockSignals:

    def test_inbound_signal_updates_stock(self):
        """Signal de entrada deve somar quantidade ao estoque."""
        item = ItemFactory(sku="SIG-IN-001", quantity=Decimal("100.000"))
        InboundOrderItemFactory(
            item=item,
            quantity=Decimal("50.000"),
            cost_price=Decimal("10.00"),
        )
        item.refresh_from_db()
        assert item.quantity == Decimal("150.000")

    def test_outbound_signal_updates_stock(self):
        """Signal de saída deve subtrair quantidade do estoque."""
        item = ItemFactory(sku="SIG-OUT-001", quantity=Decimal("100.000"))
        OutboundOrderItemFactory(
            item=item,
            quantity=Decimal("30.000"),
            sale_price=Decimal("20.00"),
        )
        item.refresh_from_db()
        assert item.quantity == Decimal("70.000")

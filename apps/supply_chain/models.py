from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from apps.infrastructure.models import TenantAwareModel


class Partner(TenantAwareModel):
    """
    Entidade unificada para Fornecedores, Clientes (Órgãos) e Transportadoras.
    No B2G, um fornecedor também pode ser um parceiro em consórcio.
    """

    TYPE_CHOICES = (
        ("SUPPLIER", "Fornecedor"),
        ("CUSTOMER", "Cliente (Órgão)"),
        ("CARRIER", "Transportadora"),
        ("BOTH", "Ambos"),
    )

    name = models.CharField(
        "Razão Social",
        max_length=255,
    )
    cnpj_cpf = models.CharField(
        "CNPJ/CPF",
        max_length=14,
        unique=True,
    )
    partner_type = models.CharField(
        "Tipo de Parceiro",
        max_length=20,
        choices=TYPE_CHOICES,
    )
    phone = models.CharField(
        "Telefone",
        max_length=50,
        blank=True,
        null=True,
    )
    # Campo específico para B2G: Score de Pagador
    credit_score = models.IntegerField(
        "Score de Pagador (0-100)",
        default=100,
        help_text="Para órgãos públicos, indica histórico de atraso em empenhos.",  # noqa: E501
    )

    def __str__(self):
        return f"{self.name} [{self.get_partner_type_display()}]"

    class Meta:
        verbose_name = "Parceiro"
        verbose_name_plural = "Parceiros"


class Address(TenantAwareModel):
    partner = models.ForeignKey(
        Partner,
        on_delete=models.CASCADE,
        related_name="addresses",
        verbose_name="Parceiro",
    )
    street = models.CharField("Logradouro", max_length=255)
    number = models.CharField("Número", max_length=50)
    complement = models.CharField(
        "Complemento", max_length=255, blank=True, null=True
    )
    neighborhood = models.CharField("Bairro", max_length=255)
    city = models.CharField("Cidade", max_length=255)
    state = models.CharField("Estado (UF)", max_length=2)
    zip_code = models.CharField("CEP", max_length=20)
    is_main = models.BooleanField("Principal", default=False)

    def __str__(self):
        return f"{self.street}, {self.number} - {self.city}/{self.state}"

    class Meta:
        verbose_name = "Endereço"
        verbose_name_plural = "Endereços"


class Contact(TenantAwareModel):
    partner = models.ForeignKey(
        Partner,
        on_delete=models.CASCADE,
        related_name="contacts",
        verbose_name="Parceiro",
    )
    name = models.CharField("Nome", max_length=255)
    email = models.EmailField("E-mail", blank=True, null=True)
    phone = models.CharField("Telefone", max_length=50, blank=True, null=True)
    role = models.CharField(
        "Cargo/Setor", max_length=100, blank=True, null=True
    )
    is_main = models.BooleanField("Principal", default=False)

    def __str__(self):
        return f"{self.name} ({self.role or 'Contato'})"

    class Meta:
        verbose_name = "Contato"
        verbose_name_plural = "Contatos"


class Route(TenantAwareModel):
    name = models.CharField(
        "Nome da Rota",
        max_length=255,
        help_text="Ex: Rota SP-Capital",
    )
    origin = models.CharField(
        "Origem", max_length=255, blank=True, null=True
    )
    destination = models.CharField(
        "Destino", max_length=255, blank=True, null=True
    )
    estimated_days = models.IntegerField(
        "Prazo Estimado (Dias)", blank=True, null=True
    )
    distance_km = models.DecimalField(
        "Distância (km)",
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Rota"
        verbose_name_plural = "Rotas"


class UnitOfMeasure(TenantAwareModel):
    """
    Unidade de Medida.
    """

    name = models.CharField(
        "Nome",
        max_length=255,
    )
    symbol = models.CharField(
        "Símbolo",
        max_length=5,
    )

    def __str__(self):
        return f"{self.name} [{self.symbol}]"

    class Meta:
        verbose_name = "Unidade de Medida"
        verbose_name_plural = "Unidades de Medida"


class ItemModelBrand(TenantAwareModel):
    """
    Marca do Produto.
    """

    name = models.CharField(
        "Nome",
        max_length=255,
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Marca de Item"
        verbose_name_plural = "Marcas de Itens"


class ItemModelCategory(TenantAwareModel):
    """
    Categoria do Produto.
    """

    name = models.CharField(
        "Nome",
        max_length=255,
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Categoria de Item"
        verbose_name_plural = "Categorias de Itens"


class ItemModel(TenantAwareModel):
    """
    O 'DNA' do Produto. Define se é Matéria-Prima ou Produto Final.
    Fundamental para indústria de condimentos (Densidade).
    """

    name = models.CharField(
        "Nome",
        max_length=255,
    )
    brand = models.ForeignKey(
        ItemModelBrand,
        verbose_name="Marca de Item",
        on_delete=models.PROTECT,
    )
    category = models.ForeignKey(
        ItemModelCategory,
        verbose_name="Categoria de Item",
        on_delete=models.PROTECT,
    )
    reference_price = models.DecimalField(
        "Preço de Referência (Última Compra)",
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Preço médio ponderado ou último preço de compra registrado.",
    )

    def __str__(self):
        return (
            f"[{self.brand.name}] [{self.category.name}] "
            f"{self.name}: {self.reference_price}"
        )

    class Meta:
        verbose_name = "Modelo de Item"
        verbose_name_plural = "Modelos de Itens"


class Item(TenantAwareModel):
    """
    O Produto físico no estoque, com SKU, preços, metrologia e controle.
    O SKU é gerado automaticamente se não fornecido.
    """

    ITEM_TYPES = (
        ("ASSET", "Ativo"),
        ("CONSUMABLE", "Consumo"),
        ("RAW_MATERIAL", "Insumo"),
        ("FINAL_PRODUCT", "Produto"),
    )

    # Prefixos para geração automática de SKU
    ITEM_TYPE_PREFIXES = {
        "ASSET": "ATV",
        "CONSUMABLE": "CON",
        "RAW_MATERIAL": "INS",
        "FINAL_PRODUCT": "PRD",
    }

    sku = models.CharField(
        "SKU",
        max_length=50,
        db_index=True,
        blank=True,
        help_text="Gerado automaticamente se deixado em branco.",
    )
    name = models.CharField(
        "Nome",
        max_length=255,
    )
    item_model = models.ForeignKey(
        ItemModel,
        verbose_name="Modelo de Item",
        on_delete=models.PROTECT,
    )
    item_type = models.CharField(
        "Tipo de Item",
        max_length=20,
        choices=ITEM_TYPES,
    )
    cost_price = models.DecimalField(
        "Preço de Custo",
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    sale_price = models.DecimalField(
        "Preço de Venda",
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    serial_number = models.CharField(
        "Número de Série",
        max_length=50,
        unique=True,
        blank=True,
        null=True,
    )
    batch_number = models.CharField(
        "Número do Lote",
        max_length=50,
        blank=True,
        null=True,
    )
    # Fiscal e Financeiro
    ncm = models.CharField(
        "NCM",
        max_length=8,
        help_text="Obrigatório para NFe",
    )
    # Metrologia (Crítico para Condimentos)
    unit_measure = models.ForeignKey(
        UnitOfMeasure,
        verbose_name="Unidade de Medida",
        on_delete=models.PROTECT,
    )
    density = models.DecimalField(
        "Densidade (kg/L)",
        max_digits=10,
        decimal_places=4,
        default=1.0000,
        help_text="Usado para converter compras em Litros para estoque em Kg.",
    )
    # Controle de Estoque
    min_stock_level = models.DecimalField(
        "Nível Mínimo de Estoque",
        max_digits=12,
        decimal_places=3,
        default=0,
    )
    quantity = models.DecimalField(
        "Quantidade em Estoque",
        max_digits=12,
        decimal_places=3,
        default=0,
    )

    @property
    def current_stock(self):
        return self.quantity  # Alias para compatibilidade

    def generate_sku(self):
        """
        Gera SKU automaticamente no formato:
        {TIPO(3)}-{MARCA(3)}-{CAT(3)}-{SEQ(4)}
        Exemplo: PRD-PAL-MOL-0001
        """
        prefix = self.ITEM_TYPE_PREFIXES.get(self.item_type, "ITM")

        brand_code = slugify(self.item_model.brand.name)[:3].upper()
        cat_code = slugify(self.item_model.category.name)[:3].upper()

        # Conta itens existentes com o mesmo prefixo para sequencial
        existing_count = (
            Item.unscoped.filter(
                tenant=self.tenant,
                sku__startswith=f"{prefix}-{brand_code}-{cat_code}-",
            ).count()
            + 1
        )

        return f"{prefix}-{brand_code}-{cat_code}-{existing_count:04d}"

    def save(self, *args, **kwargs):
        if not self.sku:
            self.sku = self.generate_sku()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.sku}] {self.name}"

    class Meta:
        unique_together = ("tenant", "sku")
        verbose_name = "Item"
        verbose_name_plural = "Itens"


class Packaging(TenantAwareModel):
    """
    Especificação de uma embalagem de transporte ou armazenamento.
    Guarda as dimensões fixas daquela embalagem.
    """

    name = models.CharField(
        "Nome da Embalagem",
        max_length=255,
        help_text="Ex: Caixa Padrão P, Saco de Ráfia 50kg",
    )
    length = models.DecimalField(
        "Comprimento (cm)", max_digits=10, decimal_places=2, default=0
    )
    width = models.DecimalField(
        "Largura (cm)", max_digits=10, decimal_places=2, default=0
    )
    height = models.DecimalField(
        "Altura (cm)", max_digits=10, decimal_places=2, default=0
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Embalagem"
        verbose_name_plural = "Embalagens"


class ItemVolume(TenantAwareModel):
    """
    Volume(s) logístico(s) contidos em um Item.
    Um Item pode possuir múltiplos volumes.
    Cada volume usa N embalagens de um tipo.
    """

    item = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        related_name="volumes",
        verbose_name="Item",
    )
    packaging = models.ForeignKey(
        Packaging,
        on_delete=models.PROTECT,
        verbose_name="Embalagem",
    )
    quantity = models.DecimalField(
        "Quantidade de Embalagens",
        max_digits=12,
        decimal_places=3,
        default=1,
    )
    gross_weight = models.DecimalField(
        "Peso Bruto Total (kg)",
        max_digits=10,
        decimal_places=3,
        default=0,
        help_text="Peso total com embalagem.",
    )
    net_weight = models.DecimalField(
        "Peso Líquido Total (kg)",
        max_digits=10,
        decimal_places=3,
        default=0,
        help_text="Quantidade real do conteúdo/insumo.",
    )

    def __str__(self):
        return f"{self.item.sku} - {self.quantity}x {self.packaging.name}"

    class Meta:
        verbose_name = "Volume do Item"
        verbose_name_plural = "Volumes dos Itens"


class ItemFile(TenantAwareModel):
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    name = models.CharField(
        "Nome",
        max_length=255,
    )
    file = models.FileField(
        "Arquivo",
        upload_to="item_files/",
    )

    def __str__(self):
        return f"[{self.item.name}] {self.name}"

    class Meta:
        verbose_name = "Arquivo de Item"
        verbose_name_plural = "Arquivos de Itens"


class Shipment(TenantAwareModel):
    """
    Pacote de Entrega — encapsula toda a informação logística
    de uma movimentação (transportadora, rota, frete, rastreio).
    Desacoplado das Orders para evitar ambiguidade de FKs.
    """

    carrier = models.ForeignKey(
        Partner,
        on_delete=models.PROTECT,
        related_name="shipments_as_carrier",
        verbose_name="Transportadora",
        limit_choices_to={"partner_type__in": ["CARRIER", "BOTH"]},
    )
    route = models.ForeignKey(
        Route,
        on_delete=models.SET_NULL,
        verbose_name="Rota",
        blank=True,
        null=True,
    )
    freight_value = models.DecimalField(
        "Valor do Frete",
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    tracking_code = models.CharField(
        "Código de Rastreio",
        max_length=100,
        blank=True,
        null=True,
    )
    notes = models.TextField(
        "Observações",
        blank=True,
    )

    def __str__(self):
        route_name = self.route.name if self.route else "Sem rota"
        return f"{self.carrier.name} - {route_name}"

    class Meta:
        verbose_name = "Entrega"
        verbose_name_plural = "Entregas"


class InboundOrder(TenantAwareModel):
    """
    Representa a entrada física de mercadoria no estoque.
    Pode ser uma Compra, Transferência ou Ajuste.
    """

    ORDER_TYPES = (
        ("PURCHASE", "Compra"),
        ("TRANSFER", "Transferência"),
        ("ADJUSTMENT", "Ajuste"),
    )

    order_number = models.CharField(
        "Número da Entrada",
        max_length=50,
        unique=True,
        help_text="Ex: Nota Fiscal ou Ordem de Transferência.",
    )
    order_type = models.CharField(
        "Tipo de Entrada",
        max_length=20,
        choices=ORDER_TYPES,
        default="PURCHASE",
    )
    partner = models.ForeignKey(
        Partner,
        on_delete=models.PROTECT,
        related_name="inbound_orders",
        verbose_name="Parceiro/Fornecedor",
        limit_choices_to={
            "partner_type__in": ["SUPPLIER", "BOTH"],
        },
    )
    # Data em que a mercadoria fisicamente entrou no galpão
    received_date = models.DateTimeField(
        "Data de Recebimento",
        default=timezone.now,
    )
    # Referência fiscal (NFe, etc)
    invoice_number = models.CharField(
        "Número da Nota Fiscal",
        max_length=50,
        blank=True,
        null=True,
    )
    # Opcional: quem recebeu fisicamente
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="received_orders",
        verbose_name="Recebido por",
    )

    # Logística (via Shipment)
    shipment = models.ForeignKey(
        Shipment,
        on_delete=models.SET_NULL,
        verbose_name="Entrega",
        related_name="inbound_orders",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.get_order_type_display()} - {self.order_number}"

    class Meta:
        verbose_name = "Entrada de Estoque"
        verbose_name_plural = "Entradas de Estoque"
        ordering = ["-received_date"]


class InboundOrderItem(TenantAwareModel):
    """
    Item específico dentro de uma Entrada.
    """

    inbound_order = models.ForeignKey(
        InboundOrder,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Entrada",
    )
    item = models.ForeignKey(
        Item,
        on_delete=models.PROTECT,
        related_name="inbound_items",
        verbose_name="Item",
    )
    quantity = models.DecimalField(
        "Quantidade Recebida",
        max_digits=12,
        decimal_places=3,
    )
    cost_price = models.DecimalField(
        "Preço de Custo",
        max_digits=12,
        decimal_places=2,
        help_text="Preço de custo deste lote.",
    )
    # Lote (Batch) - Crucial para rastreabilidade e validade
    batch_number = models.CharField(
        "Lote",
        max_length=50,
        blank=True,
        null=True,
    )
    # Validade (Expiry Date) - Crucial para alimentos
    expiry_date = models.DateField(
        "Data de Validade",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.item.sku} - {self.quantity} @ {self.cost_price}"

    class Meta:
        verbose_name = "Item da Entrada"
        verbose_name_plural = "Itens da Entrada"


class OutboundOrder(TenantAwareModel):
    """
    Representa a saída física de mercadoria do estoque.
    Pode ser uma Venda, Transferência ou Ajuste.
    """

    ORDER_TYPES = (
        ("SALE", "Venda"),
        ("TRANSFER", "Transferência"),
        ("ADJUSTMENT", "Ajuste"),
    )

    order_number = models.CharField(
        "Número da Saída",
        max_length=50,
        unique=True,
        help_text="Ex: Nota Fiscal ou Ordem de Transferência.",
    )
    order_type = models.CharField(
        "Tipo de Saída",
        max_length=20,
        choices=ORDER_TYPES,
        default="SALE",
    )
    partner = models.ForeignKey(
        Partner,
        on_delete=models.PROTECT,
        related_name="outbound_orders",
        verbose_name="Parceiro/Cliente",
        limit_choices_to={
            "partner_type__in": ["CUSTOMER", "BOTH"],
        },
    )

    # Data em que a mercadoria fisicamente saiu do galpão
    shipped_date = models.DateTimeField(
        "Data de Envio",
        default=timezone.now,
    )

    # Referência fiscal (NFe, etc)
    invoice_number = models.CharField(
        "Número da Nota Fiscal",
        max_length=50,
        blank=True,
        null=True,
    )

    # Opcional: quem enviou fisicamente
    shipped_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shipped_orders",
        verbose_name="Enviado por",
    )

    # Logística (via Shipment)
    shipment = models.ForeignKey(
        Shipment,
        on_delete=models.SET_NULL,
        verbose_name="Entrega",
        related_name="outbound_orders",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.get_order_type_display()} - {self.order_number}"

    class Meta:
        verbose_name = "Saída de Estoque"
        verbose_name_plural = "Saídas de Estoque"
        ordering = ["-shipped_date"]


class OutboundOrderItem(TenantAwareModel):
    """
    Item específico dentro de uma Saída.
    """

    outbound_order = models.ForeignKey(
        OutboundOrder,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Saída",
    )
    item = models.ForeignKey(
        Item,
        on_delete=models.PROTECT,
        related_name="outbound_items",
        verbose_name="Item",
    )
    quantity = models.DecimalField(
        "Quantidade Enviada",
        max_digits=12,
        decimal_places=3,
    )
    sale_price = models.DecimalField(
        "Preço de Venda",
        max_digits=12,
        decimal_places=2,
        help_text="Preço de venda deste lote.",
    )
    # Lote (Batch) - Crucial para rastreabilidade
    batch_number = models.CharField(
        "Lote",
        max_length=50,
        blank=True,
        null=True,
    )
    # Validade (Expiry Date) - Crucial para alimentos
    expiry_date = models.DateField(
        "Data de Validade",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.item.sku} - {self.quantity} @ {self.sale_price}"

    class Meta:
        verbose_name = "Item da Saída"
        verbose_name_plural = "Itens da Saída"

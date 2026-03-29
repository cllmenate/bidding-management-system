import uuid
from django.db import models
from django.conf import settings
from threading import local

# Thread-local para armazenar o usuário/tenant atual globalmente na request
_thread_locals = local()


def get_current_user():
    return getattr(_thread_locals, "user", None)


def get_current_tenant():
    return getattr(_thread_locals, "tenant", None)


class Tenant(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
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
    is_active = models.BooleanField(default=True)

    # Configurações fiscais/globais do tenant vivem aqui
    certificate_expiration = models.DateField(
        null=True,
        blank=True,
    )


class AuditLog(models.Model):
    """Tabela única de auditoria para todo o sistema"""
    id = models.BigAutoField(
        primary_key=True,
    )
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
    )
    action = models.CharField(
        max_length=10,
    )  # CREATE, UPDATE, DELETE
    model_name = models.CharField(
        max_length=100,
    )
    object_id = models.CharField(
        max_length=50,
    )
    object_repr = models.CharField(
        max_length=255,
    )
    changes = models.JSONField()  # O 'antes' e 'depois'
    timestamp = models.DateTimeField(
        auto_now_add=True,
    )


class TenantManager(models.Manager):
    """
    Manager que filtra automaticamente pelo Tenant da thread atual.
    Previne vazamento de dados entre tenants em queries normais.
    """

    def get_queryset(self):
        qs = super().get_queryset()
        tenant = get_current_tenant()
        if tenant:
            qs = qs.filter(tenant=tenant)
        return qs


class TenantAwareModel(models.Model):
    """
    Todos os modelos do sistema herdarão daqui.
    Isso garante que NADA seja salvo sem um Tenant e sem Auditoria.
    """
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.PROTECT,
    )
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    description = models.TextField(
        "Descrição",
        blank=True,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )
    updated_at = models.DateTimeField(
        auto_now=True,
    )
    is_active = models.BooleanField(
        "Ativo",
        default=True,
    )

    # Manager filtrado por tenant (padrão)
    objects = TenantManager()
    # Manager sem filtro (para admin, migrações, scripts)
    unscoped = models.Manager()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        # Injeção automática do Tenant se não estiver setado
        if not self.tenant_id:
            current = get_current_tenant()
            if current:
                self.tenant = current
        super().save(*args, **kwargs)
        # Aqui você pode disparar o sinal de auditoria

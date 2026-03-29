from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Tenant


class UserTenantProfile(models.Model):
    """
    Perfil 1:1 que vincula cada User a um Tenant.
    Criado automaticamente via signal ao criar um User.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tenant_profile",
        verbose_name="Usuário",
    )
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.PROTECT,
        related_name="user_profiles",
        verbose_name="Tenant (Empresa)",
        null=True,
        blank=True,
        help_text="Empresa à qual este usuário pertence.",
    )

    def __str__(self):
        tenant_name = self.tenant.name if self.tenant else "Sem empresa"
        return f"{self.user.username} → {tenant_name}"

    class Meta:
        verbose_name = "Perfil de Tenant do Usuário"
        verbose_name_plural = "Perfis de Tenant dos Usuários"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_tenant_profile(sender, instance, created, **kwargs):
    """Cria ou atualiza o UserTenantProfile ao salvar User."""
    if created:
        UserTenantProfile.objects.create(user=instance)
    else:
        # Garante que o profile existe mesmo para users antigos
        UserTenantProfile.objects.get_or_create(user=instance)

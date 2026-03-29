from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model
from unfold.admin import ModelAdmin, TabularInline

from .models import Tenant, AuditLog
from .profiles import UserTenantProfile

User = get_user_model()


# ============================================================
# Base classes reutilizáveis para isolamento de tenant
# ============================================================

class TenantAwareModelAdmin(ModelAdmin):
    """
    ModelAdmin base para todos os models que herdam de TenantAwareModel.
    - Para não-superusers: campo tenant é EXCLUÍDO do form,
      e injetado no servidor via save_model().
    - Para superusers: campo tenant fica visível e editável.
    - Queryset filtrado pelo tenant do usuário logado.
    """

    def get_queryset(self, request):
        qs = self.model.unscoped.all()
        if not request.user.is_superuser:
            tenant = self._get_user_tenant(request)
            if tenant:
                qs = qs.filter(tenant=tenant)
        ordering = self.get_ordering(request)
        if ordering:
            qs = qs.order_by(*ordering)
        return qs

    def get_exclude(self, request, obj=None):
        exclude = list(super().get_exclude(request, obj) or [])
        if not request.user.is_superuser:
            if 'tenant' not in exclude:
                exclude.append('tenant')
        return exclude or None

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser and not obj.tenant_id:
            tenant = self._get_user_tenant(request)
            if tenant:
                obj.tenant = tenant
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for instance in instances:
            if hasattr(instance, 'tenant_id') and not instance.tenant_id:
                if not request.user.is_superuser:
                    tenant = self._get_user_tenant(request)
                    if tenant:
                        instance.tenant = tenant
                elif form.instance.tenant_id:
                    # Superuser: herda do objeto pai
                    instance.tenant = form.instance.tenant
            instance.save()
        formset.save_m2m()

    def _get_user_tenant(self, request):
        try:
            return request.user.tenant_profile.tenant
        except (AttributeError, UserTenantProfile.DoesNotExist):
            return getattr(request, 'tenant', None)


class TenantAwareTabularInline(TabularInline):
    """
    TabularInline base para models que herdam de TenantAwareModel.
    Esconde o campo tenant — ele será injetado pelo save_formset() do admin pai.
    """

    def get_exclude(self, request, obj=None):
        exclude = list(super().get_exclude(request, obj) or [])
        if not request.user.is_superuser:
            if 'tenant' not in exclude:
                exclude.append('tenant')
        return exclude or None


# ============================================================
# Admins de Infraestrutura
# ============================================================

class UserTenantProfileInline(admin.StackedInline):
    model = UserTenantProfile
    can_delete = False
    verbose_name = "Empresa (Tenant)"
    verbose_name_plural = "Empresa (Tenant)"
    fk_name = "user"
    extra = 0


class CustomUserAdmin(BaseUserAdmin):
    inlines = [UserTenantProfileInline]

    def get_inlines(self, request, obj=None):
        # Só mostra o inline de tenant para superusers
        if request.user.is_superuser:
            return [UserTenantProfileInline]
        return []


# Re-registrar o User com o admin customizado
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


@admin.register(Tenant)
class TenantAdmin(ModelAdmin):
    list_display = (
        'name',
        'cnpj_cpf',
        'is_active',
    )
    list_filter = (
        'is_active',
    )
    search_fields = (
        'name',
        'cnpj_cpf',
    )

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(AuditLog)
class AuditLogAdmin(ModelAdmin):
    list_display = (
        'timestamp',
        'user',
        'action',
        'model_name',
        'object_repr',
    )
    list_filter = (
        'action',
        'timestamp',
    )
    search_fields = (
        'user__username',
        'object_repr',
        'model_name',
    )
    readonly_fields = (
        'timestamp',
        'user',
        'action',
        'object_id',
    )
    date_hierarchy = 'timestamp'

    def has_module_permission(self, request):
        return request.user.is_superuser

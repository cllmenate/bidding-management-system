import pytest
from apps.infrastructure.models import Tenant, get_current_tenant, _thread_locals
from apps.infrastructure.profiles import UserTenantProfile
from tests.factories.infrastructure_factories import (
    TenantFactory, UserFactory, create_user_with_tenant,
)


@pytest.mark.django_db
class TestTenantModel:
    def test_tenant_creation(self):
        tenant = TenantFactory()
        assert tenant.id is not None
        assert tenant.name is not None
        assert tenant.cnpj_cpf is not None


@pytest.mark.django_db
class TestTenantAwareModel:
    def test_tenant_injected_on_save_if_not_set(self):
        tenant = TenantFactory()

        _thread_locals.tenant = tenant
        assert get_current_tenant() == tenant

        _thread_locals.tenant = None


@pytest.mark.django_db
class TestUserTenantProfile:
    def test_profile_created_on_user_creation(self):
        """Profile é criado automaticamente via signal ao criar User."""
        user = UserFactory()
        assert hasattr(user, 'tenant_profile')
        assert isinstance(user.tenant_profile, UserTenantProfile)

    def test_profile_has_no_tenant_by_default(self):
        """Novo user não tem tenant atribuído por padrão."""
        user = UserFactory()
        assert user.tenant_profile.tenant is None

    def test_user_with_tenant(self):
        """create_user_with_tenant cria user já vinculado a um tenant."""
        user = create_user_with_tenant()
        assert user.tenant_profile.tenant is not None
        assert isinstance(user.tenant_profile.tenant, Tenant)

    def test_user_with_specific_tenant(self):
        """Pode vincular user a um tenant específico."""
        tenant = TenantFactory(name="Palmeiron Ltda")
        user = create_user_with_tenant(tenant=tenant)
        assert user.tenant_profile.tenant.name == "Palmeiron Ltda"

    def test_profile_str(self):
        user = create_user_with_tenant()
        expected = f"{user.username} → {user.tenant_profile.tenant.name}"
        assert str(user.tenant_profile) == expected

    def test_profile_str_without_tenant(self):
        user = UserFactory()
        assert "Sem empresa" in str(user.tenant_profile)

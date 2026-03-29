import factory
from factory.django import DjangoModelFactory
from django.contrib.auth import get_user_model
from apps.infrastructure.models import Tenant, AuditLog
from apps.infrastructure.profiles import UserTenantProfile

User = get_user_model()


class TenantFactory(DjangoModelFactory):
    class Meta:
        model = Tenant

    name = factory.Faker('company')
    cnpj_cpf = factory.Faker('numerify', text='##############')
    is_active = True
    certificate_expiration = factory.Faker('future_date')


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ('username',)

    username = factory.Faker('user_name')
    email = factory.Faker('email')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    is_active = True


def create_user_with_tenant(tenant=None, **user_kwargs):
    """Helper para criar User já vinculado a um Tenant."""
    if tenant is None:
        tenant = TenantFactory()
    user = UserFactory(**user_kwargs)
    user.tenant_profile.tenant = tenant
    user.tenant_profile.save()
    return user


class AuditLogFactory(DjangoModelFactory):
    class Meta:
        model = AuditLog

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    action = 'CREATE'
    model_name = 'DummyModel'
    object_id = factory.Faker('uuid4')
    object_repr = 'Dummy Object'
    changes = factory.Dict({'field': ['old', 'new']})

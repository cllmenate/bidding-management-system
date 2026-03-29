from django.apps import AppConfig


class SupplyChainConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.supply_chain'

    def ready(self):
        import apps.supply_chain.signals  # noqa: F401

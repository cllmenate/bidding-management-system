from .models import Tenant, _thread_locals


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tenant = None

        # 1. API: Header X-Tenant-ID (prioridade máxima)
        tenant_id = request.headers.get('X-Tenant-ID')
        if tenant_id:
            try:
                tenant = Tenant.objects.get(id=tenant_id)
            except Tenant.DoesNotExist:
                pass

        # 2. Sessão Web: Resolve via UserTenantProfile do User logado
        if not tenant and hasattr(request, 'user') and request.user.is_authenticated:
            try:
                profile = request.user.tenant_profile
                if profile.tenant:
                    tenant = profile.tenant
            except AttributeError:
                pass  # User sem profile (edge case)

        if tenant:
            request.tenant = tenant
            _thread_locals.tenant = tenant

        _thread_locals.user = getattr(request, 'user', None)

        response = self.get_response(request)

        # Limpeza da thread
        _thread_locals.tenant = None
        _thread_locals.user = None

        return response

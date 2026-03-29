import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from tests.factories.infrastructure_factories import UserFactory


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
class TestAuthenticationViews:

    def test_custom_token_obtain_pair(self, api_client):
        # Cria usuário
        user = UserFactory(username="admin_test")
        user.set_password("senha_segura123")
        user.save()

        # URL correspondente via reverse
        url = reverse('token_obtain_pair')

        response = api_client.post(url, {
            'username': 'admin_test',
            'password': 'senha_segura123'
        })

        assert response.status_code == 200
        assert 'access' in response.data
        assert 'refresh' in response.data

    def test_custom_token_refresh(self, api_client):
        user = UserFactory(username="admin_refresh")
        user.set_password("senha_segura123")
        user.save()

        # Primeiro obtemos o refresh token
        url_obtain = reverse('token_obtain_pair')
        response = api_client.post(url_obtain, {
            'username': 'admin_refresh',
            'password': 'senha_segura123'
        })
        assert response.status_code == 200
        refresh_token = response.data['refresh']

        # Agora refreshemos o token
        url_refresh = reverse('token_refresh')
        refresh_response = api_client.post(url_refresh, {
            'refresh': refresh_token
        })

        assert refresh_response.status_code == 200
        assert 'access' in refresh_response.data

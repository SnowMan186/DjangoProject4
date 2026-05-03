import pytest
from rest_framework.test import APIClient

@pytest.fixture
def api_client():
    """Фикстура для клиента API."""
    return APIClient()

@pytest.fixture
def user_payload():
    """Данные пользователя для получения токена."""
    return {
        'username': 'testuser',
        'password': 'testpassword123',
    }
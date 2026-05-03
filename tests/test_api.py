import pytest
from rest_framework.authtoken.models import Token as AuthToken
from rest_framework.test import APIClient
from django.contrib.auth.models import User


@pytest.mark.django_db
def test_create_habit_with_token():
    """Тест: Создание привычки с токеном авторизации."""

    user = User.objects.create_user(username='testuser', password='testpassword123')

    token = AuthToken.objects.create(user=user)

    api_client = APIClient()
    api_client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)

    url = '/api/habits/'
    data = {
        "action": "API Тест",
        "time": "15:00:00",
        "periodicity": 3,
        "reward": "Успех",
        "execution_time": 120,
        "is_pleasant": False,
    }

    response = api_client.post(url, data, format='json')

    assert response.status_code == 201
    assert response.data['action'] == data['action']
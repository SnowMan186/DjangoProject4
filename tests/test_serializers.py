import pytest
from django.contrib.auth.models import User
from habits.serializers import HabitSerializer

@pytest.fixture
def user():
    return User.objects.create_user(username='testuser', password='testpass')

@pytest.mark.django_db
def test_serializer_valid_data(user):
    """Тест: Сериализатор принимает валидные данные."""
    data = {
        "action": "Пить воду",
        "time": "10:00:00",
        "periodicity": 1,
        "reward": "Здоровье",
        "execution_time": 15,
        "is_pleasant": False,
    }
    serializer = HabitSerializer(data=data, context={'request': None})
    assert serializer.is_valid(), serializer.errors
    habit = serializer.save(user=user)
    assert habit.action == "Пить воду"
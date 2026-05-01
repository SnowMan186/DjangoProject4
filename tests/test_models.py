import pytest
from django.contrib.auth.models import User
from habits.models import Habit


@pytest.fixture
def user():
    return User.objects.create_user(username='testuser', password='testpass')


@pytest.mark.django_db
def test_valid_habit_creation(user):
    """Тест: Полезная привычка с вознаграждением создается успешно."""
    habit = Habit.objects.create(
        user=user,
        action="Сделать зарядку",
        time="07:00:00",
        periodicity=1,
        reward="Кофе",
        execution_time=60,
        is_pleasant=False,
    )
    assert habit.action == "Сделать зарядку"
    assert not habit.is_pleasant


@pytest.mark.django_db
def test_valid_habit_with_linked_habit(user):
    """Тест: Полезная привычка с связанной приятной привычкой создается успешно."""
    # Создаем приятную привычку
    pleasant_habit = Habit.objects.create(
        user=user,
        action="Принять ванну",
        time="21:00:00",
        execution_time=15,
        is_pleasant=True,
    )

    # Создаем полезную, привязывая к приятной
    good_habit = Habit.objects.create(
        user=user,
        action="Почитать книгу",
        time="20:30:00",
        periodicity=2,
        related_habit=pleasant_habit,
        execution_time=30,
        is_pleasant=False,
    )
    assert good_habit.related_habit == pleasant_habit


@pytest.mark.django_db
def test_validation_both_reward_and_link(user):
    """Тест: Валидация не дает создать привычку с обоими полями (reward + linked)."""
    pleasant_habit = Habit.objects.create(
        user=user, action="Ванна", time="21:00", execution_time=15, is_pleasant=True
    )

    with pytest.raises(Exception) as excinfo:
        Habit.objects.create(
            user=user,
            action="Ошибка",
            time="12:00",
            periodicity=1,
            reward="Торт",
            related_habit=pleasant_habit,
            execution_time=60,
            is_pleasant=False,
        )
    assert "одновременно" in str(excinfo.value)


@pytest.mark.django_db
def test_validation_pleasant_habit_with_reward(user):
    """Тест: Приятная привычка не может иметь вознаграждение."""
    with pytest.raises(Exception) as excinfo:
        Habit.objects.create(
            user=user,
            action="Ошибка",
            time="12:00",
            reward="Торт",
            execution_time=60,
            is_pleasant=True,
        )
    assert "не может" in str(excinfo.value)
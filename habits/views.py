from rest_framework import viewsets, permissions
from django_filters.rest_framework import DjangoFilterBackend
from .models import Habit
from .serializers import HabitSerializer
from .permissions import IsOwnerOrReadOnly
from .filters import HabitFilter
import logging
import json
import datetime
import pytz
from django_celery_beat.models import PeriodicTask, IntervalSchedule

logger = logging.getLogger(__name__)


class HabitViewSet(viewsets.ModelViewSet):
    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    filter_backends = [DjangoFilterBackend]
    filterset_class = HabitFilter

    def get_queryset(self):
        """Возвращает привычки только текущего пользователя."""
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """
        Сохраняет привычку и создает задачу для напоминания.
        """
        habit = serializer.save(user=self.request.user)

        schedule, created = IntervalSchedule.objects.get_or_create(
            every=habit.periodicity,
            period=IntervalSchedule.DAYS,
        )

        task_kwargs = json.dumps({
            'chat_id': 'REPLACE_WITH_REAL_CHAT_ID',
            'habit_id': habit.id
        })

        PeriodicTask.objects.create(
            interval=schedule,
            name=f'Reminder for habit {habit.id}',
            task='habits.tasks.send_telegram_reminder',  # Убедитесь, что имя совпадает с декоратором @shared_task!
            kwargs=task_kwargs,
            start_time=datetime.datetime.now(pytz.utc) + datetime.timedelta(minutes=1),
            enabled=True,
        )

class PublicHabitViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API для просмотра публичных привычек других пользователей.
    Доступно только аутентифицированным пользователям.
    """
    queryset = Habit.objects.filter(is_public=True)
    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated]
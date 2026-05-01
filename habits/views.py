from rest_framework import viewsets, permissions
from django_filters.rest_framework import DjangoFilterBackend
from .models import Habit
from .serializers import HabitSerializer
from .permissions import IsOwnerOrReadOnly
from .filters import HabitFilter
from .tasks import create_periodic_reminder
import logging

logger = logging.getLogger(__name__)


class HabitViewSet(viewsets.ModelViewSet):
    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    filter_backends = [DjangoFilterBackend]
    filterset_class = HabitFilter

    def get_queryset(self):
        user = self.request.user
        if self.action == 'list':
            public_habits = Habit.objects.filter(is_public=True)
            user_habits = Habit.objects.filter(user=user)
            return (public_habits | user_habits).distinct()
        return Habit.objects.filter(user=user)

    def perform_create(self, serializer):
        """
        Сохраняет привычку и создает задачу для напоминания.
        """
        habit = serializer.save(user=self.request.user)

        # Вызываем асинхронную задачу Celery для создания напоминания
        create_periodic_reminder.delay(habit.id)
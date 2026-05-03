from celery import shared_task
import datetime
import pytz
import json
import telegram_bot as telegram_bot
from django.conf import settings


@shared_task(name='send_telegram_reminder')
def send_telegram_reminder(habit_id, chat_id=None):
    """
    Задача для отправки напоминания.
    Принимает chat_id как именованный параметр из JSON-аргументов Celery Beat.
    """
    from habits.models import Habit  # Импорт внутри функции (лучшая практика)

    try:
        habit = Habit.objects.get(pk=habit_id)
        bot_token = settings.TELEGRAM_BOT_TOKEN

        if not bot_token or not chat_id:
            print(f"Не удалось отправить: нет токена или chat_id для привычки {habit_id}")
            return

        bot = telegram_bot.Bot(token=bot_token)  # Или Bot(token=bot_token), если импорт изменили
        bot.send_message(
            chat_id=chat_id,
            text=f'Напоминание: {habit.action} в {habit.time}',
        )
        print(f"Сообщение отправлено для привычки {habit_id}")

    except Habit.DoesNotExist:
        print(f"Привычка с id {habit_id} не найдена.")


@shared_task(name='create_periodic_reminder')
def create_periodic_reminder(habit_id):
    """
    Задача, которая создает периодическую запись в базе данных Celery Beat.
    Импорты моделей Celery Beat находятся ВНУТРИ функции.
    """
    try:
        from habits.models import Habit
        from django_celery_beat.models import PeriodicTask, IntervalSchedule  # <-- ИМПОРТ ПЕРЕМЕЩЕН СЮДА

        habit = Habit.objects.get(id=habit_id)

        # Создаем расписание (каждые N дней)
        schedule, created = IntervalSchedule.objects.get_or_create(
            every=habit.periodicity,
            period=IntervalSchedule.DAYS,
        )

        task_kwargs = {
            'chat_id': 'REPLACE_WITH_REAL_CHAT_ID',
            'habit_id': habit_id
        }

        # Создаем периодическую задачу
        PeriodicTask.objects.create(
            interval=schedule,
            name=f'Reminder for habit {habit.id}',
            task='habits.tasks.send_telegram_reminder',
            kwargs=json.dumps(task_kwargs),  # Передаем аргументы как JSON-строку
            start_time=datetime.datetime.now(pytz.utc) + datetime.timedelta(minutes=1),
            enabled=True,
            one_off=False,
        )

    except Exception as e:
        print(f"Ошибка при создании периодической задачи: {e}")
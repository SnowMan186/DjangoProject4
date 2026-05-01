from celery import shared_task
import datetime
import pytz
import json
from rest_framework import settings
from telegram import Bot


@shared_task(name='send_telegram_reminder')
def send_telegram_reminder(habit_id, kwargs=None):
    """
    Задача, которая отправляет само напоминание пользователю.
    """
    try:
        from habits.models import Habit  # Импорт модели здесь
        habit = Habit.objects.get(id=habit_id)

        bot_token = settings.TELEGRAM_BOT_TOKEN
        chat_id = kwargs.get('chat_id')

        if bot_token and chat_id:
            bot = Bot(token=bot_token)
            message_text = f"⏰ Напоминание: {habit.action} в {habit.time}!"
            bot.send_message(chat_id=chat_id, text=message_text)
            print(f"Сообщение отправлено в Telegram для привычки {habit.id}")
        else:
            print("Не удалось отправить сообщение: не указан TELEGRAM_BOT_TOKEN или chat_id.")

    except Exception as e:
        print(f"Ошибка при отправке сообщения в Telegram: {e}")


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
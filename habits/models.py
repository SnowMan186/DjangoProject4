from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


def validate_time(value):
    if value > 120:
        raise ValidationError('Время на выполнение не должно превышать 120 секунд.')


def validate_periodicity(value):
    if value < 1 or value > 7:
        raise ValidationError('Периодичность должна быть от 1 до 7 дней.')


class Habit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='habits')
    action = models.CharField(max_length=255)
    place = models.CharField(max_length=255, blank=True)
    time = models.TimeField()
    is_pleasant = models.BooleanField(default=False)
    related_habit = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        limit_choices_to={'is_pleasant': True},
        related_name='linked_habits'
    )
    periodicity = models.PositiveIntegerField(default=1, validators=[validate_periodicity])
    reward = models.CharField(max_length=255, blank=True)
    execution_time = models.PositiveIntegerField(validators=[validate_time])
    is_public = models.BooleanField(default=False)

    def clean(self):
        if self.is_pleasant and (self.related_habit or self.reward):
            raise ValidationError("У приятной привычки не может быть вознаграждения или связанной привычки.")
        if self.related_habit and self.reward:
            raise ValidationError("Нельзя одновременно указывать и связанную привычку, и вознаграждение.")
        if not self.is_pleasant and not self.related_habit and not self.reward:
            raise ValidationError(
                "У полезной привычки должно быть либо вознаграждение, либо связанная приятная привычка.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.action} ({self.user.username})"
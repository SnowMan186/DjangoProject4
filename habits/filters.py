import django_filters
from .models import Habit


class HabitFilter(django_filters.FilterSet):
    is_public = django_filters.BooleanFilter(field_name='is_public')

    class Meta:
        model = Habit
        fields = ['is_public']
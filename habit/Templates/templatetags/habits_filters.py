from django import template

register = template.Library()

@register.filter
def get_habit_log(logs, habit_id):
    """
    Retorna o log de hábito correspondente ao habit_id, ou None se não existir.
    logs: queryset ou lista de HabitLog
    habit_id: id do hábito
    """
    for log in logs:
        if log.habit.id == habit_id:
            return log
    return None

# habit/admin.py  # ← SINGULAR
from django.contrib import admin
from .models import Habit, HabitLog

@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'frequency', 'is_active', 'created_at')
    list_filter = ('is_active', 'frequency')
    search_fields = ('name', 'user__username')

@admin.register(HabitLog)
class HabitLogAdmin(admin.ModelAdmin):
    list_display = ('habit', 'date', 'status', 'value')
    list_filter = ('status', 'date')
    search_fields = ('habit__name', 'notes')
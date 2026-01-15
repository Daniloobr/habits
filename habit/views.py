# habit/views.py
from datetime import timedelta
from django.views import View
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.db import models
from django.contrib import messages
from .models import Habit, HabitLog, Category

class DashboardView(LoginRequiredMixin, View):
    template_name = 'habit/dashboard.html'

    def get(self, request):
        user = request.user
        today = timezone.localdate()

        habits = Habit.objects.filter(
            user=user,
            is_active=True
        ).select_related('category')

        # Calculate stats
        total_habits = habits.count()
        
        # Current streak (days in a row with at least one completion)
        current_streak = 0
        check_date = today
        while True:
            day_logs = HabitLog.objects.filter(
                user=user,
                date=check_date,
                status='completed'
            )
            if day_logs.exists():
                current_streak += 1
                check_date -= timedelta(days=1)
            else:
                break
        
        # Today's completion percentage
        habits_for_today = [
            h for h in habits
            if getattr(h, today.strftime('%A').lower(), False)
        ]
        completed_today = HabitLog.objects.filter(
            user=user,
            date=today,
            habit__in=habits_for_today,
            status='completed'
        ).count()
        
        today_completion = int((completed_today / len(habits_for_today)) * 100) if habits_for_today else 0
        
        # Total points
        total_points = HabitLog.objects.filter(
            user=user,
            status='completed'
        ).aggregate(total=models.Sum('habit__points'))['total'] or 0
        
        # Heatmap data (last 180 days)
        days = []
        for i in range(180):
            day = today - timedelta(days=i)
            weekday = day.weekday()
            
            valid_habits = [
                h for h in habits
                if getattr(h, day.strftime('%A').lower(), False)
            ]
            
            total = len(valid_habits)
            completed = HabitLog.objects.filter(
                user=user,
                date=day,
                habit__in=valid_habits,
                status__in=['completed', 'partial']
            ).count()
            
            percent = int((completed / total) * 100) if total else 0
            
            level = (
                4 if percent >= 90 else
                3 if percent >= 60 else
                2 if percent >= 30 else
                1 if percent > 0 else
                0
            )
            
            days.append({
                "date": day,
                "percent": percent,
                "level": level,
                "is_today": day == today,
                "count": completed
            })

        # Mark habits completed today
        today_completed_habit_ids = HabitLog.objects.filter(
            user=user,
            date=today,
            status='completed'
        ).values_list('habit_id', flat=True)
        
        for habit in habits:
            habit.completed_today = habit.id in today_completed_habit_ids
            # Add calculated fields for display
            habit.current_streak = self._calculate_habit_streak(habit)
            habit.best_streak = self._calculate_best_streak(habit)
            habit.completion_rate = self._calculate_completion_rate(habit)
            habit.total_completions = HabitLog.objects.filter(
                habit=habit,
                status='completed'
            ).count()

        context = {
            'habits': habits,
            'days': list(reversed(days)),
            'today': today,
            'current_streak': current_streak,
            'today_completion': today_completion,
            'total_points': total_points,
            'total_habits': total_habits,
        }

        return render(request, self.template_name, context)
    
    def _calculate_habit_streak(self, habit):
        """Calculate current streak for a specific habit"""
        streak = 0
        date = timezone.localdate()
        
        while True:
            log = HabitLog.objects.filter(
                habit=habit,
                date=date,
                status='completed'
            ).first()
            
            if log:
                streak += 1
                date -= timedelta(days=1)
            else:
                break
        
        return streak
    
    def _calculate_best_streak(self, habit):
        """Calculate best streak for a habit"""
        logs = HabitLog.objects.filter(
            habit=habit,
            status='completed'
        ).order_by('date')
        
        best = 0
        current = 0
        last_date = None
        
        for log in logs:
            if last_date and (log.date - last_date).days == 1:
                current += 1
            else:
                current = 1
            
            best = max(best, current)
            last_date = log.date
        
        return best
    
    def _calculate_completion_rate(self, habit):
        """Calculate completion rate for a habit"""
        total_days = HabitLog.objects.filter(
            habit=habit
        ).count()
        
        completed = HabitLog.objects.filter(
            habit=habit,
            status='completed'
        ).count()
        
        return int((completed / total_days) * 100) if total_days else 0

class HabitToggleView(LoginRequiredMixin, View):
    def post(self, request, habit_id):
        habit = get_object_or_404(
            Habit,
            id=habit_id,
            user=request.user,
            is_active=True
        )
        
        today = timezone.localdate()
        
        log, created = HabitLog.objects.get_or_create(
            habit=habit,
            user=request.user,
            date=today,
            defaults={'status': 'completed', 'completed_at': timezone.now()}
        )
        
        if not created:
            if log.status == 'completed':
                log.status = 'failed'
                log.completed_at = None
            else:
                log.status = 'completed'
                log.completed_at = timezone.now()
        
        log.save()
        
        # Recalculate today's completion
        habits_for_today = Habit.objects.filter(
            user=request.user,
            is_active=True,
            **{today.strftime('%A').lower(): True}
        )
        
        completed_today = HabitLog.objects.filter(
            user=request.user,
            date=today,
            habit__in=habits_for_today,
            status='completed'
        ).count()
        
        today_completion = int((completed_today / habits_for_today.count()) * 100) if habits_for_today else 0
        
        return JsonResponse({
            'success': True,
            'completed': log.status == 'completed',
            'progress_percentage': today_completion,
        })

class HabitCreateView(LoginRequiredMixin, CreateView):
    model = Habit
    fields = [
        'name', 'description', 'category', 'color',
        'frequency', 'difficulty', 'points', 'target_value', 
        'target_unit', 'monday', 'tuesday', 'wednesday', 
        'thursday', 'friday', 'saturday', 'sunday',
        'preferred_time', 'is_active'
    ]
    template_name = 'habit/create_habit.html'
    success_url = reverse_lazy('habit:dashboard')
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Limit categories to user's categories
        form.fields['category'].queryset = Category.objects.filter(user=self.request.user)
        return form
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Hábito criado com sucesso! 🎉')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor, corrija os erros abaixo.')
        return super().form_invalid(form)
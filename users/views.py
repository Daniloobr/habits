# users/views.py

from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import (
    CreateView,
    UpdateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
)
from django.utils import timezone
from django.db.models import Q

from .forms import UserRegistrationForm, UserProfileForm
from habit.models import Habit, HabitLog  # Importar models do app habit

User = get_user_model()

# ======================
# VIEWS PÚBLICAS
# ======================

class UserRegisterView(CreateView):
    model = User
    form_class = UserRegistrationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:tela_inicial')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Conta criada com sucesso!')
        return response


class UserLoginView(LoginView):
    template_name = 'users/login.html'
    
    def get_success_url(self):
        messages.success(
            self.request,
            f'Bem-vindo, {self.request.user.username}!'
        )
        return reverse_lazy('users:tela_inicial')


class UserLogoutView(LogoutView):
    next_page = reverse_lazy('users:login')

    def dispatch(self, request, *args, **kwargs):
        messages.info(request, 'Você saiu da sua conta.')
        return super().dispatch(request, *args, **kwargs)


# ======================
# VIEWS PROTEGIDAS
# ======================

class UserHomeView(LoginRequiredMixin, TemplateView):
    template_name = 'users/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['today'] = timezone.now()
        context['username'] = self.request.user.username
        return context


class UserTelaInicialView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'users/tela_inicial.html'
    context_object_name = 'usuario'
    
    def get_object(self):
        return self.request.user
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        today = timezone.localdate()
        
        # Buscar hábitos ativos do usuário
        habits = Habit.objects.filter(
            user=user,
            is_active=True
        )
        
        # Verificar quais hábitos são para hoje
        weekday = today.weekday()
        day_map = {
            0: 'monday',
            1: 'tuesday', 
            2: 'wednesday',
            3: 'thursday',
            4: 'friday',
            5: 'saturday',
            6: 'sunday'
        }
        today_field = day_map.get(weekday, 'monday')
        
        # Hábitos que devem ser feitos hoje
        today_filter = {today_field: True}
        habits_today = habits.filter(**today_filter)
        
        # Buscar logs de hoje
        today_logs = HabitLog.objects.filter(
            user=user,
            date=today
        ).select_related('habit')
        
        # Hábitos concluídos hoje
        completed_today_ids = today_logs.filter(
            status='completed'
        ).values_list('habit_id', flat=True)
        
        completed_today = habits_today.filter(id__in=completed_today_ids)
        
        # Hábitos pendentes hoje (não concluídos)
        pending_today = habits_today.exclude(id__in=completed_today_ids)
        
        # Estatísticas
        total_habits_today = habits_today.count()
        completed_count = completed_today.count()
        pending_count = pending_today.count()
        
        # Calcular progresso
        progress = 0
        if total_habits_today > 0:
            progress = int((completed_count / total_habits_today) * 100)
        
        # Heatmap data (simplificado para últimos 30 dias)
        heatmap_data = []
        for i in range(30):
            day = today - timezone.timedelta(days=i)
            day_weekday = day.weekday()
            day_field = day_map.get(day_weekday, 'monday')
            
            day_filter = {day_field: True}
            habits_for_day = habits.filter(**day_filter)
            
            if habits_for_day.exists():
                completed_for_day = HabitLog.objects.filter(
                    user=user,
                    date=day,
                    habit__in=habits_for_day,
                    status='completed'
                ).count()
                
                percent = int((completed_for_day / habits_for_day.count()) * 100) if habits_for_day.count() > 0 else 0
                
                level = (
                    4 if percent >= 90 else
                    3 if percent >= 60 else
                    2 if percent >= 30 else
                    1 if percent > 0 else
                    0
                )
            else:
                level = 0
            
            heatmap_data.append({
                'date': day,
                'level': level
            })
        
        context.update({
            'today': today,
            'habits_today': habits_today,
            'completed_today': completed_today,
            'pending_today': pending_today,
            'total_habits_today': total_habits_today,
            'completed_count': completed_count,
            'pending_count': pending_count,
            'progress': progress,
            'heatmap_data': reversed(heatmap_data),
            'weekday_name': today.strftime('%A'),  # Nome do dia da semana
            'greeting': self._get_greeting(),
        })
        return context
    
    def _get_greeting(self):
        """Retorna saudação baseada no horário"""
        hour = timezone.now().hour
        
        if hour < 12:
            return "Bom dia"
        elif hour < 18:
            return "Boa tarde"
        else:
            return "Boa noite"


class UserProfileView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'users/profile.html'
    context_object_name = 'usuario'

    def get_object(self):
        return self.request.user
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        today = timezone.now()
        
        # Adicionar estatísticas do perfil
        from habit.models import Habit, HabitLog
        
        total_habits = Habit.objects.filter(user=user, is_active=True).count()
        total_completed = HabitLog.objects.filter(
            user=user, 
            status='completed'
        ).count()
        
        # Calcular melhor sequência (simplificado)
        streak = 0
        current_date = timezone.localdate()
        while True:
            day_completed = HabitLog.objects.filter(
                user=user,
                date=current_date,
                status='completed'
            ).exists()
            
            if not day_completed:
                break
            
            streak += 1
            current_date -= timezone.timedelta(days=1)
        
        context.update({
            'today': today,
            'total_habits': total_habits,
            'total_completed': total_completed,
            'current_streak': streak,
            'member_since': user.date_joined.strftime('%d/%m/%Y'),
        })
        return context


class UserUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = 'users/update.html'

    def get_object(self):
        return self.request.user

    def get_success_url(self):
        messages.success(self.request, 'Perfil atualizado com sucesso!')
        return reverse_lazy('users:profile')


class UserDeleteView(LoginRequiredMixin, DeleteView):
    model = User
    template_name = 'users/delete_confirm.html'
    success_url = reverse_lazy('users:login')

    def get_object(self):
        return self.request.user

    def delete(self, request, *args, **kwargs):
        messages.info(request, 'Sua conta foi deletada.')
        return super().delete(request, *args, **kwargs)


# ======================
# VIEW ADMIN
# ======================

class UserListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = User
    template_name = 'users/list.html'
    context_object_name = 'usuarios'

    def test_func(self):
        return self.request.user.is_superuser
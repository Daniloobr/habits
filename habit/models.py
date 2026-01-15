from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.utils import timezone

User = get_user_model()


# ==================== CATEGORIAS ====================
class Category(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='categories'
    )
    name = models.CharField(_('Nome'), max_length=100)
    color = models.CharField(_('Cor'), max_length=7, default='#3B82F6')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Categoria')
        verbose_name_plural = _('Categorias')
        ordering = ['name']
        unique_together = ['user', 'name']

    def __str__(self):
        return self.name


# ==================== HÁBITOS ====================
class Habit(models.Model):

    COLOR_CHOICES = [
        ('#9be9a8', 'Verde claro'),
        ('#40c463', 'Verde'),
        ('#30a14e', 'Verde escuro'),
        ('#216e39', 'Verde muito escuro'),
        ('#ebedf0', 'Cinza'),
    ]

    FREQUENCY_CHOICES = [
        ('daily', _('Diário')),
        ('weekly', _('Semanal')),
        ('monthly', _('Mensal')),
    ]

    DIFFICULTY_CHOICES = [
        ('easy', _('Fácil')),
        ('medium', _('Médio')),
        ('hard', _('Difícil')),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='habits'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='habits'
    )

    name = models.CharField(_('Nome'), max_length=100)
    description = models.TextField(_('Descrição'), blank=True)

    color = models.CharField(
        _('Cor'),
        max_length=7,
        choices=COLOR_CHOICES,
        default='#9be9a8'
    )

    frequency = models.CharField(
        _('Frequência'),
        max_length=20,
        choices=FREQUENCY_CHOICES,
        default='daily'
    )

    difficulty = models.CharField(
        _('Dificuldade'),
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='medium'
    )

    points = models.PositiveIntegerField(_('Pontos'), default=10)

    target_value = models.PositiveIntegerField(
        _('Meta'),
        default=1,
        validators=[MinValueValidator(1)]
    )

    target_unit = models.CharField(_('Unidade'), max_length=50, blank=True)

    monday = models.BooleanField(_('Seg'), default=True)
    tuesday = models.BooleanField(_('Ter'), default=True)
    wednesday = models.BooleanField(_('Qua'), default=True)
    thursday = models.BooleanField(_('Qui'), default=True)
    friday = models.BooleanField(_('Sex'), default=True)
    saturday = models.BooleanField(_('Sáb'), default=False)
    sunday = models.BooleanField(_('Dom'), default=False)

    preferred_time = models.TimeField(_('Horário preferencial'), null=True, blank=True)
    is_active = models.BooleanField(_('Ativo'), default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Hábito')
        verbose_name_plural = _('Hábitos')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.user.username})"


# ==================== LOGS ====================
class HabitLog(models.Model):

    STATUS_CHOICES = [
        ('completed', _('Concluído')),
        ('partial', _('Parcial')),
        ('failed', _('Não feito')),
    ]

    habit = models.ForeignKey(
        Habit,
        on_delete=models.CASCADE,
        related_name='logs'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='habit_logs'
    )

    date = models.DateField(_('Data'), default=timezone.localdate)

    status = models.CharField(
        _('Status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='completed'
    )

    value = models.FloatField(_('Valor'), null=True, blank=True)
    notes = models.TextField(_('Notas'), blank=True)

    completed_at = models.DateTimeField(_('Concluído em'), null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Registro')
        verbose_name_plural = _('Registros')
        ordering = ['-date']
        unique_together = ['habit', 'date']

    def __str__(self):
        return f"{self.habit.name} - {self.date}"

    def save(self, *args, **kwargs):
        if not self.user_id:
            self.user = self.habit.user

        if self.status == 'completed' and not self.completed_at:
            self.completed_at = timezone.now()
        elif self.status != 'completed':
            self.completed_at = None

        super().save(*args, **kwargs)

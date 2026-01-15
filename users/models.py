# users/models.py - COPIE E COLE ISSO COMPLETO
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    """
    Modelo de usuário personalizado COM TODOS OS CAMPOS NECESSÁRIOS.
    """
    # Campos adicionais personalizados
    email = models.EmailField(_('Email address'), unique=True)
    bio = models.TextField(_('Bio'), blank=True)  # ← CAMPO QUE FALTAVA
    avatar = models.ImageField(
        _('Avatar'),
        upload_to='avatars/',
        null=True,
        blank=True
    )  # ← CAMPO QUE FALTAVA
    
    # Campos de auditoria
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)
    
    # CRÍTICO: Sobrescrever para evitar conflitos de related_name
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name=_('Groups'),
        blank=True,
        related_name='custom_user_set',  # ← NOME ÚNICO
        related_query_name='user',
    )
    
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name=_('User permissions'),
        blank=True,
        related_name='custom_user_set',  # ← NOME ÚNICO
        related_query_name='user',
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = _('User')
        verbose_name_plural = _('Users')
    
    def __str__(self):
        return self.email or self.username
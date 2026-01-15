# users/forms.py - VERSÃO SIMPLIFICADA
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

User = get_user_model()

class UserRegistrationForm(UserCreationForm):
    """Formulário de registro - versão básica."""
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class UserProfileForm(forms.ModelForm):
    """Formulário para editar perfil - versão básica."""
    class Meta:
        model = User
        # Use apenas campos que CERTAMENTE existem no User do Django
        fields = ('first_name', 'last_name', 'email')
        # Depois que criar as migrações, volte para:
        # fields = ('first_name', 'last_name', 'email', 'bio', 'avatar')
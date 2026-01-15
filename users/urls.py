from django.urls import path
from .views import (
    UserRegisterView,
    UserLoginView,
    UserLogoutView,
    UserTelaInicialView,  # Nome correto da view
    UserProfileView,
    UserUpdateView,
    UserDeleteView,
    UserListView,
)

app_name = 'users'

urlpatterns = [
    # PÚBLICAS
    path('register/', UserRegisterView.as_view(), name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    
    # PROTEGIDAS
    path('tela_inicial/', UserTelaInicialView.as_view(), name='tela_inicial'),  # IMPORTANTE: nome correto
    
    # PERFIL
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('profile/update/', UserUpdateView.as_view(), name='update'),
    path('profile/delete/', UserDeleteView.as_view(), name='delete'),
    
    # ADMIN
    path('list/', UserListView.as_view(), name='list'),
]
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from users.views import UserLoginView, UserRegisterView

urlpatterns = [
    path('admin/', admin.site.urls),

    # atalhos públicos
    path('login/', UserLoginView.as_view(), name='login'),
    path('register/', UserRegisterView.as_view(), name='register'),

    # apps
    path('users/', include('users.urls', namespace='users')),
    path('habits/', include('habit.urls', namespace='habit')),

    # home
    path('', RedirectView.as_view(pattern_name='users:tela_inicial', permanent=False)),
]

# habit/urls.py
from django.urls import path
from .views import DashboardView, HabitToggleView, HabitCreateView

app_name = 'habit'

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('toggle/<int:habit_id>/', HabitToggleView.as_view(), name='toggle'),
    path('create/', HabitCreateView.as_view(), name='create'),
]
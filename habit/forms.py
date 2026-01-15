from django import forms
from .models import Habit

class HabitForm(forms.ModelForm):
    class Meta:
        model = Habit
        fields = ["name", "description", "difficulty", "points"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }

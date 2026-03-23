from django import forms
from .models import Event


class EventForm(forms.ModelForm):
    date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        input_formats=['%Y-%m-%dT%H:%M']
    )

    class Meta:
        model = Event
        fields = ['title', 'description', 'venue', 'date', 'capacity', 'status', 'image']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

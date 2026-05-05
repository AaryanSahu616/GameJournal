from django import forms
from .models import JournalEntry

class JournalEntryForm(forms.ModelForm):
    class Meta:
        model = JournalEntry
        fields = ['status', 'personal_rating', 'review']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'personal_rating': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 10, 'step': '0.1'}),
            'review': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

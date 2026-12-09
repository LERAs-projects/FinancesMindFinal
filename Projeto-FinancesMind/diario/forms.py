from django import forms
from .models import Diario

class RegistroEmocao(forms.ModelForm):
    class Meta:
        model = Diario
        fields = ('data', 'emocao', 'motivos', 'texto')
        widgets = {
            'data': forms.DateInput(attrs={'class': 'form-control'}),
            'emocao': forms.RadioSelect(),
            'motivos': forms.RadioSelect(),
            'texto': forms.Textarea(attrs={'rows': 4, 'cols': 40})
        }
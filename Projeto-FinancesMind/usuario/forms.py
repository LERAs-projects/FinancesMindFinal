from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from django import forms

from .models import Usuario, Analise

# Para Admin:
class UsuarioCreationForm(UserCreationForm):
    class Meta:
        model = Usuario
        fields = ("email", "nome", "data_nascimento")


class UsuarioChangeForm(UserChangeForm):
    class Meta:
        model = Usuario
        fields = "__all__"


# Outros forms: 
class UsuarioFormCadastro(UsuarioCreationForm):
    class Meta:
        model = Usuario
        fields = ["nome", "email", "data_nascimento", ]
        widgets = {
            "nome":  forms.TextInput(attrs={"class": "form-control"}),
            'email': forms.EmailInput(attrs={"class": "form-control"}), 
            'data_nascimento': forms.DateInput(attrs={"class": "form-control"}), 
        }

class SaldoForm(forms.Form):
    saldo = forms.DecimalField(
        max_digits=17, 
        decimal_places=2,  
        widget=forms.NumberInput(attrs={"step": "0.01"})
        )

class InformacoesForm(forms.Form):
    profissao = forms.CharField(max_length=200)
    renda_mensal = forms.DecimalField(max_digits=10, decimal_places=2)

class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput)
    password = forms.CharField(widget=forms.PasswordInput)


from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from django import forms

from .models import Usuario, Analise

class UsuarioFormCadastro(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ["nome", "email", "data_nascimento"]
        widgets = {
            "nome":  forms.CharField(attrs={"class": "form-control"}),
            'email': forms.CharField(attrs={"class": "form-control"}), 
            'data_nascimento': forms.DateField(attrs={"class": "form-control"}),   
        }

class Perguntas1Form(forms.Form):
    EMOTION_OPTIONS = {
        "raiva": "Raiva",
        "inseguranca": "Insegurança",
        "tristeza": "Tristeza",
        "ansiedade": "Ansiedade",
        "vazio": "Vazio",
        "alegria": "Alegria",
        "medo": "Medo",
        "desesperanca": "Desesperança",
        "decepcao": "Decepção",
        "paz": "Paz",
    }

    emocao_mais_frequente = forms.MultipleChoiceField(EMOTION_OPTIONS)


class Perguntas2Form(forms.Form):
    identifica = forms.RadioSelect(choices=["Não me identifico", "Me identifico parcialmente", "me identifico"])


class SaldoForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ["saldo"]
        widgets = {
            "saldo": forms.DecimalField(attrs={"class": "form-control"})
        }

class InformacoesForm(forms.Form):
    class Meta:
        model = Usuario
        fields = ["profissao","renda_mensal",]
        widgets = {
            "profissao": forms.CharField(attrs={"class":"form-control"}),
            "renda_mensal": forms.CharField(attrs={"class":"form-control"}),
        }
    profissao = forms.CharField(label="Qual a sua profissão?", max_length=200)
    renda_mensal = forms.DecimalField(label="Qual a sua renda mensal?", max_digits=10, decimal_places=2)









# Para Admin:
class UsuarioCreationForm(UserCreationForm):
    class Meta:
        model = Usuario
        fields = ("email", "nome", "data_nascimento")


class UsuarioChangeForm(UserChangeForm):
    class Meta:
        model = Usuario
        fields = "__all__"
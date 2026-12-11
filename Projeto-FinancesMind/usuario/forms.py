from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from django import forms

from .models import Usuario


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
# FORMS DE CADASTRO
class UsuarioFormCadastro(UsuarioCreationForm):
    class Meta:
        model = Usuario
        fields = [
            "nome",
            "email",
            "data_nascimento",
        ]
        widgets = {
            "nome": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "data_nascimento": forms.DateInput(attrs={"class": "form-control"}),
        }

    def clean_email(self):
        return self.cleaned_data["email"].lower()

class SaldoForm(forms.Form):
    saldo = forms.DecimalField(
        max_digits=17,
        decimal_places=2,
        widget=forms.NumberInput(attrs={"step": "0.01"}),
    )


class InformacoesForm(forms.Form):
    profissao = forms.CharField(max_length=200)
    renda_mensal = forms.DecimalField(max_digits=10, decimal_places=2)


# FORM LOGIN
class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput)
    password = forms.CharField(widget=forms.PasswordInput)


# FORM ALTERAR DADOS PERFIL
class AlterarPerfilForm(UsuarioChangeForm):
    class Meta(UsuarioChangeForm.Meta):
        model = Usuario
        fields = [
            "nome",
            "data_nascimento",
            "saldo",
            "profissao",
            "renda_mensal",
        ]
        widgets = {
            "nome": forms.TextInput(attrs={"class": "form-control"}),
            "data_nascimento": forms.DateInput(attrs={"class": "form-control"}),
            "saldo": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "profissao": forms.TextInput(attrs={"class": "form-control"}),
            "renda_mensal": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01"}
            ),
        }


class AlterarFotoForm(UsuarioChangeForm):
    class Meta(UsuarioChangeForm.Meta):
        model = Usuario
        fields = [
            "foto",
        ]
        widgets = {
            "foto": forms.FileInput(
                attrs={"id": "input-foto", "accept": "image/*", "hidden": True}
            ),
        }

    def clean_foto(self):
        foto = self.cleaned_data.get("foto")
        if foto and hasattr(foto, "size") and foto.size > 2 * 1024 * 1024:
            raise forms.ValidationError("A imagem deve ter no máximo 2 MB.")
        return foto
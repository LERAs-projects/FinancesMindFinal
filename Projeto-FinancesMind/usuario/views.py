from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.db import transaction
from django.shortcuts import render, redirect
from .forms import *
from formtools.wizard.views import SessionWizardView


# accounts (login and sign up)

TEMPLATES_SIGNIN = {
    "signin": "usuario/login_cadastro/wizard/signin.html",
    "perguntasSaldo": "usuario/login_cadastro/wizard/saldo.html",
    "perguntasRenda":"usuario/login_cadastro/wizard/renda_inf.html",
}

class CadastroWizard(SessionWizardView):
    def get_template_names(self):
        return [TEMPLATES_SIGNIN[self.steps.current]]

    @transaction.atomic # Diz para o banco que é para salvar tudo de uma vez. Se der erro em algum, não salva nenhum.
    def done(self, form_list, form_dict, **kwargs):
        usuario = form_dict["signin"].save()
        usuario.saldo = form_dict["perguntasSaldo"].cleaned_data["saldo"]
        usuario.profissao = form_dict["perguntasRenda"].cleaned_data["profissao"]
        usuario.renda_mensal = form_dict["perguntasRenda"].cleaned_data["renda_mensal"]

        usuario.save()
        login(self.request, usuario)
        return redirect("home")


def login_account(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            usuario = authenticate(
                request,
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
            )
            if usuario is not None:
                login(request, usuario)
                return redirect("home")
            form.add_error(None, "Usuário ou senha inválidos.")
    else:
        form = LoginForm()
    return render(request, "usuario/login_cadastro/login.html" )

def resetPassword(request):
    return render(request, "usuario/login_cadastro/reset_password.html")

def logout(request):
    return render(request, "usuario/login_cadastro/logout.html")

# perfil:
def perfil_view(request):
    return render(request, "usuario/perfil.html")

# análise:
def analise_view(request):
    return render(request, "usuario/analise.html") 
from django.urls import path, include
from .forms import UsuarioFormCadastro, SaldoForm, InformacoesForm
from .views import *

app_name = 'usuario'

FORMS_SIGNIN = [
    ("signin", UsuarioFormCadastro),
    ("perguntasSaldo", SaldoForm),
    ("perguntasRenda", InformacoesForm),
]

urlpatterns = [
    # LOGIN / SIGNIN
    path('entrar/', login_account, name='login'),
    path('redefinir-senha/', resetPassword, name='resetPassword'),
    path('se-cadastrar/', CadastroWizard.as_view(FORMS_SIGNIN), name='signin'),
    path('sair/', logout, name='logout'),

    # PERFIL
    path('perfil/', perfil_view, name='perfil'), # precisará do ID depois

    # ANALISE
    path('analise/', analise_view, name='analise'), # precisará do ID depois e outro para criar análise, por exemplo.
]


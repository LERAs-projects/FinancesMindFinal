from datetime import date
from decimal import Decimal

from usuario.models import Usuario


def criar_usuario(email="ana@email.com", saldo=Decimal("1000.00")):
    return Usuario.objects.create_user(
        email=email,
        password="SenhaForte@123",
        nome="Ana Maria",
        data_nascimento=date(2005, 5, 10),
        saldo=saldo,
    )


def dados_despesa(**alteracoes):
    dados = {
        "valor": "50.00",
        "categoria": "alimentacao",
        "lancamento": "unico",
        "data": "2026-12-01",
        "emocao": "normal",
        "descricao": "Almoço",
    }
    dados.update(alteracoes)
    return dados


def dados_receita(**alteracoes):
    dados = {
        "valor": "200.00",
        "lancamento": "unico",
        "data": "2026-12-01",
        "emocao": "feliz",
        "descricao": "Bolsa",
    }
    dados.update(alteracoes)
    return dados

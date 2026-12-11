from datetime import date

from usuario.models import Usuario


def criar_usuario(email="ana@email.com"):
    return Usuario.objects.create_user(
        email=email,
        password="SenhaForte@123",
        nome="Ana Maria",
        data_nascimento=date(2005, 5, 10),
    )


def dados_validos(**alteracoes):
    
    dados = {
        "data": "2026-12-01",
        "emocao": "feliz",
        "motivos": "escola",
        "texto": "Tirei nota boa!",
    }
    dados.update(alteracoes)
    return dados

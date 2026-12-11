from datetime import date

from usuario.models import Usuario


def criar_usuario(email="ana@email.com", senha="SenhaForte@123"):
    return Usuario.objects.create_user(
        email=email,
        password=senha,
        nome="Ana Maria",
        data_nascimento=date(2005, 5, 10),
    )

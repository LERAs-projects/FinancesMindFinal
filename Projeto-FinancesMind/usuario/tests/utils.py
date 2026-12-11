from datetime import date

from usuario.models import Usuario


SENHA = "SenhaForte@123"


def criar_usuario(email="ana@email.com", **extra):
    dados = {"nome": "Ana Maria Souza", "data_nascimento": date(2005, 5, 10)}
    dados.update(extra)
    return Usuario.objects.create_user(email=email, password=SENHA, **dados)


def anos_atras(anos, dias=0):
    hoje = date.today()
    return date.fromordinal(hoje.replace(year=hoje.year - anos).toordinal() + dias)


GIF_1PX = (b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!"
           b"\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00"
           b"\x00\x02\x02D\x01\x00;")

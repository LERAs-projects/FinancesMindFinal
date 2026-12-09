from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower
from .managers import UsuarioManager
from datetime import date
from django.core.exceptions import ValidationError

from core.models import Pin
from .managers import UsuarioManager

def idade_min_12(value):
    limite = date.today().replace(year=date.today().year - 12)
    if value > limite:
        raise ValidationError("A idade mínima é de 12 anos")

class Usuario(AbstractUser):
    username = None
    first_name = None
    last_name = None

    nome = models.CharField(max_length=80, null=False, blank=False)
    email = models.EmailField(null=False, blank=False)
    data_nascimento = models.DateField(null=False, blank=False, validators=[idade_min_12])
    saldo = models.DecimalField(
        max_digits=17, decimal_places=2, null=False, blank=False, default=0
    )
    profissao = models.CharField(max_length=200, blank=True, null=False)
    renda_mensal = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )

    foto = models.ImageField(
        null=True,
        blank=True,
        upload_to="fotos_perfil/",
    )
    pins_curtidos = models.ManyToManyField(Pin, blank=True, related_name="usuarios_que_curtiram")

    # password é herdado

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = [
        "nome",
        "data_nascimento",
    ]  # Na hora de criar um superuser, será pedido esses campos, além do email e senha.

    objects = UsuarioManager()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["email"], name="usuario_email_ci_unique")
        ]

    def __str__(self):
        return self.nome

    @property
    def primeiro_nome(self):
        nomes = self.nome.split()
        return nomes[0] if nomes else ""

    def get_full_name(self):
        return self.nome

    def get_short_name(self):
        return self.primeiro_nome


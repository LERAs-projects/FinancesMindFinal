from django.db import models
from usuario.models import Usuario
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from django.conf import settings

EMOCOES_CHOICES = [
    ('ansioso','Ansioso'),
    ('cansado','Cansado'),
    ('empolgado','Empolgado'),
    ('feliz','Feliz'),
    ('irritado','Irritado'),
    ('normal','Normal'),
    ('triste','Triste'),
    ('apatico', 'Apático')
]

LANCAMENTO_CHOICES = [
    ("recorrente", "Recorrente"),
    ("parcelado", "Parcelado"),
    ("unico", "Único"),
]

CATEGORIA_CHOICES = [
    ("alimentacao", "Alimentação"),
    ("moradia", "Moradia"),
    ("transporte", "Transporte"),
    ("saude", "Saúde"),
    ("educacao", "Educação"),
    ("lazer", "Lazer"),
    ("vestuario", "Vestuário"),
    ("contas", "Contas (água, luz, internet)"),
    ("compras", "Compras"),
    ("higiene", "Higiene pessoal"),
    ("impostos", "Impostos e taxas"),
    ("dividas", "Dívidas e empréstimos"),
    ("animais", "Animais de estimação"),
    ("outros", "Outros"),
]


class Transacao(models.Model):

    valor = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01")), MaxValueValidator(Decimal("5000"))],
        default=Decimal("0.01")
    )
    data = models.DateField()
    descricao = models.TextField(blank=True)
    emocao = models.CharField(max_length=20, choices=EMOCOES_CHOICES)
    lancamento = models.CharField(
        max_length=20, choices=LANCAMENTO_CHOICES, default="unico"
    )

    class Meta:
        abstract = True


class Receita(Transacao):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='receita'
    )
    valor = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))],
        default=Decimal("0.01")
    )


class Despesa(Transacao):

    CATEGORIA_CHOICES = [
        ("alimentacao", "Alimentação"),
        ("moradia", "Moradia"),
        ("transporte", "Transporte"),
        ("saude", "Saúde"),
        ("educacao", "Educação"),
        ("lazer", "Lazer"),
        ("vestuario", "Vestuário"),
        ("contas", "Contas (água, luz, internet)"),
        ("compras", "Compras"),
        ("higiene", "Higiene pessoal"),
        ("impostos", "Impostos e taxas"),
        ("dividas", "Dívidas e empréstimos"),
        ("animais", "Animais de estimação"),
        ("outros", "Outros"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='despesa'
    )
    categoria = models.CharField(max_length=20, choices=CATEGORIA_CHOICES)
    valor = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01")), MaxValueValidator(Decimal("5000"))],
        default=Decimal("0.01")
    )
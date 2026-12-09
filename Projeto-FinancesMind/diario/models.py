from django.db import models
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

MOTIVOS_CHOICES = [
    ('amigos','Amigos'),
    ('coracao','Coração'),
    ('escola','Escola'),
    ('familia','Família'),
    ('financas','Finanças'),
    ('imagem','Imagem'),
    ('redes','Redes'),
    ('trabalho', 'Trabalho')
]


class Diario(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='registros_diario'
    )
    data = models.DateField()
    emocao = models.CharField(max_length=20, choices=EMOCOES_CHOICES)
    motivos = models.CharField(max_length=50, choices=MOTIVOS_CHOICES)
    texto = models.TextField(blank=True)

    def __str__(self):
        return f'{self.data}: {self.emocao}' 
  

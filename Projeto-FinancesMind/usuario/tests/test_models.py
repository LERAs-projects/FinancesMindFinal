from datetime import date

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from usuario.models import idade_min_12
from usuario.tests.utils import anos_atras


class IdadeMinimaValorLimiteTest(SimpleTestCase):
    def test_idades_validas(self):
        casos = {
            "faz 12 hoje": anos_atras(12),
            "12 anos e 1 dia": anos_atras(12, dias=-1),
            "30 anos": anos_atras(30),
        }
        for descricao, nascimento in casos.items():
            with self.subTest(caso=descricao):
                idade_min_12(nascimento) 

    def test_idades_invalidas(self):
        casos = {
            "faz 12 amanhã": anos_atras(12, dias=1),
            "11 anos": anos_atras(11),
            "nasceu hoje": date.today(),
        }
        for descricao, nascimento in casos.items():
            with self.subTest(caso=descricao):
                with self.assertRaises(ValidationError):
                    idade_min_12(nascimento)

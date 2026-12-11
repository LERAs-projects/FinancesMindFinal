from django.test import TestCase

from diario.forms import RegistroEmocao
from diario.models import EMOCOES_CHOICES, MOTIVOS_CHOICES
from diario.tests.utils import dados_validos


class RegistroEmocaoFormTest(TestCase):
    def test_todas_as_emocoes_da_lista_sao_aceitas(self):
        for valor, _rotulo in EMOCOES_CHOICES:
            with self.subTest(emocao=valor):
                form = RegistroEmocao(data=dados_validos(emocao=valor))
                self.assertTrue(form.is_valid(), form.errors)

    def test_todos_os_motivos_da_lista_sao_aceitos(self):
        for valor, _rotulo in MOTIVOS_CHOICES:
            with self.subTest(motivos=valor):
                form = RegistroEmocao(data=dados_validos(motivos=valor))
                self.assertTrue(form.is_valid(), form.errors)

    def test_emocao_fora_da_lista_e_recusada(self):
        for valor in ["raiva", "", "FELIZ"]:
            with self.subTest(emocao=valor):
                form = RegistroEmocao(data=dados_validos(emocao=valor))
                self.assertFalse(form.is_valid())
                self.assertIn("emocao", form.errors)

    def test_motivo_fora_da_lista_e_recusado(self):
        form = RegistroEmocao(data=dados_validos(motivos="viagem"))
        self.assertFalse(form.is_valid())
        self.assertIn("motivos", form.errors)

    def test_texto_e_opcional(self):
        form = RegistroEmocao(data=dados_validos(texto=""))
        self.assertTrue(form.is_valid(), form.errors)

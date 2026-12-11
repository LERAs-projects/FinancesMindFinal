from datetime import date

from django.test import SimpleTestCase

from diario.models import Diario


class DiarioModelTest(SimpleTestCase):

    def test_str_mostra_data_e_emocao(self):
        registro = Diario(data=date(2026, 12, 1), emocao="feliz")
        self.assertEqual(str(registro), "2026-12-01: feliz")

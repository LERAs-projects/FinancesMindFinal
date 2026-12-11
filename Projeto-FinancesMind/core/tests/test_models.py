from django.test import TestCase

from core.models import Pin, Video


class PinVideoModelTest(TestCase):
    def test_str_do_pin_mostra_ate_50_caracteres(self):
        texto_longo = "A" * 80
        pin = Pin(texto=texto_longo, fontes="Educação financeira")
        resultado = str(pin)
        self.assertEqual(resultado, "A" * 50)

    def test_str_do_pin_curto_mostra_texto_inteiro(self):
        pin = Pin(texto="Poupe sempre", fontes="Dica")
        self.assertEqual(str(pin), "Poupe sempre")

    def test_str_do_video_junta_titulo_e_canal(self):
        video = Video(titulo="Como poupar", canal="Canal X", link="https://x.com")
        self.assertEqual(str(video), "Como poupar --- Canal X")

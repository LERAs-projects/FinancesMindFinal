from datetime import date

from django.test import TestCase
from django.urls import reverse

from core.models import Pin, Video
from usuario.models import Usuario

# Create your tests here.

def criar_usuario(email="ana@email.com", senha="SenhaForte@123"):
    return Usuario.objects.create_user(
        email=email,
        password=senha,
        nome="Ana Maria",
        data_nascimento=date(2005, 5, 10),
    )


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


class CurtirPinViewTest(TestCase):
    def setUp(self):
        self.usuario = criar_usuario()
        self.pin = Pin.objects.create(texto="Guarde 10% da renda", fontes="Dica")
        self.url = reverse("curtir_pin", args=[self.pin.id])
        self.client.force_login(self.usuario)

    def test_curtir_pin_nao_curtido_adiciona_aos_curtidos(self):
        resposta = self.client.post(self.url)
        self.assertRedirects(resposta, reverse("home"), fetch_redirect_response=False)
        self.assertTrue(self.usuario.pins_curtidos.filter(id=self.pin.id).exists())

    def test_curtir_pin_ja_curtido_remove_dos_curtidos(self):
        self.usuario.pins_curtidos.add(self.pin)
        self.client.post(self.url)
        self.assertFalse(self.usuario.pins_curtidos.filter(id=self.pin.id).exists())

    def test_curtida_de_um_usuario_nao_afeta_outro(self):
        outro = criar_usuario(email="bia@email.com")
        self.client.post(self.url)
        self.assertFalse(outro.pins_curtidos.filter(id=self.pin.id).exists())

    def test_curtir_pin_inexistente_retorna_404(self):
        resposta = self.client.post(reverse("curtir_pin", args=[9999]))
        self.assertEqual(resposta.status_code, 404)

    def test_visitante_nao_logado_nao_pode_curtir(self):
        self.client.logout()
        self.client.post(self.url)
        self.assertEqual(self.pin.usuarios_que_curtiram.count(), 0)
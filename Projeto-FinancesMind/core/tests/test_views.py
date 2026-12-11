from django.test import TestCase
from django.urls import reverse

from core.models import Pin
from core.tests.utils import criar_usuario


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

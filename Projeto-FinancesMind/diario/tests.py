from datetime import date

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from diario.forms import RegistroEmocao
from diario.models import EMOCOES_CHOICES, MOTIVOS_CHOICES, Diario
from usuario.models import Usuario

# Create your tests here.

def criar_usuario(email="ana@email.com"):
    return Usuario.objects.create_user(
        email=email,
        password="SenhaForte@123",
        nome="Ana Maria",
        data_nascimento=date(2005, 5, 10),
    )


def dados_validos(**alteracoes):
    
    dados = {
        "data": "2026-12-01",
        "emocao": "feliz",
        "motivos": "escola",
        "texto": "Tirei nota boa!",
    }
    dados.update(alteracoes)
    return dados


class DiarioModelTest(SimpleTestCase):

    def test_str_mostra_data_e_emocao(self):
        registro = Diario(data=date(2026, 12, 1), emocao="feliz")
        self.assertEqual(str(registro), "2026-12-01: feliz")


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


class RegistrarEmocaoViewTest(TestCase):
    def setUp(self):  
        self.usuario = criar_usuario()
        self.client.force_login(self.usuario)
        self.url = reverse("diario:registrar_emocao", args=["2026-12-01"])

    def test_primeiro_registro_do_dia_e_salvo(self):
        resposta = self.client.post(self.url, dados_validos())
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["mensagem"], "Registro salvo com sucesso!")
        registro = Diario.objects.get(usuario=self.usuario)
        self.assertEqual(registro.data, date(2026, 12, 1))
        self.assertEqual(registro.emocao, "feliz")

    def test_segundo_registro_no_mesmo_dia_e_recusado(self):
        self.client.post(self.url, dados_validos())
        resposta = self.client.post(self.url, dados_validos(emocao="triste"))
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("erro", resposta.json())
        self.assertEqual(Diario.objects.filter(usuario=self.usuario).count(), 1)

    def test_outro_usuario_pode_registrar_no_mesmo_dia(self):
        self.client.post(self.url, dados_validos())
        outro = criar_usuario(email="bia@email.com")
        self.client.force_login(outro)

        resposta = self.client.post(self.url, dados_validos())

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Diario.objects.count(), 2)

    def test_dados_invalidos_retornam_erros_e_nao_salvam(self):
        resposta = self.client.post(self.url, dados_validos(emocao="inexistente"))

        self.assertEqual(resposta.status_code, 400)
        self.assertIn("emocao", resposta.json()["erros"])
        self.assertFalse(Diario.objects.exists())

    def test_data_da_url_prevalece_sobre_a_data_do_formulario(self):
        self.client.post(self.url, dados_validos(data="2020-01-01"))
        self.assertEqual(Diario.objects.get().data, date(2026, 12, 1))

    def test_get_exibe_a_pagina_do_diario(self):
        resposta = self.client.get(self.url)
        self.assertEqual(resposta.status_code, 200)
        self.assertTemplateUsed(resposta, "diario/diario.html")

    def test_visitante_nao_logado_nao_registra(self):
        self.client.logout()

        resposta = self.client.post(self.url, dados_validos())

        self.assertEqual(resposta.status_code, 302)
        self.assertFalse(Diario.objects.exists())


class ListarRegistrosViewTest(TestCase):
    def setUp(self):
        self.ana = criar_usuario()
        self.bia = criar_usuario(email="bia@email.com")
        Diario.objects.create(usuario=self.ana, data=date(2026, 12, 1), emocao="feliz", motivos="escola", texto="Ok")
        Diario.objects.create(usuario=self.bia, data=date(2026, 12, 1), emocao="triste", motivos="familia")
        self.url = reverse("diario:listar_registros")

    def test_lista_somente_registros_do_usuario_logado(self):
        self.client.force_login(self.ana)
        dados = self.client.get(self.url).json()
        self.assertEqual(dados, [{
            "data": "2026-12-01",
            "emocao": "feliz",
            "motivos": "escola",
            "texto": "Ok",
        }])

    def test_usuario_sem_registros_recebe_lista_vazia(self):
        sem_registro = criar_usuario(email="thay@email.com")
        self.client.force_login(sem_registro)

        self.assertEqual(self.client.get(self.url).json(), [])

    def test_pagina_do_diario_exige_login(self):
        resposta = self.client.get(reverse("diario:diario"))
        self.assertEqual(resposta.status_code, 302)
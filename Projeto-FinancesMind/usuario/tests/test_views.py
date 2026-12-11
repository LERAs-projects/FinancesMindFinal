from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from usuario.models import Usuario
from usuario.tests.utils import SENHA, criar_usuario, anos_atras, GIF_1PX


class LoginViewTest(TestCase):
    def setUp(self):
        self.usuario = criar_usuario()
        self.url = reverse("usuario:login")

    def test_login_valido_redireciona_para_home(self):
        resposta = self.client.post(self.url, {"email": "ana@email.com", "password": SENHA})
        self.assertRedirects(resposta, reverse("home"), fetch_redirect_response=False)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.usuario.pk)

    def test_login_invalido_mostra_erro_e_nao_autentica(self):
        casos = {
            "senha errada": {"email": "ana@email.com", "password": "errada"},
            "email inexistente": {"email": "nao@email.com", "password": SENHA},
        }
        for descricao, dados in casos.items():
            with self.subTest(caso=descricao):
                resposta = self.client.post(self.url, dados)
                self.assertEqual(resposta.status_code, 200)
                self.assertIn("Usuário ou senha inválidos.",
                              resposta.context["form"].non_field_errors())
                self.assertNotIn("_auth_user_id", self.client.session)

    def test_usuario_inativo_nao_consegue_entrar(self):
        self.usuario.is_active = False
        self.usuario.save()

        self.client.post(self.url, {"email": "ana@email.com", "password": SENHA})

        self.assertNotIn("_auth_user_id", self.client.session)

    def test_get_exibe_a_pagina_de_login(self):
        resposta = self.client.get(self.url)
        self.assertEqual(resposta.status_code, 200)
        self.assertTemplateUsed(resposta, "usuario/login_cadastro/login.html")

    def test_logout_definitivo_encerra_a_sessao(self):
        self.client.force_login(self.usuario)

        self.client.post(reverse("usuario:logout-definitivo"))

        self.assertNotIn("_auth_user_id", self.client.session)


class CadastroWizardTest(TestCase):
    ETAPA = "cadastro_wizard-current_step"

    def setUp(self):
        self.url = reverse("usuario:signin")

    def etapa_signin(self, **alteracoes):
        dados = {
            self.ETAPA: "signin",
            "signin-nome": "Carla Dias",
            "signin-email": "carla@email.com",
            "signin-data_nascimento": "2000-03-15",
            "signin-password1": SENHA,
            "signin-password2": SENHA,
        }
        dados.update(alteracoes)
        return self.client.post(self.url, dados)

    def test_cadastro_completo_cria_usuario_e_faz_login(self):
        self.etapa_signin()
        self.client.post(self.url, {self.ETAPA: "perguntasSaldo", "perguntasSaldo-saldo": "350.75"})
        resposta = self.client.post(self.url, {self.ETAPA: "perguntasRenda", "perguntasRenda-profissao": "Estudante", "perguntasRenda-renda_mensal": "700.00"})
        # Assert
        self.assertRedirects(resposta, reverse("home"), fetch_redirect_response=False)
        usuario = Usuario.objects.get(email="carla@email.com")
        self.assertEqual(usuario.saldo, Decimal("350.75"))
        self.assertEqual(usuario.profissao, "Estudante")
        self.assertEqual(usuario.renda_mensal, Decimal("700.00"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), usuario.pk)

    def test_cadastro_salva_email_em_minusculas(self):
        """O login procura o e-mail em minúsculas (ver UsuarioManager)."""
        self.etapa_signin(**{"signin-email": "Carla@Email.com"})
        self.client.post(self.url, {self.ETAPA: "perguntasSaldo", "perguntasSaldo-saldo": "0"})
        self.client.post(self.url, {self.ETAPA: "perguntasRenda", "perguntasRenda-profissao": "Estudante", "perguntasRenda-renda_mensal": "0"})

        self.assertTrue(Usuario.objects.filter(email="carla@email.com").exists())

    def test_cadastro_incompleto_nao_cria_usuario(self):
        self.etapa_signin()  
        self.assertFalse(Usuario.objects.exists())

    def test_primeira_etapa_valida_avanca_para_o_saldo(self):
        resposta = self.etapa_signin()
        self.assertEqual(resposta.context["wizard"]["steps"].current, "perguntasSaldo")

    def test_primeira_etapa_invalida_permanece_no_signin(self):
        casos = {
            "senhas diferentes": {"signin-password2": "OutraSenha@456"},
            "menor de 12 anos": {"signin-data_nascimento": anos_atras(11).isoformat()},
            "e-mail inválido": {"signin-email": "carla-sem-arroba"},
            "senha fraca": {"signin-password1": "123", "signin-password2": "123"},
        }
        for descricao, alteracao in casos.items():
            with self.subTest(caso=descricao):
                resposta = self.etapa_signin(**alteracao)
                self.assertEqual(resposta.context["wizard"]["steps"].current, "signin")


class PerfilViewTest(TestCase):
    def setUp(self):
        self.usuario = criar_usuario()
        self.client.force_login(self.usuario)
        self.url = reverse("usuario:perfil")

    def dados_perfil(self, **alteracoes):
        dados = {
            "form_name": "perfil",
            "nome": "Ana Atualizada",
            "data_nascimento": "2005-05-10",
            "saldo": "500.00",
            "profissao": "Técnica em Informática",
            "renda_mensal": "1500.00",
        }
        dados.update(alteracoes)
        return dados

    def test_perfil_exige_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_get_exibe_perfil_com_pins_curtidos(self):
        resposta = self.client.get(self.url)
        self.assertEqual(resposta.status_code, 200)
        self.assertTemplateUsed(resposta, "usuario/perfil.html")
        self.assertIn("pins_curtidos", resposta.context)

    def test_alterar_dados_validos_atualiza_o_usuario(self):
        resposta = self.client.post(self.url, self.dados_perfil())
        self.assertRedirects(resposta, self.url, fetch_redirect_response=False)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.nome, "Ana Atualizada")
        self.assertEqual(self.usuario.saldo, Decimal("500.00"))
        self.assertEqual(self.usuario.profissao, "Técnica em Informática")

    def test_alterar_dados_invalidos_nao_atualiza_o_usuario(self):
        self.client.post(self.url, self.dados_perfil(
            nome="Não deve salvar",
            data_nascimento=anos_atras(11).isoformat(),
        ))

        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.nome, "Ana Maria Souza")

    def test_foto_acima_de_2mb_mostra_erro_sem_quebrar_a_pagina(self):
        foto = SimpleUploadedFile("grande.gif", GIF_1PX + b"\x00" * (3 * 1024 * 1024), content_type="image/gif")
        resposta = self.client.post(self.url, {"form_name": "foto", "foto": foto})
        self.assertEqual(resposta.status_code, 200)
        self.usuario.refresh_from_db()
        self.assertFalse(self.usuario.foto)

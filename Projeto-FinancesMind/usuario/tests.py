from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from usuario.forms import AlterarFotoForm
from usuario.models import Usuario, idade_min_12

# Create your tests here.

SENHA = "SenhaForte@123"


def criar_usuario(email="ana@email.com", **extra):
    dados = {"nome": "Ana Maria Souza", "data_nascimento": date(2005, 5, 10)}
    dados.update(extra)
    return Usuario.objects.create_user(email=email, password=SENHA, **dados)


def anos_atras(anos, dias=0):
    hoje = date.today()
    return date.fromordinal(hoje.replace(year=hoje.year - anos).toordinal() + dias)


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

class UsuarioManagerTest(TestCase):
    def test_create_user_salva_email_em_minusculas_e_senha_criptografada(self):
        # Act
        usuario = criar_usuario(email="Ana.Maria@EMAIL.com")
        # Assert
        self.assertEqual(usuario.email, "ana.maria@email.com")
        self.assertNotEqual(usuario.password, SENHA)
        self.assertTrue(usuario.check_password(SENHA))

    def test_usuario_comum_nao_e_staff_nem_superusuario(self):
        usuario = criar_usuario()
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)

    def test_saldo_inicial_e_zero(self):
        self.assertEqual(criar_usuario().saldo, Decimal("0"))

    def test_email_e_obrigatorio(self):
        with self.assertRaises(ValueError):
            Usuario.objects.create_user(email="", password=SENHA, nome="Sem Email", data_nascimento=date(2000, 1, 1))

    def test_email_repetido_e_recusado_mesmo_com_maiusculas(self):
        criar_usuario(email="ana@email.com")
        with self.assertRaises(IntegrityError):
            criar_usuario(email="ANA@email.com")

    def test_create_superuser_define_permissoes(self):
        admin = Usuario.objects.create_superuser(
            email="admin@email.com", password=SENHA,
            nome="Admin", data_nascimento=date(1990, 1, 1),
        )
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_create_superuser_sem_permissao_gera_erro(self):
        for campo in ["is_staff", "is_superuser"]:
            with self.subTest(campo=campo):
                with self.assertRaises(ValueError):
                    Usuario.objects.create_superuser(
                        email=f"{campo}@email.com", password=SENHA, nome="X",
                        data_nascimento=date(1990, 1, 1), **{campo: False},
                    )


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
        foto = SimpleUploadedFile("grande.gif", AlterarFotoFormTest.GIF_1PX + b"\x00" * (3 * 1024 * 1024), content_type="image/gif")
        resposta = self.client.post(self.url, {"form_name": "foto", "foto": foto})
        self.assertEqual(resposta.status_code, 200)
        self.usuario.refresh_from_db()
        self.assertFalse(self.usuario.foto)


class AlterarFotoFormTest(TestCase):
    LIMITE = 2 * 1024 * 1024

    GIF_1PX = (b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!"
               b"\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00"
               b"\x00\x02\x02D\x01\x00;")

    def setUp(self):
        self.usuario = criar_usuario()

    def foto(self, tamanho):
        conteudo = self.GIF_1PX + b"\x00" * (tamanho - len(self.GIF_1PX))
        return SimpleUploadedFile("foto.gif", conteudo, content_type="image/gif")

    def test_fotos_ate_2mb_sao_aceitas(self):
        for tamanho in [1024, self.LIMITE - 1, self.LIMITE]:
            with self.subTest(bytes=tamanho):
                form = AlterarFotoForm(data={}, files={"foto": self.foto(tamanho)}, instance=self.usuario)
                self.assertTrue(form.is_valid(), form.errors)

    def test_fotos_acima_de_2mb_sao_recusadas(self):
        for tamanho in [self.LIMITE + 1, 3 * 1024 * 1024]:
            with self.subTest(bytes=tamanho):
                form = AlterarFotoForm(data={}, files={"foto": self.foto(tamanho)}, instance=self.usuario)
                self.assertFalse(form.is_valid())
                self.assertIn("A imagem deve ter no máximo 2 MB.", form.errors["foto"])

    def test_arquivo_que_nao_e_imagem_e_recusado(self):
        arquivo = SimpleUploadedFile("nota.txt", b"texto qualquer", content_type="text/plain")
        form = AlterarFotoForm(data={}, files={"foto": arquivo}, instance=self.usuario)
        self.assertFalse(form.is_valid())
from datetime import date
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import TestCase

from usuario.forms import AlterarFotoForm
from usuario.models import Usuario
from usuario.tests.utils import SENHA, criar_usuario, GIF_1PX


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


class AlterarFotoFormTest(TestCase):
    LIMITE = 2 * 1024 * 1024


    def setUp(self):
        self.usuario = criar_usuario()

    def foto(self, tamanho):
        conteudo = GIF_1PX + b"\x00" * (tamanho - len(GIF_1PX))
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

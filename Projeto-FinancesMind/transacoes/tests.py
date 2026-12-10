from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from transacoes.forms import DespesaForm, ReceitaForm
from transacoes.models import Despesa, Receita
from usuario.models import Usuario

# Create your tests here.

def criar_usuario(email="ana@email.com", saldo=Decimal("1000.00")):
    return Usuario.objects.create_user(
        email=email,
        password="SenhaForte@123",
        nome="Ana Maria",
        data_nascimento=date(2005, 5, 10),
        saldo=saldo,
    )


def dados_despesa(**alteracoes):
    dados = {
        "valor": "50.00",
        "categoria": "alimentacao",
        "lancamento": "unico",
        "data": "2026-12-01",
        "emocao": "normal",
        "descricao": "Almoço",
    }
    dados.update(alteracoes)
    return dados


def dados_receita(**alteracoes):
    dados = {
        "valor": "200.00",
        "lancamento": "unico",
        "data": "2026-12-01",
        "emocao": "feliz",
        "descricao": "Bolsa",
    }
    dados.update(alteracoes)
    return dados


class DespesaValorLimiteTest(TestCase):
    def setUp(self):
        self.usuario = criar_usuario()

    def test_valores_validos(self):
        for valor in ["0.01", "0.02", "2500.00", "4999.99", "5000.00"]:  # limites + meio
            with self.subTest(valor=valor):
                despesa = Despesa(usuario=self.usuario, valor=Decimal(valor),
                                  categoria="lazer", data=date(2026, 12, 1),
                                  emocao="feliz")
                despesa.full_clean() 

    def test_valores_invalidos(self):
        for valor in ["-10.00", "0.00", "5000.01", "9000.00"]:
            with self.subTest(valor=valor):
                despesa = Despesa(usuario=self.usuario, valor=Decimal(valor),
                                  categoria="lazer", data=date(2026, 12, 1),
                                  emocao="feliz")
                with self.assertRaises(ValidationError):
                    despesa.full_clean()


class ReceitaValorLimiteTest(TestCase):
    def test_valores_validos(self):
        for valor in ["0.01", "0.02", "5000.01", "100000.00"]:
            with self.subTest(valor=valor):
                form = ReceitaForm(data=dados_receita(valor=valor))
                self.assertTrue(form.is_valid(), form.errors)

    def test_valores_invalidos(self):
        for valor in ["-1.00", "0.00"]:
            with self.subTest(valor=valor):
                form = ReceitaForm(data=dados_receita(valor=valor))
                self.assertFalse(form.is_valid())
                self.assertIn("valor", form.errors)


class DespesaFormTest(TestCase):
    def test_formulario_completo_e_valido(self):
        self.assertTrue(DespesaForm(data=dados_despesa()).is_valid())

    def test_categoria_fora_da_lista_e_recusada(self):
        form = DespesaForm(data=dados_despesa(categoria="viagem"))
        self.assertFalse(form.is_valid())
        self.assertIn("categoria", form.errors)

    def test_tipos_de_lancamento_aceitos(self):
        for lancamento in ["recorrente", "parcelado", "unico"]:
            with self.subTest(lancamento=lancamento):
                form = DespesaForm(data=dados_despesa(lancamento=lancamento))
                self.assertTrue(form.is_valid(), form.errors)

    def test_campos_obrigatorios(self):
        for campo in ["valor", "categoria", "data", "emocao"]:
            with self.subTest(campo=campo):
                form = DespesaForm(data=dados_despesa(**{campo: ""}))
                self.assertFalse(form.is_valid())
                self.assertIn(campo, form.errors)

    def test_descricao_e_opcional(self):
        self.assertTrue(DespesaForm(data=dados_despesa(descricao="")).is_valid())


class NovaDespesaViewTest(TestCase):
    def setUp(self):  
        self.usuario = criar_usuario(saldo=Decimal("1000.00"))
        self.client.force_login(self.usuario)
        self.url = reverse("nova_despesa")

    def test_despesa_valida_e_salva_e_diminui_o_saldo(self):
        # Act
        resposta = self.client.post(self.url, dados_despesa(valor="150.50"))
        # Assert
        self.assertRedirects(resposta, reverse("home"), fetch_redirect_response=False)
        self.assertEqual(Despesa.objects.filter(usuario=self.usuario).count(), 1)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.saldo, Decimal("849.50"))

    def test_despesa_maior_que_o_saldo_deixa_saldo_negativo(self):
        self.client.post(self.url, dados_despesa(valor="1500.00"))

        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.saldo, Decimal("-500.00"))

    def test_despesa_invalida_nao_salva_e_nao_altera_o_saldo(self):
        resposta = self.client.post(self.url, dados_despesa(valor="5000.01"))

        self.assertEqual(resposta.status_code, 200)  
        self.assertFalse(Despesa.objects.exists())
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.saldo, Decimal("1000.00"))

    def test_despesa_fica_vinculada_ao_usuario_logado(self):
        self.client.post(self.url, dados_despesa())
        self.assertEqual(Despesa.objects.get().usuario, self.usuario)

    def test_get_exibe_formulario_com_hoje_e_ontem(self):
        resposta = self.client.get(self.url)

        self.assertEqual(resposta.status_code, 200)
        self.assertTemplateUsed(resposta, "transacoes/nova_despesa.html")
        hoje, ontem = resposta.context["today"], resposta.context["yesterday"]
        self.assertEqual((hoje - ontem).days, 1)

    def test_visitante_nao_logado_nao_registra_despesa(self):
        self.client.logout()

        resposta = self.client.post(self.url, dados_despesa())

        self.assertEqual(resposta.status_code, 302)
        self.assertFalse(Despesa.objects.exists())


class NovaReceitaViewTest(TestCase):
    def setUp(self):
        self.usuario = criar_usuario(saldo=Decimal("1000.00"))
        self.client.force_login(self.usuario)
        self.url = reverse("nova_receita")

    def test_receita_valida_e_salva_e_aumenta_o_saldo(self):
        # Act
        resposta = self.client.post(self.url, dados_receita(valor="250.25"))
        # Assert
        self.assertRedirects(resposta, reverse("home"), fetch_redirect_response=False)
        self.assertEqual(Receita.objects.filter(usuario=self.usuario).count(), 1)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.saldo, Decimal("1250.25"))

    def test_receita_invalida_nao_salva_e_nao_altera_o_saldo(self):
        self.client.post(self.url, dados_receita(valor="0.00"))

        self.assertFalse(Receita.objects.exists())
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.saldo, Decimal("1000.00"))

    def test_receita_e_despesa_em_sequencia_atualizam_o_saldo(self):
        self.client.post(self.url, dados_receita(valor="300.00"))
        self.client.post(reverse("nova_despesa"), dados_despesa(valor="100.00"))

        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.saldo, Decimal("1200.00"))


class HistoricoViewTest(TestCase):
    def setUp(self):
        self.ana = criar_usuario()
        self.bia = criar_usuario(email="bia@email.com")
        dia1, dia2 = date(2026, 12, 1), date(2026, 12, 2)

        Receita.objects.create(usuario=self.ana, valor=Decimal("100"), data=dia2, emocao="feliz")
        Despesa.objects.create(usuario=self.ana, valor=Decimal("30"), data=dia1,
                               categoria="lazer", emocao="normal")
        Despesa.objects.create(usuario=self.ana, valor=Decimal("20"), data=dia1,
                               categoria="saude", emocao="ansioso")
        Despesa.objects.create(usuario=self.bia, valor=Decimal("999"), data=dia1,
                               categoria="compras", emocao="empolgado")

        self.client.force_login(self.ana)
        self.url = reverse("historico")

    def test_transacoes_agrupadas_por_data_da_mais_recente_para_a_mais_antiga(self):
        transacoes = self.client.get(self.url).context["transacoes"]
        datas = [data for data, _grupo in transacoes]
        self.assertEqual(datas, [date(2026, 12, 2), date(2026, 12, 1)])

    def test_cada_grupo_separa_receitas_e_despesas(self):
        transacoes = dict(self.client.get(self.url).context["transacoes"])

        self.assertEqual(len(transacoes[date(2026, 12, 1)]["despesas"]), 2)
        self.assertEqual(len(transacoes[date(2026, 12, 1)]["receitas"]), 0)
        self.assertEqual(len(transacoes[date(2026, 12, 2)]["receitas"]), 1)

    def test_historico_nao_mostra_transacoes_de_outro_usuario(self):
        transacoes = self.client.get(self.url).context["transacoes"]

        for _data, grupo in transacoes:
            for item in grupo["receitas"] + grupo["despesas"]:
                with self.subTest(item=item.pk):
                    self.assertEqual(item.usuario, self.ana)

    def test_historico_exige_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)
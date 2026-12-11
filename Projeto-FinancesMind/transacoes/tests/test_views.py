from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from transacoes.models import Despesa, Receita
from transacoes.tests.utils import criar_usuario, dados_despesa, dados_receita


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

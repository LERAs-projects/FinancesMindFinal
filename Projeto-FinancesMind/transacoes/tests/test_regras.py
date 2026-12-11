from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from transacoes.forms import DespesaForm, ReceitaForm
from transacoes.models import Despesa
from transacoes.tests.utils import criar_usuario, dados_despesa, dados_receita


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

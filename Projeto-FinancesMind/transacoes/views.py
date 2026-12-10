from django.shortcuts import render, redirect
from collections import defaultdict
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.decorators import login_required
from .forms import *
from django.db.models import F


# Create your views here.
@login_required
def novaDespesa(request):

    today = timezone.localdate()
    yesterday = today - timedelta(days=1)

    if request.method == "POST":
        form = DespesaForm(request.POST)
        if form.is_valid():
            despesa = form.save(commit=False)
            despesa.usuario = request.user
            despesa.save()

            valor = form.cleaned_data["valor"]
        
            request.user.__class__.objects.filter(
                pk=request.user.pk
            ).update(saldo=F("saldo") - valor)
            return redirect("home")
    else:
        form = DespesaForm()

    return render(
        request,
        "transacoes/nova_despesa.html",
        {"form": form, "today": today, "yesterday": yesterday},
    )

@login_required
@login_required
def novaReceita(request):
    today = timezone.localdate()
    yesterday = today - timedelta(days=1)

    if request.method == "POST":
        form = ReceitaForm(request.POST)

        if form.is_valid():
            receita = form.save(commit=False)
            receita.usuario = request.user
            receita.save()
            valor = form.cleaned_data["valor"]

            request.user.__class__.objects.filter(
                pk=request.user.pk
            ).update(saldo=F("saldo") + valor)

            return redirect("home")
    else:
        form = ReceitaForm()

    return render(
        request,
        "transacoes/nova_receita.html",
        {"form": form, "today": today, "yesterday": yesterday},
    )

@login_required
def historico(request):
    pesquisa = request.GET.get("pesquisa", "").strip()

    receitas = Receita.objects.filter(usuario=request.user)
    despesas = Despesa.objects.filter(usuario=request.user)

    if pesquisa:
        from django.db.models import Q
        from .models import CATEGORIA_CHOICES

        categorias = [
            codigo for codigo, nome in CATEGORIA_CHOICES
            if pesquisa.casefold() in codigo.casefold()
            or pesquisa.casefold() in nome.casefold()
        ]

        filtro_despesa = Q(descricao__icontains=pesquisa)
        if categorias:
            filtro_despesa |= Q(categoria__in=categorias)

        if "despesa" in pesquisa.casefold():
            filtro_despesa |= Q(pk__isnull=False)

        despesas = despesas.filter(filtro_despesa)

        filtro_receita = Q(descricao__icontains=pesquisa)
        if "receita" in pesquisa.casefold():
            filtro_receita |= Q(pk__isnull=False)
        receitas = receitas.filter(filtro_receita)

    receitas = receitas.order_by("data")
    despesas = despesas.order_by("data")

    grupos = defaultdict(lambda: {"receitas": [], "despesas": []})

    for receita in receitas:
        grupos[receita.data]["receitas"].append(receita)

    for despesa in despesas:
        grupos[despesa.data]["despesas"].append(despesa)

    transacoes = sorted(grupos.items(), reverse=True)

    return render(
        request,
        "transacoes/historico.html",
        {"transacoes": transacoes, "pesquisa": pesquisa},
    )
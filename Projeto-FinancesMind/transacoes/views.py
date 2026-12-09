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
    receitas = Receita.objects.filter(usuario=request.user).order_by("data")

    despesas = Despesa.objects.filter(usuario=request.user).order_by("data")

    grupos = defaultdict(lambda: {"receitas": [], "despesas": []})

    for r in receitas:
        grupos[r.data]["receitas"].append(r)

    for d in despesas:
        grupos[d.data]["despesas"].append(d)

    transacoes = sorted(grupos.items())

    return render(
        request,
        "transacoes/historico.html",
        {"transacoes": transacoes}
    )
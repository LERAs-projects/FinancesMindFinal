from django.shortcuts import render, redirect
from .forms import RegistroEmocao
from .models import Diario
from django.utils.dateparse import parse_date
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required

@login_required
def diario_view(request):
    return render(request, 'diario/diario.html')

@login_required
def listar_registros(request):
    registros = Diario.objects.filter(usuario=request.user)

    dados = []

    for registro in registros:
        dados.append({
            'data': registro.data.strftime('%Y-%m-%d'),
            'emocao': registro.emocao,
            'motivos': registro.motivos,
            'texto': registro.texto,
        })

    return JsonResponse(dados, safe=False)

@login_required
def registrar_emocao(request, data):
    data = parse_date(data)
    
    if request.method == 'POST':

        if Diario.objects.filter(usuario=request.user, data=data).exists():
            return JsonResponse({
                'erro': 'Já existe um registro para esta data.'
            }, status=400)
        
        form = RegistroEmocao(request.POST)
        if form.is_valid():
            registro = form.save(commit=False)
            registro.data = data
            registro.usuario = request.user
            registro.save()

            return JsonResponse({
                'mensagem': 'Registro salvo com sucesso!'
            })
        
        return JsonResponse({
            'erros': form.errors
        }, status=400)
    else:
        form = RegistroEmocao()

    return render(request, 'diario/diario.html', {'form': form})

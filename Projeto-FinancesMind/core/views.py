from django.shortcuts import render
from .models import Pin, Video

# Create your views here.


def home(request):
    # usuario = request.user
    # despesas = usuario.despesas.all()
    # receitas = usuario.receitas.all()

    pins = Pin.objects.order_by('-id')[:6]
    videos = Video.objects.order_by('-id')[:6]

    contexto = {
        "dicas": pins,
        "videos": videos,
    }
    return render(request, "core/index.html", context=contexto)

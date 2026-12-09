from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Pin, Video

# Create your views here.

@login_required
def home(request):
    # usuario = request.user
    # despesas = usuario.despesas.all()
    # receitas = usuario.receitas.all()

    pins = Pin.objects.order_by('-id')[:6]
    videos = Video.objects.order_by('-id')[:6]

    pins_curtidos_ids = set(
        request.user.pins_curtidos.values_list("id", flat=True)
    )

    contexto = {
        "dicas": pins,
        "videos": videos,
        "pins_curtidos_ids": pins_curtidos_ids,
    }
    return render(request, "core/index.html", context=contexto)

@login_required
def curtir_pin(request, pin_id):
    pin = get_object_or_404(Pin, id=pin_id)

    usuario = request.user

    if usuario.pins_curtidos.filter(id=pin.id).exists():
        usuario.pins_curtidos.remove(pin)
    else:
        usuario.pins_curtidos.add(pin)

    return redirect("home")
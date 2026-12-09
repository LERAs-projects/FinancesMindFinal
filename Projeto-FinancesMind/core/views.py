from django.shortcuts import render
from django.contrib.auth.decorators import login_required

# Create your views here.

@login_required
def home(request):
    # usuario = request.user
    # despesas = usuario.despesas.all()
    # receitas = usuario.receitas.all()

    return render(request, "core/index.html")

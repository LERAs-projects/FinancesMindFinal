from django.urls import path
from .views import *

app_name = "diario"

urlpatterns = [
    path('', diario_view, name='diario'),
    path('listar-registros/', listar_registros, name='listar_registros'),
    path('registrar-emocao/<str:data>/', registrar_emocao, name='registrar_emocao'),
]


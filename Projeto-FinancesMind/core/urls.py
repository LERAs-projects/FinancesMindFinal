from django.urls import path, include
from .views import *

urlpatterns = [
    path("", home, name="home"),
    path("pins/<int:pin_id>/curtir/", curtir_pin, name="curtir_pin"),
]

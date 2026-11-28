from django.urls import path
from . import views

urlpatterns = [
    path("", views.pagina),
    path("api/lendas/", views.lendas),
    path("api/lendas/<int:id>/", views.lenda_detalhe),
]

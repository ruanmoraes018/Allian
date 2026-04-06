# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("lista/", views.lista_conferencia, name="lista-conferencia"),
    path("add/", views.add_conferencia, name="add-conferencia"),
    path("<int:pk>/", views.detalhe_conferencia, name="detalhe-conferencia"),
    path("<int:pk>/delete/", views.deletar_conferencia, name="deletar-conferencia"),
    path("<int:pk>/finalizar/", views.finalizar_conferencia, name="finalizar-conferencia"),

    path("api/<int:pk>/sync/", views.conferencia_sync, name="conferencia-sync"),
    path("api/<int:pk>/observacao/", views.conferencia_observacao, name="conferencia-observacao"),
    path('api/<int:pk>/itens/', views.conferencia_itens, name='conferencia-itens'),
]

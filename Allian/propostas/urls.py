from django.urls import path
from . import views
urlpatterns = [
    path("lista/", views.lista_propostas, name='lista-propostas'),
    path("mudar_situacao/<int:id>/", views.mudar_situacao, name='mudar-situacao'),
    path("adicionar/", views.adicionar_proposta, name='adicionar-proposta'),
    path("atualizar/<int:id>/", views.atualizar_proposta, name='atualizar-proposta'),
    path("deletar/<int:id>/", views.deletar_proposta, name='deletar-proposta'),
    path('gerar_proposta/<int:id>/', views.pdf_prop_html, name='gerar_proposta'),
]

from django.urls import path
from . import views
urlpatterns = [
    path('lista/', views.lista_titulos, name='lista-titulos'),
    path('lista_ajax/', views.lista_titulos_ajax, name='lista_titulos_ajax'),
    path('detalhes_ajax/<int:titulo_id>/', views.detalhes_titulos_ajax, name='detalhes_titulos_ajax'),
    path('adicionar/', views.adicionar_titulo, name='adicionar-titulo'),
    path('atualizar/<int:id>/', views.atualizar_titulo, name='atualizar-titulo'),
    path('deletar/<int:id>/', views.deletar_titulo, name='deletar-titulo'),
    path('alterar_situacao_titulo/<int:id>', views.alterar_situacao_titulo, name='alt-sit-tit'),
    # path('gerar_os_pdf/<int:id>/', views.gerar_os_pdf, name='gerar_os_pdf'),
]

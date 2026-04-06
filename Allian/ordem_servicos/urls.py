from django.urls import path
from . import views
urlpatterns = [
    path('lista/', views.lista_os, name='lista-os'),
    path('lista_ajax/', views.lista_os_ajax, name='lista_os_ajax'),
    path('detalhes_ajax/<int:os_id>/', views.detalhes_os_ajax, name='detalhes_os_ajax'),
    path('adicionar/', views.adicionar_os, name='adicionar-os'),
    path('atualizar/<int:id>/', views.atualizar_os, name='atualizar-os'),
    path('deletar/<int:id>/', views.deletar_os, name='deletar-os'),
    path('alterar_situacao_os1/<int:id>', views.alterar_situacao_os1, name='alterar-situacao-os1'),
    path('alterar_situacao_os2/<int:id>', views.alterar_situacao_os2, name='alterar-situacao-os2'),
    path('alterar_situacao_os3/<int:id>', views.alterar_situacao_os3, name='alterar-situacao-os3'),
    path('gerar_os_pdf/<int:id>/', views.gerar_os_pdf, name='gerar_os_pdf'),
]

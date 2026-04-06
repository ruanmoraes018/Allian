from django.urls import path
from . import views
urlpatterns = [
    path("lista/", views.lista_visitas, name='lista-visitas'),
    path("lista_ajax/", views.lista_visitas_ajax, name='lista_visitas_ajax'),
    path('visita/atualizar-em-massa/', views.atualizar_visitas_em_massa, name='atualizar_visitas_em_massa'),
    path("adicionar/", views.adicionar_visita, name='adicionar-visita'),
    path("clonar/<int:id>/", views.clonar_visita, name='clonar-visita'),
    path("atualizar/<int:id>/", views.atualizar_visita, name='atualizar-visita'),
    path("deletar/<int:id>/", views.deletar_visita, name='deletar-visita'),
    path('finalizar_visita/<int:id>', views.finalizar_visita, name='finalizar-visita'),
    path('gerar_visitas/', views.gerar_visitas_view, name='gerar_visitas'),
    # path('whatsapp/', views.whatsapp_webhook, name='whatsapp_webhook'),
    # path('gerar_pdf_visita_cupom/<int:id>/', views.gerar_pdf_visita_cupom, name='gerar_pdf_visita_cupom'),
    # path('gerar_pdf_visita_a4/<int:id>/', views.gerar_pdf_visita_a4, name='gerar_pdf_visita_a4'),
]

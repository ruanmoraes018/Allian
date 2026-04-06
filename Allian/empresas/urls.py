from django.urls import path
from . import views
from detalhes.views import ListaComputadores, AdicionarComputador, AtualizarComputador, DeletarComputador
urlpatterns = [
    path("", views.dashboard, name='dashboard'),
    path("empresas/", views.lista_empresas, name='lista-empresas'),
    path('empresas/lista_ajax/', views.lista_empresas_ajax, name='lista_empresas_ajax'),
    path("empresas/add/", views.adicionar_empresa, name='adicionar-empresa'),
    path('empresas/att/<int:id>/', views.atualizar_empresa, name='atualizar-empresa'),
    path('empresas/del/<int:id>/', views.deletar_empresa, name='deletar-empresa'),
    path('empresas/pdf.inst/<int:id>/', views.pdf_inst_html, name='pdf_instalacao'),
    path('empresas/pdf.att.d/<int:id>/', views.pdf_att_d_html, name='pdf_alt_dados'),
    path('empresas/pdf.add.f/<int:id>', views.pdf_add_f_html, name='pdf_adicao_filial'),
    path('empresas/pdf.susp/<int:id>/', views.pdf_susp_f_html, name='pdf_suspensao'),
    path('empresas/g.doc.s/<int:id>/', views.gerar_pdf_suspensao, name='gerar_pdf_suspensao'),
    path('empresas/pdf.canc/<int:id>/', views.pdf_canc_f_html, name='pdf_cancelamento'),
    path('empresas/pdf.mig/<int:id>/', views.pdf_migracao, name='pdf_migracao'),
    path('empresas/g.doc.c/<int:id>/', views.gerar_pdf_cancelamento, name='gerar_pdf_cancelamento'),
    path('empresas/g.doc.m/<int:id>/', views.gerar_pdf_migracao, name='gerar_pdf_migracao'),
    path('empresas/att.lt/', views.atualizar_empresas_em_massa, name='atualizar_empresas_em_massa'),
    path('empresas/g.pdf.xml/', views.gerar_pdf_xml_html, name='gerar_pdf_xml'),
    path('empresas/g.pdf.rel/', views.gerar_pdf_tp_mens_html, name='gerar_pdf_relatório'),
    path('empresas/g.pdf/', views.gerar_pdf_emp_html, name='gerar_pdf'),
    path('empresas/env.msg/<int:id>/', views.enviar_mens_zap, name='enviar_mens_zap'),
    path('empresas/env.msg.tds/', views.enviar_mens_zap_todos, name='enviar_mens_zap_todos'),

    path("empresas/<int:id>/pc/", ListaComputadores, name='lista-computadores'),
    path("empresas/<int:id>/pc/add/", AdicionarComputador, name='adicionar-computador'),
    path('empresas/<int:id>/pc/att/<int:pk>/', AtualizarComputador, name='atualizar-computador'),
    path('empresas/<int:id>/pc/del/<int:pk>/', DeletarComputador, name='deletar-computador'),

    path('empresas/rel.emp.pix/', views.rel_emp_pix, name="rel-emp-pix"),

    path('empresas/att-dt-cert/', views.atualizar_certificado, name="atualizar-certificado"),

    path('logout/', views.logout_view, name='logout-view'),

    # API

    path("api/empresas/", views.listar_empresas_api),
    path("api/empresas-atrasadas/", views.listar_empresas_atrasadas_api),
    path("api/atualizar-mensalidade/", views.atualizar_mensalidade_api),

    path("webhook/whatsapp/", views.webhook_whatsapp, name="webhook_whatsapp"),

    path('inbox/', views.inbox_view, name='inbox_view'),
    path('api/inbox/', views.inbox_list_api, name='inbox_list_api'),
    path('api/inbox/<str:numero>/mark_read/', views.inbox_mark_read, name='inbox_mark_read'),

    path('chat/<str:numero>/', views.chat_view, name='chat_view'),
    path('api/chat/<str:numero>/messages/', views.chat_messages_api, name='chat_messages_api'),
    path('api/chat/<str:numero>/send/', views.chat_send_api, name='chat_send_api'),
    path("api/chat/<str:numero>/status_delta/", views.chat_status_delta_api),
    path("api/chat/<str:numero>/info/", views.chat_info_api),

    # ✅ NOVO: página “WhatsApp Web” (sidebar + chat em uma tela)
    path('app/whatsapp/', views.whatsapp_app_view, name='whatsapp_app_view'),

    # ✅ NOVO: upload de mídia (foto/vídeo/documento)
    path('api/chat/<str:numero>/upload_media/', views.chat_upload_media, name='chat_upload_media'),

    path("geocoding/", views.geocoding, name="geocoding"),

    path('guia/', views.guia, name='guia'),
    path('tutorial/', views.tutorial, name='tutorial'),
    path('supermercados/', views.supe, name='supe'),
    path('acougues/', views.acou, name='acou'),
    path('vestuarios/', views.vest, name='vest'),
    path('armarinhos/', views.arma, name='arma'),
    path('bijuterias/', views.biju, name='biju'),
    path('auto-pecas/', views.auto, name='auto'),
    path('moto-pecas/', views.moto, name='moto'),
    path('mat-construcao/', views.mate, name='mate'),
    path('panificadoras/', views.pani, name='pani'),
    path('agronegocio/', views.agro, name='agro'),
]

from django.urls import path
from . import views
urlpatterns = [
    path('lista/', views.lista_tarefas, name='lista-tarefas'),
    path('tarefas/atualizar-em-massa/', views.atualizar_tarefas_em_massa, name='atualizar_tarefas_em_massa'),
    path('adicionar/', views.adicionar_tarefas, name='adicionar-tarefa'),
    path('atualizar/<int:id>/', views.atualizar_tarefa, name='atualizar-tarefa'),
    path('deletar/<int:id>/', views.deletar_tarefa, name='deletar-tarefa'),
    path('mudar_status/<int:id>', views.mudar_status, name='mudar-status'),
    path('colaboradores/', views.lista_colaboradores, name='lista-colaboradores'),
    path('colaboradores/add/', views.add_colaborador, name='add-colaborador'),
    path('colaboradores/att/<int:id>/', views.att_colaborador, name='att-colaborador'),
    path('colaboradores/del/<int:id>/', views.del_colaborador, name='del-colaborador'),
    path('colaboradores/att.sit.col/<int:id>', views.alt_sit_col, name='alt-sit-col'),
]

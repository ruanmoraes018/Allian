from django.contrib import admin
from .models import Tarefa, Colaborador

admin.site.register(Tarefa)

class ColaboradorAdmin(admin.ModelAdmin):
    # Define as colunas que serão exibidas
    list_display = ('nome_colaborador', 'situacao')

# Registra o modelo e a configuração personalizada no admin
admin.site.register(Colaborador, ColaboradorAdmin)

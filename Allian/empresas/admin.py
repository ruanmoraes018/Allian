from django.contrib import admin
from .models import Empresa

@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = ('id_sistema', 'razao_social', 'nome', 'cnpj')
    search_fields = ('razao_social', 'nome', 'cnpj')
    list_filter = ('situacao',)
    ordering = ('nome', 'razao_social')
    list_per_page = 20
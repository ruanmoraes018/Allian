from django.contrib import admin
from .models import Conferencia, ItemConferencia

class ItemConferenciaInline(admin.TabularInline):
    model = ItemConferencia
    extra = 0
    fields = ('conferencia', 'codigo', 'quantidade')
    show_change_link = True

@admin.register(Conferencia)
class ConferenciaAdmin(admin.ModelAdmin):
    list_display = ('id', 'descricao', 'situacao', 'criado_em', 'finalizado_em', 'observacao')
    search_fields = ('id', 'descricao', 'observacao')
    inlines = [ItemConferenciaInline]
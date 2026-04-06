import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Allian.settings")
django.setup()

from empresas.models import Empresa
from titulos.models import Titulo
from datetime import datetime, timezone, date
import time

def atualizar_mensalidades():
    hoje = date.today()
    empresas = Empresa.objects.filter(situacao='Ativo')
    for e in empresas:
        if not e.data_ultima_att or e.data_ultima_att.month != hoje.month:
            ciclo_reiniciado = False
            if e.mes_atual < 12:
                e.mes_atual += 1
            else:
                e.mes_atual = 1  # reinício do ciclo
                ciclo_reiniciado = True
                e.reajuste = "Sim"
            e.data_ultima_att = hoje
            e.save()
            if e.mes_atual > 1:
                e.reajuste = "Não"
            if ciclo_reiniciado:
                print(f'{e.nome}: Novo ciclo iniciado. Parcela 1/12 - Verificar reajuste.')
            else:
                print(f'{e.nome}: Parcela atualizada para {e.mes_atual}/12.')
    print('Mensalidades atualizadas com sucesso!')

if __name__ == "__main__":
    # Roda sempre às 03:00
    atualizar_mensalidades()
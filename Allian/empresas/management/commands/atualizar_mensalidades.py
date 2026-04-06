from django.core.management.base import BaseCommand
from datetime import date
from empresas.models import Empresa

class Command(BaseCommand):
    help = 'Atualiza o contador de mensalidades das empresas'

    def handle(self, *args, **kwargs):
        hoje = date.today()
        empresas = Empresa.objects.filter(situacao='Ativo')

        for e in empresas:
            # Verifica se ainda não foi atualizado neste mês
            if not e.data_ultima_att or e.data_ultima_att.month != hoje.month:
                ciclo_reiniciado = False

                if e.mes_atual < 12:
                    e.mes_atual += 1
                else:
                    e.mes_atual = 1  # reinício do ciclo
                    ciclo_reiniciado = True

                e.data_ultima_att = hoje
                e.save()

                # Mensagem para log (só visível no terminal ou no log)
                if ciclo_reiniciado:
                    self.stdout.write(
                        f'{e.nome}: Novo ciclo iniciado. Parcela 1/12 - Verificar reajuste.'
                    )
                else:
                    self.stdout.write(
                        f'{e.nome}: Parcela atualizada para {e.mes_atual}/12.'
                    )

        self.stdout.write(self.style.SUCCESS('Mensalidades atualizadas com sucesso!'))
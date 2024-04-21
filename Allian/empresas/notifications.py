from notifications.signals import notify
from django.utils import timezone
from .models import Empresa  # Importe seus modelos aqui
from membros.models import Membro

def notificar_aniversario_membro(membro):
    """
    Função para enviar uma notificação se o aniversário do membro estiver próximo.
    """
    if not isinstance(membro, Membro):
        return

    data_aniversario = membro.data_nascimento

    # Verifica se o aniversário ocorre nos próximos 7 dias
    hoje = timezone.now().date()
    data_proximo_aniversario = data_aniversario.replace(year=hoje.year)

    if data_proximo_aniversario < hoje:
        data_proximo_aniversario = data_proximo_aniversario.replace(year=hoje.year + 1)

    if (data_proximo_aniversario - hoje).days <= 7:
        notify.send(
            sender=None,
            recipient=membro.empresa.responsavel,
            verb='O membro {} da sua empresa está prestes a fazer aniversário em {}'.format(
                membro.nome, data_proximo_aniversario.strftime('%d/%m/%Y')
            ),
            description='Não se esqueça de preparar os parabéns!',
            level='info'
        )

def notificar_certificado_vencido(empresa):
    """
    Função para enviar uma notificação se um certificado da empresa estiver vencido.
    """
    if not isinstance(empresa, Empresa):
        return

    certificados_vencidos = empresa.certificados.filter(data_validade__lte=timezone.now())

    for certificado in certificados_vencidos:
        notify.send(
            sender=None,
            recipient=empresa.responsavel,
            verb='O certificado da sua empresa "{}" está vencido desde {}'.format(
                empresa.nome, certificado.data_validade.strftime('%d/%m/%Y')
            ),
            description='Por favor, tome as medidas necessárias para renovar o certificado.',
            level='warning'
        )

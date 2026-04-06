from django.core.paginator import Paginator
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from datetime import date, datetime, timedelta
from io import BytesIO
from reportlab.graphics.barcode import code128
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from django.http import HttpResponse
from .forms import OSForm
from .models import OrdemServico
from titulos.models import Titulo
from django.db.models import Q, CharField
from django.http import JsonResponse
from django.db.models.functions import Concat, Substr
import json
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from pixqrcodegen.pixqrcodegen import Payload
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image
from titulos.forms import TituloOSForm

@login_required
def lista_os(request):
    hoje = date.today()
    tp = request.GET.get('tp')
    search = request.GET.get('search')
    filter_status = request.GET.get('sit')
    dt_ini = request.GET.get('dt_ini')
    dt_fim = request.GET.get('dt_fim')
    por_dt = request.GET.get('por_dt')
    reg = request.GET.get('reg', '10')
    cliente = request.GET.get('cliente')
    os = OrdemServico.objects.filter(user=request.user)
    if tp == 'desc' and search:os = os.filter(Q(descricao__icontains=search) | Q(descricao__icontains=search.lower()) | Q(descricao__icontains=search.upper()))
    elif tp == 'cod' and search:
        try:
            codigo = int(search)
            os = os.filter(id=codigo)
        except ValueError:
            os = OrdemServico.objects.none()
    os = os.annotate(data_emissao_sortable=Concat(Substr('data_emissao', 7, 4),Substr('data_emissao', 4, 2),Substr('data_emissao', 1, 2),))
    if not search and not filter_status and not por_dt and not cliente:
        hoje_sort = hoje.strftime('%Y%m%d')
        os = os.filter(data_emissao_sortable=hoje_sort, situacao='Aberta')
    if cliente:os = os.filter(cliente=cliente)
    if por_dt == 'Sim' and dt_ini and dt_fim:
        try:
            dt_ini_dt = datetime.strptime(dt_ini, '%d/%m/%Y')
            dt_fim_dt = datetime.strptime(dt_fim, '%d/%m/%Y')
            dt_ini_sort = dt_ini_dt.strftime('%Y%m%d')
            dt_fim_sort = dt_fim_dt.strftime('%Y%m%d')
            os = os.filter(data_emissao_sortable__gte=dt_ini_sort, data_emissao_sortable__lte=dt_fim_sort)
        except ValueError: os = OrdemServico.objects.none()
    if filter_status == 'Aberta': os = os.filter(situacao=filter_status)
    if filter_status == 'Finalizada': os = os.filter(situacao=filter_status)
    if filter_status == 'Cancelada': os = os.filter(situacao=filter_status)
    if filter_status == 'Todas': os = os.filter(user=request.user)
    if reg == 'todas': num_pagina = os.count()
    else:
        try: num_pagina = int(reg)
        except ValueError: num_pagina = 10
    for ordem in os:
        ordem.vl_tot = sum(float(item.get('valor', '0').replace(',', 'X').replace('.', ',').replace('X', '.')) for item in ordem.valores)
        ordem.vl_tot = f"{ordem.vl_tot:.2f}".replace('.', ',')
    os = os.order_by('data_emissao_sortable')
    paginator = Paginator(os, num_pagina)
    page = request.GET.get('page')
    os_page = paginator.get_page(page)
    return render(request, 'os/lista-os.html', {'os': os_page, 'search': search, 'tp': tp, 'sit': filter_status, 'dt_ini': dt_ini, 'dt_fim': dt_fim, 'por_dt': por_dt, 'reg': reg,})

@login_required
def lista_os_ajax(request):
    os = OrdemServico.objects.all()
    data = [{'id': item.id, 'protocolo': item.protocolo, 'serial': item.serial, 'situacao': item.situacao, 'data_emissao': item.data_emissao, 'data_entrega': item.data_entrega, 'telefone': item.telefone, 'descricao': item.descricao, 'cliente': {'id': item.cliente.id, 'nome': item.cliente.nome, 'empresa': {'id': item.cliente.empresa_cliente.id, 'nome': item.cliente.empresa_cliente.nome}}, 'defeito': item.defeito, 'colaborador': item.colaborador, 'solucao': item.solucao, 'itens': item.itens, 'vl_tot': item.vl_tot, 'obs': item.obs} for item in os]
    return JsonResponse(data, safe=False)

@login_required
def detalhes_os_ajax(request, os_id):
    try:
        os = OrdemServico.objects.get(pk=os_id)
        itens_data = []  # Inicializando a lista para armazenar os itens
        for item in os.valores:
            valor = str(item["valor"])  # Convertendo o valor para string
            texto = f"{item['produto']}"  # Produto como texto
            itens_data.append({'produto': texto, 'valor': valor})
        data = {'id': os.id, 'protocolo': os.protocolo, 'serial': os.serial, 'situacao': os.situacao, 'data_emissao': os.data_emissao, 'data_entrega': os.data_entrega, 'descricao': os.descricao, 'cliente': {'id': os.cliente.id, 'nome': os.cliente.nome, 'tel': os.cliente.tel, 'empresa': {'id': os.cliente.empresa_cliente.id, 'nome': os.cliente.empresa_cliente.nome}}, 'vl_tot': os.vl_tot, 'defeito': os.defeito, 'colaborador': os.colaborador, 'solucao': os.solucao, 'itens': itens_data, 'obs': os.obs}
        return JsonResponse(data)
    except OrdemServico.DoesNotExist:
        return JsonResponse({'error': 'Ordem de serviço não encontrada'}, status=404)

@login_required
def adicionar_os(request):
    if request.method == 'POST':
        form = OSForm(request.POST)
        if form.is_valid():
            ordem = form.save(commit=False)
            ordem.situacao = 'Aberta'
            ordem.telefone = ""
            ordem.itens = ""
            itens_os = request.POST.get('itens_os')
            try:
                ordem.valores = json.loads(itens_os) if itens_os else []
            except json.JSONDecodeError:
                messages.error(request, "Erro ao salvar itens.")
                return render(request, 'os/adicionar-os.html', {'form': form})

            ordem.user = request.user
            ordem.save()



            messages.success(request, 'O.S. adicionada com sucesso!')
            return redirect(f'/os/lista/?tp=cod&search={ordem.id}')
        else:
            error_messages = [
                f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!"
                for field in form if field.errors for error in field.errors
            ]
            return render(request, 'os/adicionar-os.html', {'form': form, 'error_messages': error_messages})
    else:
        form = OSForm()
    return render(request, 'os/adicionar-os.html', {'form': form})

@login_required
def atualizar_os(request, id):
    ordem = get_object_or_404(OrdemServico, pk=id)
    form = OSForm(instance=ordem)
    if request.method == 'POST':
        form = OSForm(request.POST, instance=ordem)
        itens_os = request.POST.get('itens_os', '')  # Padrão vazio
        if form.is_valid():
            try:
                if itens_os:
                    novos_itens = json.loads(itens_os)
                    if isinstance(novos_itens, list): ordem.valores = novos_itens  # Atualiza com novos itens
                    else:
                        messages.error(request, 'Formato de itens inválido.')
                        return render(request, 'os/atualizar-os.html', {'form': form, 'ordem': ordem})
                else: novos_itens = ordem.valores
                ordem.save()
                messages.success(request, 'O.S. atualizada com sucesso!')
                id_os = str(ordem.id)
                return redirect('/os/lista/?tp=cod&search=' + id_os)
            except json.JSONDecodeError:
                messages.error(request, 'Erro ao decodificar itens.')
                return render(request, 'os/atualizar-os.html', {'form': form, 'ordem': ordem})
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'os/atualizar-os.html', {'form': form, 'ordem': ordem, 'error_messages': error_messages})
    return render(request, 'os/atualizar-os.html', {'form': form, 'ordem': ordem})

@login_required
def deletar_os(request, id):
    ordem = get_object_or_404(OrdemServico, pk=id)
    ordem.delete()
    messages.success(request, 'O.S. deletada com sucesso!')
    return redirect('/os/lista/')

@login_required
def alterar_situacao_os1(request, id):
    ordem = get_object_or_404(OrdemServico, pk=id)
    data_e_hora = datetime.now()
    if(ordem.situacao == 'Aberta'):
        ordem.data_entrega = data_e_hora.strftime('%d/%m/%Y - %H:%M')
        ordem.situacao = 'Finalizada'
        messages.success(request, 'O.S finalizada com êxito!')
        # Criar título vinculado à O.S.
        dt_emissao = datetime.strptime(ordem.data_entrega, "%d/%m/%Y - %H:%M")
        dt_venc = dt_emissao + timedelta(days=30)

        total_valores = sum(float(item.get('valor', '0').replace(',', 'X').replace('.', ',').replace('X', '.')) for item in ordem.valores)

        if total_valores >= 0.01:  # Verifica antes de formatar

            vl_fin = f'{total_valores:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

            # Adiciona ao dicionário defaults
            defaults = {
                'user': request.user,
                'ordem_servico': ordem,
                'empresa_tit': ordem.cliente.empresa_cliente,
                'obs': ordem.obs,
                'vl_parc': vl_fin,  # Agora com o somatório correto
            }

            titulo, created = Titulo.objects.get_or_create(
                nr_tit=f'{ordem.id:02d}-01',
                situacao='Aberta',
                dt_emi=ordem.data_emissao,
                dt_venc=dt_venc.date(),
                defaults=defaults
            )

            if created:
                titulo.save()
    ordem.save()
    id_os = str(ordem.id)
    return redirect('/os/lista/?tp=cod&search=' + id_os)

@login_required
def alterar_situacao_os2(request, id):
    ordem = get_object_or_404(OrdemServico, pk=id)
    if(ordem.situacao == 'Finalizada'):
        ordem.situacao = 'Cancelada'
        messages.warning(request, 'O.S. cancelada com êxito!')
    ordem.save()
    id_os = str(ordem.id)
    return redirect('/os/lista/?tp=cod&search=' + id_os)

@login_required
def alterar_situacao_os3(request, id):
    ordem = get_object_or_404(OrdemServico, pk=id)
    if(ordem.situacao == 'Cancelada'):
        ordem.data_entrega = ''
        ordem.situacao = 'Aberta'
        messages.success(request, 'O.S. disponível para edição!')
    ordem.save()
    id_os = str(ordem.id)
    return redirect('/os/lista/?tp=cod&search=' + id_os)

def txt_mt_lin(c, x, y, texto, largura_maxima, altura_limite):
    palavras = texto.split(' ')
    linha_atual = ''
    y_inicial = y
    linha_espacamento = 1  # Espaçamento entre linhas
    for palavra in palavras:
        if c.stringWidth(linha_atual + palavra) <= largura_maxima:
            linha_atual += palavra + ' '
        else:
            c.drawString(x, y_inicial, linha_atual.strip())
            y_inicial -= linha_espacamento
            linha_atual = palavra + ' '
        if y_inicial <= altura_limite:
            break
    if y_inicial > altura_limite:
        c.drawString(x, y_inicial, linha_atual.strip())
    return y_inicial - linha_espacamento  # Retorna a nova posição Y após o texto

@login_required
def gerar_os_pdf(request, id):
    os = OrdemServico.objects.get(pk=id)
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    larg_pag, alt_pag = A4
    def desenhar_conteudo():
        nonlocal alt_pag
        c.drawImage('Allian/static/img/NOVA LOGO1.png', (larg_pag - 230) / 2, alt_pag - 120, width=225, height=80)
        alt_pag += 40
        code128.Code128(str(os.id), barWidth=2, barHeight=40).drawOn(c, 160*mm, alt_pag - 100)
        pdfmetrics.registerFont(TTFont('Courier_New', 'Allian/static/fonts/Courier_New.ttf'))
        pdfmetrics.registerFont(TTFont('Courier_New-Bold', 'Allian/static/fonts/Courier_New-Bold.ttf'))
        c.setFont('Courier_New', 12)
        c.setTitle(f'O.S. - {id} ({os.cliente})')
        c.drawString(515, alt_pag - 120, f'{os.id}')
        c.setFont('Courier_New-Bold', 16)
        c.line(40, alt_pag - 180, larg_pag - 40, alt_pag - 180)
        c.drawString((larg_pag - c.stringWidth(f'Ordem de Serviço - {os.id} ({os.situacao})')) / 2, alt_pag - 200, f'Ordem de Serviço - {os.id} ({os.situacao})')
        c.line(40, alt_pag - 210, larg_pag - 40, alt_pag - 210)
        alt_pag += 10
        for label, attr, x, y_offset in [
            ('Protocolo:', os.protocolo, 40, 240),
            ('Número de Série:', os.serial, 320, 240),
            ('Data de Emissão:', os.data_emissao, 40, 280),
            ('Data de Entrega:', os.data_entrega, 320, 280),
            ('Cliente:', os.cliente, 40, 320),
            ('Empresa:', os.cliente.empresa_cliente, 40, 360),
            ('Telefone:', os.cliente.tel, 320, 320),
            ('Descrição:', os.descricao, 320, 360)]:
            c.setFont('Courier_New-Bold', 10)
            c.drawString(x, alt_pag - y_offset, label)
            c.setFont('Courier_New', 10)
            c.drawString(x, alt_pag - y_offset - 20, str(attr))
            c.line(x, alt_pag - y_offset - 22, x + c.stringWidth(str(attr)), alt_pag - y_offset - 22)
        c.setFont('Courier_New-Bold', 10)
        c.drawString(40, alt_pag - 400, 'Defeito Apresentado:')
        c.setFont('Courier_New', 10)
        txt_mt_lin(c, 40, alt_pag - 420, f'{os.defeito}', 500, alt_pag - 700)
        c.setFont('Courier_New-Bold', 10)
        c.drawString(40, alt_pag - 440, 'Ação Realizada:')
        c.setFont('Courier_New', 10)
        txt_mt_lin(c, 40, alt_pag - 460, f'{os.solucao}', 500, alt_pag - 700)
        if os.valores:
            posicao_qr_y = 722.5
            c.saveState()
            c.translate(35, 727.5)
            c.rotate(90)
            c.setFont("Helvetica-Bold", 11)
            c.drawString(0, 0, "PAGUE COM PIX")
            c.restoreState()
            c.line(40, alt_pag - 470, larg_pag - 40, alt_pag - 470)
            c.drawString((larg_pag - c.stringWidth('ITENS UTILIZADOS NA O.S.', 'Courier_New-Bold', 10)) / 2, alt_pag - 482.5, 'ITENS UTILIZADOS NA O.S.')
            c.line(40, alt_pag - 490, larg_pag - 40, alt_pag - 490)
            c.setFont('Courier_New-Bold', 10)
            c.drawString(40, alt_pag - 500, 'IT:   | DESCRIÇÃO:                                                            | VALOR:')
            c.line(40, alt_pag - 503, 39.3 + c.stringWidth('IT:   | DESCRIÇÃO:                                                            | VALOR:', 'Courier_New-Bold', 10), alt_pag - 503)
            alt_pag -= 15
            c.setFont('Courier_New', 10)
            qtd_tot, soma_tot = 0, 0.00
            for item in os.valores:
                qtd_tot += 1
                valor = float(item["valor"].replace('.', '').replace(',', '.'))
                c.drawString(40, alt_pag - 500, f'{qtd_tot:03d}')
                c.drawString(87.5, alt_pag - 500, item['produto'])
                largura_valor = c.stringWidth(item["valor"], 'Courier_New', 10)
                c.drawString(555 - largura_valor, alt_pag - 500, item["valor"])
                alt_pag -= 15
                soma_tot += valor
                if alt_pag < 100:
                    c.showPage()
                    alt_pag = A4[1]
                    desenhar_conteudo()
                    break
            alt_pag -= 20
            total_formatado = f'{soma_tot:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
            if total_formatado != '0,00':
                valor = total_formatado.replace(',', '.')
                payload = Payload('RUAN MORAES DE ASSUNCAO', '+5591982817656', valor, 'CAPITAO POCO', f"OrdemServico{os.id}", diretorio='Allian/ordem_servicos/pixqrcodegen/')
                payload.gerarPayload()

                try:
                    c.drawImage('Allian/ordem_servicos/pixqrcodegen/pixqrcodegen.png', 40, posicao_qr_y, width=100, height=100)
                except Exception as e:
                    print(f"Erro ao carregar QR Code: {e}")
                    c.drawString(40, posicao_qr_y, "QR Code indisponível")
            c.setFont('Courier_New-Bold', 10)
            c.drawString(40, alt_pag - 480, f'Item: {qtd_tot:03d}')
            largura_valor = c.stringWidth(f'Valor Total (R$): R$ {total_formatado}', 'Courier_New-Bold', 10)
            c.drawString(555 - largura_valor, alt_pag - 480, f'Valor Total (R$): R$ {total_formatado}')
        c.setFont('Courier_New-Bold', 10)
        c.drawString(40, alt_pag - 500, 'Observações:')
        style = ParagraphStyle(name='Justify', alignment=TA_JUSTIFY, fontName="Courier_New-Bold", fontSize=10)
        obs_paragraph = Paragraph(os.obs, style)
        if '\n' in os.obs or len(os.obs) > 90: alt_pag -= 40
        else: alt_pag -= 30
        obs_paragraph.wrapOn(c, larg_pag - 150, alt_pag)
        obs_paragraph.drawOn(c, 40, alt_pag - 510)
        c.setFont('Courier_New-Bold', 16)
        c.drawString(45, alt_pag - 560, '_________________')
        c.drawString(380, alt_pag - 560, '_________________')
        c.setFont('Courier_New', 12)
        c.drawString(100, alt_pag - 580, 'Cliente')
        c.drawString(420, alt_pag - 580, 'Responsável')
    desenhar_conteudo()
    c.showPage()
    c.save()
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'filename="O.S. - {id} ({os.cliente}).pdf"'
    return response

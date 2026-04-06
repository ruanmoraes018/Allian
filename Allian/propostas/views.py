from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Proposta
from .forms import PropostaForm
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from django.http import HttpResponse
from datetime import datetime
from empresas.models import Empresa
import locale
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from django.template.loader import render_to_string
import os
import base64
from weasyprint import HTML
from django.contrib.staticfiles import finders
from PIL import Image

@login_required
def lista_propostas(request):
    search = request.GET.get('s')
    tp = request.GET.get('tp')
    reg = request.GET.get('reg', '10')
    situacao_filtro = request.GET.get('situacao_filtro', 'Aberta')
    propostas = Proposta.objects.filter(user=request.user, situacao_prop=situacao_filtro).order_by('nome_emp')
    if search:
        if tp == "desc":
            propostas = propostas.filter(nome_emp__icontains=search)
        else:
            propostas = propostas.filter(num_prop__icontains=search)
    if situacao_filtro in ['Aberta', 'Confirmada']:
        propostas = propostas.filter(situacao_prop=situacao_filtro)
    if reg == 'todas': num_pagina = propostas.count() or 1
    else:
        try: num_pagina = int(reg)  # Converte 'registros' em um número
        except ValueError: num_pagina = 10
    if filter != 'Todas':
        paginator = Paginator(propostas, num_pagina)  # 10 empresas por página
        page = request.GET.get('page')
        propostas = paginator.get_page(page)
    return render(request, 'propostas/lista_propostas.html', {'propostas': propostas, 's': search, 'tp': tp, 'situacao_filtro': situacao_filtro})

@login_required
def adicionar_proposta(request):
    if request.method == 'POST':
        form = PropostaForm(request.POST)
        if form.is_valid():
            proposta = form.save(commit=False)
            proposta.situacao_prop = "Aberta"
            proposta.num_prop = request.POST.get('num_prop')
            proposta.empresa = request.POST.get('empresa')
            proposta.nome_emp = request.POST.get('nome_emp')
            proposta.desc_imp = request.POST.get('desc_imp')
            proposta.sistema = request.POST.get('sistema')
            proposta.qtd_usu = request.POST.get('qtd_usu')
            proposta.vl_imp = request.POST.get('vl_imp')
            proposta.qtd_fil = request.POST.get('qtd_fil')
            proposta.dsct_imp = request.POST.get('dsct_imp')
            proposta.vl_fin_imp = request.POST.get('vl_fin_imp')
            proposta.desc_ass = request.POST.get('desc_ass')
            proposta.vl_ass = request.POST.get('vl_ass')
            proposta.qtd_ass = request.POST.get('qtd_ass')
            proposta.dsct_ass = request.POST.get('dsct_ass')
            proposta.vl_fin_ass = request.POST.get('vl_fin_ass')
            proposta.cidade = request.POST.get('cidade')
            proposta.data_prop = request.POST.get('data_prop')
            proposta.user = request.user
            proposta.data_confirmacao = ""
            proposta.obs = request.POST.get('obs')
            proposta.save()
            proposta.num_prop += str(proposta.id)
            proposta.save()
            messages.success(request, 'Proposta adicionada com sucesso!')
            return redirect('/propostas/lista/')
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'propostas/adicionar_proposta.html', {'form': form, 'error_messages': error_messages})
    else:
        form = PropostaForm()
    return render(request, 'propostas/adicionar_proposta.html', {'form': form})

@login_required
def atualizar_proposta(request, id):
    proposta = get_object_or_404(Proposta, pk=id)
    form = PropostaForm(instance=proposta)
    if(request.method == 'POST'):
        form = PropostaForm(request.POST, instance=proposta)
        if(form.is_valid()):
            proposta.situacao_prop = "Aberta"
            proposta.save()
            messages.success(request, 'Proposta atualizada com sucesso!')
            return redirect('/propostas/lista/')
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'propostas/atualizar_proposta.html', {'form': form, 'proposta': proposta, 'error_messages': error_messages})
    else:
        return render(request, 'propostas/atualizar_proposta.html', {'form': form, 'proposta': proposta})

@login_required
def deletar_proposta(request, id):
    proposta = get_object_or_404(Proposta, pk=id)
    proposta.delete()
    messages.success(request, 'Proposta deletada com sucesso!')
    return redirect('/propostas/lista/')

@login_required
def mudar_situacao(request, id):
    proposta = get_object_or_404(Proposta, pk=id)
    if(proposta.situacao_prop == 'Aberta'):
        proposta.situacao_prop = 'Confirmada'
    messages.success(request, 'Proposta Aceita com Sucesso! Favor, complete o cadastro da Empresa!')
    agora = datetime.now()
    proposta.data_confirmacao = agora.strftime('%d/%m/%Y')
    proposta.save()
    n = ""
    empresa = Empresa(
        mensalidade_atrasada="Em dia",
        dias_atrasado= 0,
        id_sistema="S/ID",
        situacao="Ativo",
        cnpj=n,
        inscricao_estadual=n,
        razao_social=n,
        endereco=n,
        cep=n,
        numero=n,
        bairro=n,
        cidade=n,
        estado=n,
        fone=n,
        email=n,
        nome=proposta.nome_emp,
        valor_instalacao=proposta.vl_fin_imp,
        valor_assessoria=proposta.vl_fin_ass,
        quant_usuarios=proposta.qtd_usu,
        sistema=proposta.sistema,
        dia_vencimento=n,
        cnae_cod=n,
        cnae_desc=n,
        administrador=n,
        cpf=n,
        orgao_emissor=n,
        data_nascimento=n,
        estado_civil=n,
        endereco_administrador=n,
        cep_administrador=n,
        numero_administrador=n,
        bairro_administrador=n,
        cidade_administrador=n,
        estado_administrador=n,
        contato_administrador=n,
        email_administrador=n,
        data_certificado=n,
        created_at=proposta.data_confirmacao,
        logo='logo_empresas/default_logo.png',
        user=request.user # Associando o membro à empresa
    )
    empresa.save()
    id_emp = str(empresa.id)
    # return redirect('/tarefas/lista/?search_type=codigo&search=' + id_tarefa)
    return redirect('/empresas/att/' + id_emp)

def img_base64(path):
    if not path: return None
    if not os.path.exists(path): return None
    with Image.open(path) as img:
        if img.mode in ('RGBA', 'LA'):
            bg = Image.new("RGB", img.size, (255, 255, 255))
            bg.paste(img, mask=img.split()[-1])
            img = bg
        else: img = img.convert("RGB")
        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=75)
        return base64.b64encode(buffer.getvalue()).decode()

@login_required
def pdf_prop_html(request, id):
    p = Proposta.objects.get(pk=id)
    locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
    data_str = p.data_prop  # Supondo que esta é a data que você obteve como CharField
    data_obj = datetime.strptime(data_str, '%d/%m/%Y')
    dt_format = data_obj.strftime('%d de %B de %Y').upper()
    logo_allian = finders.find('img/NOVA LOGO1.png')
    lg_allian = img_base64(logo_allian)
    html = render_to_string('propostas/pdf_prop.html', {'p': p, 'lg_allian': lg_allian, 'dt_format': dt_format})
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = ( f'inline; filename="PROPOSTA DE SISTEMA - {p.nome_emp}.pdf"' )
    return response

@login_required
def gerar_proposta(request, id):
    proposta = Proposta.objects.get(pk=id)
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    logo_path = 'Allian/static/img/NOVA LOGO1.png'
    logo_width = 225
    logo_height = 80
    page_width, page_height = letter
    logo_x = (page_width - logo_width) / 2  # Calcula a posição horizontal para centralizar a imagem
    logo_y = page_height - 130  # Define a posição vertical da imagem na parte superior da página
    c.drawImage(logo_path, logo_x, logo_y, width=logo_width, height=logo_height)
    pdfmetrics.registerFont(TTFont('Times', 'Allian/static/fonts/Times.ttf'))
    pdfmetrics.registerFont(TTFont('Times Bold', 'Allian/static/fonts/Times_Bold.ttf'))
    c.setFont('Times', 12)
    c.setTitle(f'PROPOSTA DE SISTEMA - {proposta.nome_emp}')
    c.setFont('Times Bold', 12)
    c.drawString(440, page_height - 140, '**Proposta Nº: ')
    c.setFont('Times', 12)
    c.drawString(520, page_height - 140, f'{proposta.num_prop}')
    c.setFont('Times', 12)
    c.drawString(40, page_height - 170, 'Aos cuidados da empresa')
    c.setFont('Times Bold', 12)
    c.drawString(165, page_height - 170, f'{proposta.nome_emp}')
    c.setFont('Times', 12)
    c.drawString(40, page_height - 190, 'A empresa')
    c.setFont('Times Bold', 12)
    c.drawString(95, page_height - 190, f'{proposta.empresa}')
    c.setFont('Times', 12)
    c.drawString(205, page_height - 190, ', vem por meio desta, apresentar a proposta de venda de serviços / produtos')
    c.drawString(40, page_height - 210, 'conforme a tabela abaixo:')
    # Tabela
    c.drawString(40, page_height - 230, '_______________________________________________________________________________________')
    c.drawString(38.5, page_height - 240.4, '|')
    c.drawString(38.5, page_height - 250, '|')
    c.drawString(38.5, page_height - 256, '|')
    c.setFont('Times Bold', 12)
    c.drawString(110, page_height - 250, 'DESCRIÇÃO')
    c.drawString(255, page_height - 240.4, '|')
    c.drawString(255, page_height - 250, '|')
    c.drawString(255, page_height - 256, '|')
    c.setFont('Times Bold', 12)
    c.drawString(270, page_height - 250, 'VL. UNIT')
    c.setFont('Times', 12)
    c.drawString(335, page_height - 240.4, '|')
    c.drawString(335, page_height - 250, '|')
    c.drawString(335, page_height - 256, '|')
    c.setFont('Times Bold', 12)
    c.drawString(350, page_height - 250, 'QTDE')
    c.setFont('Times', 12)
    c.drawString(395, page_height - 240.4, '|')
    c.drawString(395, page_height - 250, '|')
    c.drawString(395, page_height - 256, '|')
    c.setFont('Times Bold', 12)
    c.drawString(410, page_height - 250, 'DESCONTO')
    c.setFont('Times', 12)
    c.drawString(490, page_height - 240.4, '|')
    c.drawString(490, page_height - 250, '|')
    c.drawString(490, page_height - 256, '|')
    c.setFont('Times Bold', 12)
    c.drawString(505, page_height - 250, 'TOTAL')
    c.setFont('Times', 12)
    c.drawString(560.7, page_height - 240.4, '|')
    c.drawString(560.7, page_height - 250, '|')
    c.drawString(560.7, page_height - 256, '|')
    c.drawString(40, page_height - 256, '_______________________________________________________________________________________')
    c.drawString(38.5, page_height - 265, '|')
    c.drawString(38.5, page_height - 274, '|')
    c.drawString(38.5, page_height - 283, '|')
    c.setFont('Times', 11)
    c.drawString(65, page_height - 270, f'{proposta.desc_imp}')
    c.setFont('Times Bold', 11)
    c.drawString(55, page_height - 282.5, f'{proposta.sistema} - ATÉ {proposta.qtd_usu} USUÁRIOS')
    c.setFont('Times', 12)
    c.drawString(255, page_height - 265, '|')
    c.drawString(255, page_height - 274, '|')
    c.drawString(255, page_height - 283, '|')
    c.setFont('Times', 11)
    c.drawString(270, page_height - 275, f'R$ {proposta.vl_imp}')
    c.setFont('Times', 12)
    c.drawString(335, page_height - 265, '|')
    c.drawString(335, page_height - 274, '|')
    c.drawString(335, page_height - 283, '|')
    c.setFont('Times', 11)
    c.drawString(362.5, page_height - 275, f'{proposta.qtd_fil}')
    c.setFont('Times', 12)
    c.drawString(395, page_height - 265, '|')
    c.drawString(395, page_height - 274, '|')
    c.drawString(395, page_height - 283, '|')
    c.setFont('Times', 11)
    c.drawString(420, page_height - 275, f'R$ {proposta.dsct_imp}')
    c.setFont('Times', 12)
    c.drawString(490, page_height - 265, '|')
    c.drawString(490, page_height - 274, '|')
    c.drawString(490, page_height - 283, '|')
    c.setFont('Times', 11)
    c.drawString(505, page_height - 275, f'R$ {proposta.vl_fin_imp}')
    c.setFont('Times', 12)
    c.drawString(560.7, page_height - 265, '|')
    c.drawString(560.7, page_height - 274, '|')
    c.drawString(560.7, page_height - 283, '|')
    c.drawString(40, page_height - 283, '_______________________________________________________________________________________')
    c.drawString(38.5, page_height - 292, '|')
    c.drawString(38.5, page_height - 301, '|')
    c.drawString(38.5, page_height - 310, '|')
    c.setFont('Times', 11)
    c.drawString(82, page_height - 297.5, f'{proposta.desc_ass}')
    c.setFont('Times Bold', 11)
    c.drawString(95, page_height - 310, f'{proposta.sistema}')
    c.setFont('Times', 12)
    c.drawString(255, page_height - 292, '|')
    c.drawString(255, page_height - 301, '|')
    c.drawString(255, page_height - 310, '|')
    c.setFont('Times', 11)
    c.drawString(270, page_height - 300, f'R$ {proposta.vl_ass}')
    c.setFont('Times', 12)
    c.drawString(335, page_height - 292, '|')
    c.drawString(335, page_height - 301, '|')
    c.drawString(335, page_height - 310, '|')
    c.setFont('Times', 11)
    c.drawString(362.5, page_height - 300, f'{proposta.qtd_ass}')
    c.setFont('Times', 12)
    c.drawString(395, page_height - 292, '|')
    c.drawString(395, page_height - 301, '|')
    c.drawString(395, page_height - 310, '|')
    c.setFont('Times', 11)
    c.drawString(420, page_height - 300, f'R$ {proposta.dsct_ass}')
    c.setFont('Times', 12)
    c.drawString(490, page_height - 292, '|')
    c.drawString(490, page_height - 301, '|')
    c.drawString(490, page_height - 310, '|')
    c.setFont('Times', 11)
    c.drawString(505, page_height - 300, f'R$ {proposta.vl_fin_ass}')
    c.setFont('Times', 12)
    c.drawString(560.7, page_height - 292, '|')
    c.drawString(560.7, page_height - 301, '|')
    c.drawString(560.7, page_height - 310, '|')
    c.drawString(40, page_height - 310, '_______________________________________________________________________________________')

    c.setFont('Times Bold', 12)
    c.drawString(230, page_height - 330, 'FORMA DE PAGAMENTO')
    c.setFont('Times', 12)
    c.drawString(50, page_height - 350, f'I. O Pgto. da Implantação {proposta.sistema} - R$ {proposta.vl_fin_imp} poderá ser em Dinheiro/Pix/Cartões;')
    c.drawString(50, page_height - 370, 'II. A Assessoria será em Boleto/PIX e será enviado no E-mail/Whatsapp Mensalmente.')
    c.setFont('Times Bold', 12)
    c.drawString(40, page_height - 390, 'OBSERVAÇÕES:')
    c.setFont('Times', 12)
    c.drawString(50, page_height - 410, 'I. A Implantação e Treinamento do Sistema será realizado por meio Presencial/Remoto (À Distância);')
    c.drawString(50, page_height - 430, 'II. Caso o Cliente venha desistir do Sistema, a ')
    c.setFont('Times Bold', 12)
    c.drawString(275, page_height - 430, f'{proposta.empresa}')
    c.setFont('Times', 12)
    c.drawString(390, page_height - 430, 'não realiza a devolução de valores;')
    c.drawString(50, page_height - 450, 'III. Caso o Treinamento venha ser em outra cidade, o custo de Deslocamento/Alimentação será gratuito até')
    c.drawString(50, page_height - 470, 'a segunda vez. Após isto, o custo do Deslocamento/Alimentação será de responsabilidade total do Cliente.')
    c.drawString(50, page_height - 490, 'IV. Ao assinar esta proposta, o Cliente reconhecerá os valores acima. A Proposta será anexada ao contrato')
    c.drawString(50, page_height - 510, 'e entregue no ato da implantação.')
    if proposta.obs:
        obs = f'V. {proposta.obs}'
        larg_pagina = page_width - 130  # Definindo a margem para o texto
        if '\n' in obs or len(obs) > 90:  # Se o problema for muito longo, considera quebra automática
            page_height -= 40  # Reduzir espaço extra se houver quebra de linha ou o texto for longo
        else:
            page_height -= 20  # Reduzir menos espaço se não houver quebra de linha

        # Quebrando o texto automaticamente
        style = ParagraphStyle(name='Justify', alignment=TA_JUSTIFY, fontName="Times", fontSize=12)
        obs_paragraph = Paragraph(obs, style)
        obs_paragraph.wrapOn(c, larg_pagina, page_height)
        obs_paragraph.drawOn(c, 50, page_height - 510)
    locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
    data_str = proposta.data_prop  # Supondo que esta é a data que você obteve como CharField
    data_obj = datetime.strptime(data_str, '%d/%m/%Y')
    data_formatada = data_obj.strftime('%d de %B de %Y').upper()
    page_height += 10
    c.drawString(330, page_height - 600, f'{proposta.cidade}, {data_formatada}')

    largura_texto = c.stringWidth('_______________________________________________________________')
    posicao_x = (page_width - largura_texto) / 2
    c.drawString(posicao_x, page_height - 640, '_______________________________________________________________')
    c.setFont('Times Bold', 12)
    largura_texto = c.stringWidth(f'{proposta.nome_emp}')
    posicao_x = (page_width - largura_texto) / 2
    c.drawString(posicao_x, page_height - 660, f'{proposta.nome_emp}')
    page_height -= 20
    largura_texto = c.stringWidth('ALLIAN SISTEMAS')
    posicao_x = (page_width - largura_texto) / 2
    c.drawString(posicao_x, page_height - 680, 'ALLIAN SISTEMAS')
    texto_largura = c.stringWidth('ALLIAN SISTEMAS')
    linha_x_inicial = posicao_x
    linha_x_final = linha_x_inicial + texto_largura
    linha_y = page_height - 682
    c.line(linha_x_inicial, linha_y, linha_x_final, linha_y)
    page_height -= 10
    largura_texto = c.stringWidth('AV. MOURA CARVALHO, 1633 - INTERNOS DA EMPRESA TEC-SEG')
    posicao_x = (page_width - largura_texto) / 2
    c.drawString(posicao_x, page_height - 690, 'AV. MOURA CARVALHO, 1633 - INTERNOS DA EMPRESA TEC-SEG')
    largura_texto = c.stringWidth('CAPITÃO POÇO - PARÁ')
    posicao_x = (page_width - largura_texto) / 2
    c.drawString(posicao_x, page_height - 710, 'CAPITÃO POÇO - PARÁ')
    c.showPage()
    c.save()
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'filename="PROPOSTA DE SISTEMA - {proposta.nome_emp}.pdf"'
    return response




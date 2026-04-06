from datetime import date, datetime, timedelta
from calendar import monthrange
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from .forms import EmpresaForm, DocumentoForm, DocMigracaoForm
from .models import Empresa
from tarefas.models import Tarefa
from membros.models import Membro
from visita.models import Visita
from django.http import JsonResponse, HttpResponse, HttpResponseBadRequest
from django.db.models import Count
from reportlab.pdfgen import canvas
from io import BytesIO
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import unicodedata
from collections import defaultdict
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from django.db.models import Q, Case, When, Value, BooleanField
from django.db.models.functions import Lower
import calendar
import locale
from django.db.models import IntegerField
from django.db.models.functions import Cast
from django.template.loader import render_to_string
import os
import base64
from weasyprint import HTML
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import requests
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from dateutil.relativedelta import relativedelta
from django.contrib.staticfiles import finders
from PIL import Image
from .utils import enviar_cobranca, confirmar_envio
import json
from whatsapp.services.whatsapp import enviar_texto, get_profile_picture, upload_midia, enviar_midia, baixar_midia
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from whatsapp.models import WhatsAppContato, WhatsAppMensagem
from django.conf import settings
import logging
import mimetypes

def guia(request): return render (request, 'guias/inicio.html')

def tutorial(request): return render (request, 'guias/tutoriais.html')

def supe(request): return render (request, 'guias/1.html')

def acou(request): return render (request, 'guias/2.html')

def vest(request): return render (request, 'guias/3.html')

def arma(request): return render (request, 'guias/4.html')

def biju(request): return render (request, 'guias/5.html')

def auto(request): return render (request, 'guias/6.html')

def moto(request): return render (request, 'guias/7.html')

def mate(request): return render (request, 'guias/8.html')

def pani(request): return render (request, 'guias/9.html')

def agro(request): return render (request, 'guias/10.html')

def remove_accents(input_str):
    nfkd_form = unicodedata.normalize('NFKD', input_str)
    return ''.join([c for c in nfkd_form if not unicodedata.combining(c)])

def geocoding(request):
    cidade = request.GET.get("cidade", "").strip()
    if not cidade: return JsonResponse({"error": "Cidade não informada"}, status=400)
    url = f"https://geocode.maps.co/search?q={cidade}&api_key=692d905563088523228549tunc31589"
    try: r = requests.get(url, timeout=10)
    except Exception as e: return JsonResponse({"error": f"Falha ao consultar API externa: {str(e)}"}, status=500)
    if r.status_code != 200: return JsonResponse({"error": "API externa retornou erro"}, status=500)
    try: dados = r.json()
    except: return JsonResponse({"error": "Resposta da API não é JSON válido"}, status=500)
    if not isinstance(dados, list) or len(dados) == 0: return JsonResponse({"error": "Cidade não encontrada"}, status=404)
    return JsonResponse({ "lat": dados[0].get("lat", ""), "lon": dados[0].get("lon", ""), "nome": dados[0].get("display_name", "") })

@login_required
def dashboard(request):
    data_atual = date.today()
    primeiro_dia_mes = data_atual.replace(day=1)
    ultimo_dia_mes = datetime.combine(data_atual.replace(day=monthrange(data_atual.year, data_atual.month)[1]),datetime.max.time())
    tarefas = Tarefa.objects.filter(data_realizacao__date=data_atual, user=request.user).order_by('data_realizacao')
    membros = Membro.objects.filter(data_aniversario__icontains=data_atual.strftime('%d/%m'),user=request.user,situacao='Ativo')
    visitas = Visita.objects.filter(dt_visita__icontains=data_atual.strftime('%d/%m/%Y'),user=request.user)
    tarefas_no_intervalo = Tarefa.objects.filter(data_realizacao__range=(primeiro_dia_mes, ultimo_dia_mes),user=request.user).order_by('nome_emp_cli__nome')
    tarefas_resolvidas_por_colaborador = defaultdict(int)
    tarefas_pendentes_por_colaborador = defaultdict(int)
    for tarefa in tarefas_no_intervalo:
        for colaborador in tarefa.colaboradores.all():
            if tarefa.finalizada == 'Resolvida': tarefas_resolvidas_por_colaborador[colaborador.nome_colaborador] += 1
            elif tarefa.finalizada == 'Pendente': tarefas_pendentes_por_colaborador[colaborador.nome_colaborador] += 1
    labels = list(set(tarefas_resolvidas_por_colaborador.keys()) | set(tarefas_pendentes_por_colaborador.keys()))
    data_resolvidas = [tarefas_resolvidas_por_colaborador[label] for label in labels]
    data_pendentes = [tarefas_pendentes_por_colaborador[label] for label in labels]
    tarefas_por_cliente = defaultdict(int)
    for tarefa in tarefas_no_intervalo:
        if tarefa.nome_emp_cli: tarefas_por_cliente[tarefa.nome_emp_cli.nome] += 1
    labels_empresas = list(tarefas_por_cliente.keys())
    data_empresas = list(tarefas_por_cliente.values())
    context = { 'tarefas_resolvidas_count': sum(data_resolvidas), 'tarefas_pendentes_count': sum(data_pendentes), 'labels': labels, 'data_resolvidas': data_resolvidas, 'data_pendentes': data_pendentes, 'tarefas': tarefas, 'membros': membros, 'labels_empresas': labels_empresas, 'data_empresas': data_empresas, 'visitas': visitas, 'data_atual': data_atual, 'primeiro_dia': primeiro_dia_mes, 'ultimo_dia': ultimo_dia_mes}
    return render(request, 'dashboard.html', context)

@login_required
def lista_empresas(request):
    search = request.GET.get('search')
    tp = request.GET.get('tp')
    filter_status = request.GET.get('sit')
    dt_ini = request.GET.get('dt_ini')
    dt_fim = request.GET.get('dt_fim')
    id_principal = request.GET.get('id_principal')
    por_dt = request.GET.get('por_dt')
    reg = request.GET.get('reg', '10')
    dia_venc = request.GET.get('dia_venc')
    env_mens = request.GET.get('env_mens')
    segm = request.GET.get('segmento')
    vencido = request.GET.get('vencido')
    tp_mens = request.GET.get('tp_mens')
    empresas = Empresa.objects.filter(user=request.user)
    if tp == 'desc' and search:
        normalized_search = remove_accents(search).lower()
        empresas = empresas.filter(nome_normalizado__icontains=normalized_search).order_by('nome')
    elif tp == 'cid' and search:
        normalized_search = remove_accents(search).lower()
        empresas = empresas.annotate(cidade_lower=Lower('cidade')).filter(Q(cidade_lower__icontains=normalized_search) | Q(cidade__icontains=search)).order_by('nome')
    elif tp == 'cod' and search:
        try: empresas = empresas.filter(id_sistema__icontains=search).order_by('nome')
        except ValueError: empresas = Empresa.objects.none()
    if por_dt == 'Sim' and dt_ini and dt_fim:
        try:
            dt_ini = datetime.strptime(dt_ini, '%d-%m-%Y')
            dt_fim = datetime.strptime(dt_fim, '%d-%m-%Y') + timedelta(days=1)
            empresas = empresas.filter(created_at__range=(dt_ini.strftime('%Y-%m-%d'), dt_fim.strftime('%Y-%m-%d'))).order_by('nome')
        except ValueError: pass
    if dia_venc: empresas = empresas.filter(dia_vencimento=dia_venc)
    if id_principal: empresas = empresas.filter(principal=id_principal)
    if tp_mens: empresas = empresas.filter(tipo_mensalidade=tp_mens)
    if env_mens: empresas = empresas.filter(envio_mensalidade=env_mens)
    if filter_status in ['Ativo', 'Suspenso', 'Cancelado', 'Rillsoft']: empresas = empresas.filter(situacao=filter_status).order_by('nome')
    if filter_status == 'Todas': empresas = empresas.filter(user=request.user).order_by('nome')
    if segm: empresas = empresas.filter(ramo=segm)
    if vencido == "Sim": empresas = empresas.filter(mensalidade_atrasada__icontains="Atrasado").order_by('-dias_atrasado')
    elif vencido == "Nao": empresas = empresas.filter(mensalidade_atrasada="Em dia")
    if not search and not filter_status and not por_dt and not dia_venc and not id_principal: empresas = empresas.filter(situacao='Ativo').order_by('nome')
    hoje = datetime.now()
    empresas = empresas.annotate( tem_reajuste=Case( When(data_ultima_att__month=hoje.month, then=Value(True)), default=Value(False), output_field=BooleanField()))
    if reg == 'todas': num_pagina = empresas.count() or 1 # Mostra todas as tarefas
    else:
        try: num_pagina = int(reg)  # Converte 'registros' em um número
        except ValueError: num_pagina = 10
    if filter != 'Todas':
        paginator = Paginator(empresas, num_pagina)  # 10 empresas por página
        page = request.GET.get('page')
        empresas = paginator.get_page(page)
    return render(request, 'empresas/lista_empresas.html', {'empresas': empresas, 'search': search, 'tp': tp, 'sit': filter_status, 'dt_ini': dt_ini, 'dt_fim': dt_fim, 'por_dt': por_dt, 'reg': reg, 'dia_venc': dia_venc, 'id_principal': id_principal, 'env_mens': env_mens, 'segm': segm, 'vencido': vencido, 'tp_mens': tp_mens})

def listar_empresas_api(request):
    if request.GET.get("token") != "allian2025": return JsonResponse({"erro": "Não autorizado"}, status=403)
    empresas = list(Empresa.objects.filter( url_carteira__isnull=False, situacao__iexact="Ativo", envio_mensalidade="Sim" ).values("id", "url_carteira", "id_sistema", "nome", "tipo_mensalidade"))
    return JsonResponse(empresas, safe=False)

def listar_empresas_atrasadas_api(request):
    if request.GET.get("token") != "allian2025": return JsonResponse({"erro": "Não autorizado"}, status=403)
    empresas = list( Empresa.objects.filter( url_carteira__isnull=False, situacao__iexact="Ativo", envio_mensalidade="Sim", mensalidade_atrasada__icontains="Atrasado" ).values("id", "url_carteira", "id_sistema", "nome", "tipo_mensalidade"))
    return JsonResponse(empresas, safe=False)

@csrf_exempt
def atualizar_mensalidade_api(request):
    if request.method == "POST" and request.POST.get("token") == "allian2025":
        try:
            emp_id = int(request.POST["id"])
            status = request.POST["status"]
            dias = request.POST["dias"]
            empresa = Empresa.objects.get(id=emp_id)
            empresa.mensalidade_atrasada = status
            empresa.dias_atrasado = dias
            empresa.save()
            return JsonResponse({"ok": True})
        except Exception as e: return JsonResponse({"erro": str(e)}, status=400)
    return JsonResponse({"erro": "Requisição inválida"}, status=400)

@login_required
def lista_empresas_ajax(request):
    search = request.GET.get('search')
    numSistema = request.GET.get('numSistema')
    if search: empresas = Empresa.objects.filter(nome__icontains=search, user=request.user)
    elif numSistema: empresas = Empresa.objects.filter(id_sistema__icontains=numSistema, user=request.user)
    else: empresas = Empresa.objects.all().order_by('nome').filter(user=request.user)
    hoje = date.today()
    sete_dias = hoje + timedelta(days=10)
    certificados_para_notificar = []
    for empresa in empresas:
        if empresa.situacao == "Ativo":  # Verifica apenas se está ativo
            try:
                if empresa.data_certificado:
                    data_certificado = datetime.strptime(empresa.data_certificado, '%d/%m/%Y').date()
                    if data_certificado <= sete_dias:  certificados_para_notificar.append({ 'empresa_id': empresa.id, 'nome': empresa.nome, 'data_certificado': data_certificado.strftime('%Y-%m-%d') })
            except ValueError: print(f"Erro ao converter data_certificado para empresa ID {empresa.id}")
    empresas_data = [{'id': empresa.id, 'nome': empresa.nome, 'id_sistema': empresa.id_sistema, 'situacao': empresa.situacao, 'data_certificado': empresa.data_certificado if empresa.situacao == "Ativo" else None } for empresa in empresas ]
    return JsonResponse({'empresas': empresas_data, 'notificacoes': certificados_para_notificar})

@login_required
def logout_view(request):
    logout(request)
    return redirect('/accounts/login')

@login_required
def atualizar_empresas_em_massa(request):
    if request.method == "POST":
        empresas_ids = request.POST.getlist('multi')
        email = request.POST.get('email_cont')
        switch_emp = request.POST.get('switchEmp')
        enviar_xml = request.POST.get('envio_xml1')  # Estado do envio XML obtido do select
        switch_sit = request.POST.get('switchSit')
        switch_seg = request.POST.get('switchSeg')
        seg_empresa = request.POST.get('seg-emp')
        switch_principal = request.POST.get('switchId')
        princ = request.POST.get('princip')
        switch_tp = request.POST.get('switchTp')
        tp_mensalidade = request.POST.get('tp-mens')
        switch_enviar = request.POST.get('switchEnviar')
        enviar_mensalidade = request.POST.get('envio_mensalidade')
        btn_sit = request.POST.get('btn_sit')
        empresas = Empresa.objects.filter(id__in=empresas_ids)
        if not empresas.exists():
            messages.info(request, 'Nenhuma empresa selecionada.')
            return redirect('/empresas/lista/')
        alguma_alteracao = False
        for empresa in empresas:
            if switch_emp == 'on':
                empresa.envio_xml = enviar_xml
                alguma_alteracao = True
            if switch_principal == 'on':
                empresa.principal = princ
                alguma_alteracao = True
            if switch_sit == 'on':
                empresa.situacao = btn_sit
                alguma_alteracao = True
            if switch_seg == 'on':
                empresa.ramo = seg_empresa
                alguma_alteracao = True
            if switch_tp == 'on':
                empresa.tipo_mensalidade = tp_mensalidade
                alguma_alteracao = True
            if switch_enviar == 'on':
                empresa.envio_mensalidade = enviar_mensalidade
                alguma_alteracao = True
            if email:
                empresa.email_cont = email.lower()
                alguma_alteracao = True
            empresa.save()
        if alguma_alteracao and switch_emp == 'on' or switch_sit == 'on' or switch_principal == 'on' or switch_tp == 'on' or switch_enviar == 'on' or switch_seg == 'on': messages.success(request, 'Campos atualizados com sucesso!')
        elif alguma_alteracao and email: messages.success(request, 'E-mail(s) inserido(s) com sucesso!')
        else: messages.info(request, 'Nenhuma alteração realizada.')
    else: messages.info(request, 'Nenhuma alteração realizada.')
    return redirect('/empresas/')

@login_required
def adicionar_empresa(request):
    if request.method == 'POST':
        form = EmpresaForm(request.POST, request.FILES)
        if form.is_valid():
            empresa = form.save(commit=False)
            empresa.user = request.user
            logo = request.FILES.get('logo')
            if logo: empresa.logo = logo
            else: empresa.logo = 'logo_empresas/default_logo.png'
            empresa.save()
            membro, created = Membro.objects.get_or_create(nome=empresa.administrador,situacao='Ativo',tel=empresa.contato_administrador,defaults={'data_aniversario': empresa.data_nascimento,'user': request.user,'empresa_cliente': empresa})
            if created: membro.save()
            else: pass
            messages.success(request, 'Empresa e membro adicionados com sucesso!')
            return redirect('/empresas/?tp=cod&search=' + empresa.id_sistema + '&sit=' + empresa.situacao)
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'empresas/adicionar_empresa.html', {'form': form, 'error_messages': error_messages})
    else: form = EmpresaForm()
    return render(request, 'empresas/adicionar_empresa.html', {'form': form})

@login_required
def atualizar_empresa(request, id):
    empresa = get_object_or_404(Empresa, pk=id)
    form = EmpresaForm(instance=empresa)
    if request.method == 'POST':
        form = EmpresaForm(request.POST, request.FILES, instance=empresa)
        if form.is_valid():
            if empresa.situacao == 'Suspenso':
                membros = Membro.objects.filter(empresa_cliente=empresa.id)
                for membro in membros:
                    membro.situacao = 'Inativo'
                    membro.save()
            empresa.save()
            messages.success(request, 'Empresa atualizada com sucesso!')
            return redirect('/empresas/?tp=cod&search=' + empresa.id_sistema + '&sit=' + empresa.situacao + '&dia_venc=' + empresa.dia_vencimento)
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'empresas/atualizar_empresa.html', {'form': form, 'empresa': empresa, 'error_messages': error_messages})
    else: return render(request, 'empresas/atualizar_empresa.html', {'form': form, 'empresa': empresa})

from docx.shared import RGBColor

@login_required
def rel_emp_pix(request):
    venc_emp = request.POST.get("venc_emp", "05")
    venc_emp_int = int(venc_emp)
    mes_atual = request.POST.get("mes", "0")
    data_base = datetime.now()
    if mes_atual == "1":
        data_base += relativedelta(months=1)
    ano = data_base.year
    mes = data_base.month
    ultimo_dia = monthrange(ano, mes)[1]
    dia_final = min(venc_emp_int, ultimo_dia)
    dia_final_str = f"{dia_final:02d}"
    data_base = data_base.replace(day=dia_final)
    data_formatada = data_base.strftime("%d-%m-%Y")
    empresas_pix = Empresa.objects.filter(
        situacao="Ativo",
        envio_mensalidade="Sim",
        tipo_mensalidade="Pix",
        dia_vencimento=dia_final_str
    )
    empresas_boleto = Empresa.objects.filter(
        situacao="Ativo",
        envio_mensalidade="Sim",
        tipo_mensalidade="Boleto",
        dia_vencimento=dia_final_str
    )
    try: locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
    except locale.Error: pass
    doc = Document()
    title = f"Relatório de Mensalidades Pix/BOLETO - {data_formatada} (Sistema Allian)"
    titulo = doc.add_heading(title, level=2)
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # ====== SEÇÃO PIX ======
    sub_pix = doc.add_heading(f"MENSALIDADES VIA PIX - {data_formatada}", level=3)
    sub_pix.alignment = WD_ALIGN_PARAGRAPH.LEFT
    doc.add_paragraph("")
    for c, e in enumerate(empresas_pix, start=1):
        if mes_atual == "1":
            e.mes_atual += 1
            if e.mes_atual == 13: e.mes_atual = 1
        ciclo_reiniciado = e.mes_atual == 1
        p = doc.add_paragraph()
        run = p.add_run(f"{c}. ID {e.id_sistema} - {e.nome}: PIX ({e.mes_atual}/12)")
        run.bold = True
        run.font.size = Pt(11)
        doc.add_paragraph(e.url_carteira)
        if ciclo_reiniciado:
            p_reajuste = doc.add_paragraph()
            run_reajuste = p_reajuste.add_run("[CLIENTE COM REAJUSTE ANUAL]")
            run_reajuste.italic = True
            run_reajuste.font.color.rgb = RGBColor(255, 0, 0)
        doc.add_paragraph("_" * 80)
    if empresas_boleto:
        # ====== SEÇÃO BOLETO ======
        sub_boleto = doc.add_heading(f"MENSALIDADES VIA BOLETO - {data_formatada}", level=3)
        sub_boleto.alignment = WD_ALIGN_PARAGRAPH.LEFT
        doc.add_paragraph("")
        for c, e in enumerate(empresas_boleto, start=1):
            if mes_atual == "1":
                e.mes_atual += 1
                if e.mes_atual == 13: e.mes_atual = 1
            ciclo_reiniciado = e.mes_atual == 1
            p = doc.add_paragraph()
            run = p.add_run(f"{c}. ID {e.id_sistema} - {e.nome}: BOLETO ({e.mes_atual}/12)")
            run.bold = True
            run.font.size = Pt(11)
            doc.add_paragraph(e.url_boleto_px_mes)
            if ciclo_reiniciado:
                p_reajuste = doc.add_paragraph()
                run_reajuste = p_reajuste.add_run("[CLIENTE COM REAJUSTE ANUAL]")
                run_reajuste.italic = True
                run_reajuste.font.color.rgb = RGBColor(255, 0, 0)
            doc.add_paragraph("_" * 80)
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    response = HttpResponse( buffer.getvalue(), content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document" )
    response["Content-Disposition"] = ( f'attachment; filename="REL. MENS. PIX-BOLETO - {data_formatada}.docx"' )
    return response

@login_required
@require_POST
def enviar_mens_zap(request, id):
    empresa = get_object_or_404(Empresa, pk=id)
    if empresa.tel_mens_form and empresa.ramo:
        ciclo_reiniciado = empresa.mes_atual == 1
        numero = empresa.tel_mens_form
        if ciclo_reiniciado: link_rillpay = f"⚠️(Reajuste Anual)⚠️ {empresa.url_carteira}"
        else: link_rillpay = empresa.url_carteira
        try:
            if empresa.tipo_mensalidade == 'Pix':
                response = enviar_cobranca(numero, str(empresa.dia_vencimento), f"{empresa.id_sistema} - {empresa.nome}", link_rillpay)
                resposta_allian = confirmar_envio('5591985246381', str(empresa.dia_vencimento), f"{empresa.id_sistema} - {empresa.nome}")
            else: return JsonResponse({'success': False, 'message': 'Tipo de mensalidade não suportado.'}, status=400)
            print(json.dumps(response, indent=2))
            print(json.dumps(resposta_allian, indent=2))
            return JsonResponse({'success': True, 'message': 'Mensagem enviada com sucesso!'})
        except Exception as e: return JsonResponse({'success': False, 'message': f'Erro ao enviar mensagem: {str(e)}'}, status=500)
    return JsonResponse({'success': False, 'message': 'Número ou ramo inválido.'}, status=400)

@login_required
@require_POST
def atualizar_certificado(request):
    empresa_id = request.POST.get('id')
    nova_data = request.POST.get('data_certificado')
    empresa = Empresa.objects.get(id=empresa_id, situacao="Ativo")
    empresa.data_certificado = nova_data  # string mesmo
    empresa.save()
    return JsonResponse({'status': 'ok'})

@login_required
@require_POST
def enviar_mens_zap_todos(request):
    vencimento = request.POST.get("vencimento")
    if not vencimento: return JsonResponse({'success': False, 'message': 'Parâmetro "vencimento" é obrigatório.'}, status=400)
    empresas = Empresa.objects.filter( situacao='Ativo', tipo_mensalidade='Pix', envio_mensalidade='Sim', dia_vencimento=vencimento )
    erros = []
    enviadas = []
    for empresa in empresas:
        if empresa.tel_mens_form and empresa.ramo:
            numero = empresa.tel_mens_form
            ciclo_reiniciado = empresa.mes_atual == 1
            numero = empresa.tel_mens_form
            if ciclo_reiniciado: link_rillpay = f"⚠️(Reajuste Anual)⚠️ {empresa.url_carteira}"
            else: link_rillpay = empresa.url_carteira
            try:

                if empresa.tipo_mensalidade == 'Pix':
                    response = enviar_cobranca(numero, str(empresa.dia_vencimento), f"{empresa.id_sistema} - {empresa.nome}", link_rillpay)
                    enviadas.append(empresa.nome)
                    resposta_allian = confirmar_envio('5591985246381', str(empresa.dia_vencimento), f"{', '.join(enviadas)}")
                else: return JsonResponse({'success': False, 'message': 'Tipo de mensalidade não suportado.'}, status=400)

            except Exception as e:
                erros.append(f"{empresa.nome}: {str(e)}")
        else:
            erros.append(f"{empresa.nome} (número/ramo inválido)")

    response = {
        'success': True,
        'message': f"Mensagens enviadas: {', '.join(enviadas)}"
    }

    if erros:
        response['alerta'] = f"Falhas: {', '.join(erros)}"

    return JsonResponse(response)

@login_required
def gerar_pdf_suspensao(request, id):
    tipo = "Suspensão"
    empresa = get_object_or_404(Empresa, pk=id)
    form = DocumentoForm(instance=empresa)
    if request.method == 'POST':
        form = DocumentoForm(request.POST, instance=empresa)
        if form.is_valid():
            empresa.situacao = 'Suspenso'
            if empresa.situacao == 'Suspenso':
                membros = Membro.objects.filter(empresa_cliente=empresa.id)
                for membro in membros:
                    membro.situacao = 'Inativo'
                    membro.save()
            empresa.url_pdf = f'/empresas/pdf.susp/{empresa.id}/'
            empresa.save()
            return redirect(empresa.url_pdf)
    else: form = DocumentoForm()
    return render(request, 'empresas/gerar_documento.html', {'form': form, 'tipo': tipo})

@login_required
def gerar_pdf_cancelamento(request, id):
    tipo = "Cancelamento"
    empresa = get_object_or_404(Empresa, pk=id)
    form = DocumentoForm(instance=empresa)
    if request.method == 'POST':
        form = DocumentoForm(request.POST, instance=empresa)
        if form.is_valid():
            empresa.situacao = 'Cancelado'
            if empresa.situacao == 'Cancelado':
                membros = Membro.objects.filter(empresa_cliente=empresa.id)
                for membro in membros:
                    membro.situacao = 'Inativo'
                    membro.save()
            empresa.url_pdf = f'/empresas/pdf.canc/{empresa.id}/'
            empresa.save()
            return redirect(empresa.url_pdf)
    else: form = DocumentoForm()
    return render(request, 'empresas/gerar_documento.html', {'form': form, 'tipo': tipo})

@login_required
def gerar_pdf_migracao(request, id):
    tipo = "Migração"
    empresa = get_object_or_404(Empresa, pk=id)
    form = DocMigracaoForm(instance=empresa)
    if request.method == 'POST':
        form = DocMigracaoForm(request.POST, instance=empresa)
        if form.is_valid():
            empresa.url_pdf = f'/empresas/pdf.mig/{empresa.id}/'
            empresa.save()
            return redirect(empresa.url_pdf)
    else: form = DocMigracaoForm()
    return render(request, 'empresas/gerar_documento.html', {'form': form, 'tipo': tipo})

@login_required
def deletar_empresa(request, id):
    empresa = get_object_or_404(Empresa, pk=id)
    empresa.delete()
    messages.success(request, 'Empresa deletada com sucesso!')
    return redirect('/empresas/')

@login_required
def gerar_pdf_emp_html(request):
    cidade = request.GET.get('cidade', '').strip()
    prin = request.GET.get('princip1', '').strip()
    emp = Empresa.objects.filter(situacao="Ativo").order_by('nome')
    if prin == "Sim": emp = emp.filter(principal="Sim")  # Filtra corretamente
    elif prin == "Não": emp = emp.filter(principal="Não")
    normalized_search = remove_accents(cidade).lower()
    if cidade: emp = emp.annotate(cidade_lower=Lower('cidade')).filter(Q(cidade_lower__icontains=normalized_search))
    html = render_to_string('empresas/pdf_rel_emp.html', {'emp': emp})
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = ( f'inline; filename="REL. EMPRESAS - ALLIAN SISTEMAS.pdf"' )
    return response

@login_required
def gerar_pdf_tp_mens_html(request):
    venc = request.POST.get('dia_vencimento', '05')
    emp = Empresa.objects.filter(envio_mensalidade="Sim", dia_vencimento__icontains=venc, situacao="Ativo").order_by('tipo_mensalidade')
    contagem = (emp.values('tipo_mensalidade').annotate(total=Count('id')))
    total_pix = 0
    total_boleto = 0
    for c in contagem:
        if c['tipo_mensalidade'] == 'Pix': total_pix = c['total']
        elif c['tipo_mensalidade'] == 'Boleto': total_boleto = c['total']
    html = render_to_string('empresas/pdf_rel_tp_mens.html', { 'emp': emp, 'venc': venc, 'total_pix': total_pix, 'total_boleto': total_boleto})
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = ( f'inline; filename="REL. TP. MENS. EMPRESAS - DIA {venc}.pdf"' )
    return response

@login_required
def gerar_pdf_xml_html(request):
    ordem = request.POST.get('ordem', 'id_sis')
    try: locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
    except locale.Error: pass
    if ordem == "ID Sistema": emp = Empresa.objects.filter(envio_xml="Sim", situacao__in=['Ativo', 'Rillsoft']).annotate(id_sistema_int=Cast('id_sistema', IntegerField())).order_by('id_sistema_int')
    elif ordem == "Empresa": emp = Empresa.objects.filter(envio_xml="Sim", situacao__in=['Ativo', 'Rillsoft']).order_by('nome')
    else: emp = Empresa.objects.filter(envio_xml="Sim", situacao__in=['Ativo', 'Rillsoft']).order_by('email_cont')
    dt_at = datetime.now()
    n_mes = dt_at.month
    ano = dt_at.year
    if n_mes == 1:
        n_mes_ant = 12
        a_ant = ano - 1
    else:
        n_mes_ant = n_mes - 1
        a_ant = ano
    nome_m_ant = calendar.month_name[n_mes_ant].capitalize()
    mes_ano = f"{nome_m_ant} - {a_ant}"
    html = render_to_string('empresas/pdf_xml.html', { 'emp': emp, 'ordem': ordem, 'mes_ano': mes_ano})
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = ( f'inline; filename="LISTA ENVIO DE XMLs - {mes_ano}.pdf"' )
    return response

logo_a = 'Allian/static/img/NOVA LOGO1.png'
larg_logo = 225
alt_logo = 80
logo_r = 'Allian/static/img/rillsoft1.png'
larg_logo1 = 225
alt_logo1 = 80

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
def pdf_inst_html(request, id):
    e = Empresa.objects.get(pk=id)
    logo_allian = finders.find('img/NOVA LOGO1.png')
    logo_rillsoft = finders.find('img/rillsoft1.png')
    lg_allian = img_base64(logo_allian)
    lg_rillsoft = img_base64(logo_rillsoft)
    html = render_to_string('empresas/pdf_inst.html', {'e': e, 'lg_allian': lg_allian, 'lg_rillsoft': lg_rillsoft, 'larg_logo': 25, 'alt_logo': 8, 'larg_logo1': 25, 'alt_logo1': 8})
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = ( f'inline; filename="FICHA DE CADASTRO - {e.nome}.pdf"' )
    return response

@login_required
def pdf_att_d_html(request, id):
    e = Empresa.objects.get(pk=id)
    logo_allian = finders.find('img/NOVA LOGO1.png')
    logo_rillsoft = finders.find('img/rillsoft1.png')
    lg_allian = img_base64(logo_allian)
    lg_rillsoft = img_base64(logo_rillsoft)
    html = render_to_string('empresas/pdf_att_d.html', {'e': e, 'lg_allian': lg_allian, 'lg_rillsoft': lg_rillsoft, 'larg_logo': 25, 'alt_logo': 8, 'larg_logo1': 25, 'alt_logo1': 8})
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = ( f'inline; filename="FICHA DE ALTERAÇÃO DE DADOS - {e.id_sistema}.pdf"' )
    return response

@login_required
def pdf_add_f_html(request, id):
    e = Empresa.objects.get(pk=id)
    logo_allian = finders.find('img/NOVA LOGO1.png')
    logo_rillsoft = finders.find('img/rillsoft1.png')
    lg_allian = img_base64(logo_allian)
    lg_rillsoft = img_base64(logo_rillsoft)
    html = render_to_string('empresas/pdf_add_f.html', {'e': e, 'lg_allian': lg_allian, 'lg_rillsoft': lg_rillsoft, 'larg_logo': 25, 'alt_logo': 8, 'larg_logo1': 25, 'alt_logo1': 8})
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = ( f'inline; filename="FICHA DE ADIÇÃO DE FILIAL - {e.id_sistema}.pdf"' )
    return response

@login_required
def pdf_susp_f_html(request, id):
    e = Empresa.objects.get(pk=id)
    logo_allian = finders.find('img/NOVA LOGO1.png')
    logo_rillsoft = finders.find('img/rillsoft1.png')
    lg_allian = img_base64(logo_allian)
    lg_rillsoft = img_base64(logo_rillsoft)
    html = render_to_string('empresas/pdf_susp.html', {'e': e, 'lg_allian': lg_allian, 'lg_rillsoft': lg_rillsoft})
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = ( f'inline; filename="SUSPENSÃO DE CONTRATO - ID {e.id_sistema}.pdf"' )
    return response

@login_required
def pdf_canc_f_html(request, id):
    e = Empresa.objects.get(pk=id)
    logo_allian = finders.find('img/NOVA LOGO1.png')
    logo_rillsoft = finders.find('img/rillsoft1.png')
    lg_allian = img_base64(logo_allian)
    lg_rillsoft = img_base64(logo_rillsoft)
    html = render_to_string('empresas/pdf_canc.html', {'e': e, 'lg_allian': lg_allian, 'lg_rillsoft': lg_rillsoft})
    pdf = HTML(string=html).write_pdf()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = ( f'inline; filename="CANCELAMENTO DE CONTRATO - ID {e.id_sistema}.pdf"' )
    return response

@login_required
def pdf_migracao(request, id):
    pdfmetrics.registerFont(TTFont('Segoe UI Bold', 'Allian/static/fonts/segoe-ui-bold.ttf'))
    pdfmetrics.registerFont(TTFont('Arial-Narrow-Bold', 'Allian/static/fonts/arialnarrow_bold.ttf'))
    pdfmetrics.registerFont(TTFont('Times', 'Allian/static/fonts/Times.ttf'))
    pdfmetrics.registerFont(TTFont('Times Bold', 'Allian/static/fonts/Times_Bold.ttf'))
    empresa = Empresa.objects.get(pk=id)
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    larg_pag, alt_pag = letter
    logo_x = (larg_pag - larg_logo) / 7.7
    logo_y = alt_pag - 140
    logo_x1 = (larg_pag - larg_logo1) / 1.3
    logo_y1 = alt_pag - 140
    c.drawImage(logo_a, logo_x, logo_y, width=larg_logo, height=alt_logo)
    c.drawImage(logo_r, logo_x1, logo_y1, width=larg_logo1, height=alt_logo1)
    c.setFont('Times Bold', 18)
    c.setTitle(f'DOC. MIGRAÇÃO - {empresa.nome}')
    larg_txt = c.stringWidth(f'MIGRAÇÃO DE SISTEMA - ID ({empresa.id_sistema})')
    pos_x = (larg_pag - larg_txt) / 2
    c.drawString(pos_x, alt_pag - 200, f'MIGRAÇÃO DE SISTEMA - ID ({empresa.id_sistema})')
    c.setFont('Times Bold', 14)
    c.drawString(75, alt_pag - 240, 'ID SISTEMA:')
    c.drawString(170, alt_pag - 240, f'{empresa.id_sistema}')
    txt_larg = c.stringWidth(f'{empresa.id_sistema}')
    lin_x_ini = 170
    lin_x_fin = lin_x_ini + txt_larg
    lin_y = alt_pag - 242
    c.line(lin_x_ini, lin_y, lin_x_fin, lin_y)
    c.drawString(75, alt_pag - 260, 'SISTEMA:')
    c.drawString(150, alt_pag - 260, f'{empresa.sistema}')
    txt_larg = c.stringWidth(f'{empresa.sistema}')
    lin_x_ini = 150
    lin_x_fin = lin_x_ini + txt_larg
    lin_y = alt_pag - 262
    c.line(lin_x_ini, lin_y, lin_x_fin, lin_y)
    atividade = "ATIVIDADE A SER FEITA: <u>LIBERAÇÃO PARA MIGRAÇÃO E IMPLANTAÇÃO DE DADOS.</u>"
    style = ParagraphStyle(name='Justify', alignment=TA_JUSTIFY, fontName="Times Bold", fontSize=14, leading=18)
    parag_ativ = Paragraph(atividade, style)
    parag_ativ.wrapOn(c, 410, 490)
    parag_ativ.drawOn(c, 75, 490)
    alt_pag -= 20
    c.drawString(75, alt_pag - 300, 'TOTAL DE FILIAIS:')
    qtd_fil = int(empresa.qtd_fil)
    if qtd_fil == 1:
        c.drawString(215, alt_pag - 300, f'{empresa.qtd_fil} Filial')
        txt_larg = c.stringWidth(f'{empresa.qtd_fil} Filial')
        lin_x_ini = 215
        lin_x_fin = lin_x_ini + txt_larg
        lin_y = alt_pag - 302
        c.line(lin_x_ini, lin_y, lin_x_fin, lin_y)
    if qtd_fil > 1:
        c.drawString(215, alt_pag - 300, f'{empresa.qtd_fil} Filiais')
        txt_larg = c.stringWidth(f'{empresa.qtd_fil} Filiais')
        lin_x_ini = 215
        lin_x_fin = lin_x_ini + txt_larg
        lin_y = alt_pag - 302
        c.line(lin_x_ini, lin_y, lin_x_fin, lin_y)
    c.drawString(75, alt_pag - 320, 'TOTAL DE USUÁRIOS:')
    c.drawString(235, alt_pag - 320, f'{empresa.quant_usuarios} Usuário(s)')
    txt_larg = c.stringWidth(f'{empresa.quant_usuarios} Usuário(s)')
    lin_x_ini = 235
    lin_x_fin = lin_x_ini + txt_larg
    lin_y = alt_pag - 322
    c.line(lin_x_ini, lin_y, lin_x_fin, lin_y)
    c.drawString(75, alt_pag - 420, 'DATA DA MIGRAÇÃO:')
    c.drawString(235, alt_pag - 420, f'{empresa.data_doc}')
    txt_larg = c.stringWidth(f'{empresa.data_doc}')
    lin_x_ini = 235
    lin_x_fin = lin_x_ini + txt_larg
    lin_y = alt_pag - 422
    c.line(lin_x_ini, lin_y, lin_x_fin, lin_y)
    c.drawString(75, alt_pag - 460, 'REPRESENTANTE:')
    c.drawString(210, alt_pag - 460, 'ALLIAN SISTEMAS / TEC-SEG')
    txt_larg = c.stringWidth('ALLIAN SISTEMAS / TEC-SEG')
    lin_x_ini = 210
    lin_x_fin = lin_x_ini + txt_larg
    lin_y = alt_pag - 462
    c.line(lin_x_ini, lin_y, lin_x_fin, lin_y)
    c.save()
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'filename="DOC. MIGRAÇÃO - {empresa.nome}.pdf"'
    return response

logger = logging.getLogger(__name__)

@csrf_exempt
def webhook_whatsapp(request):
    if request.method == "GET":
        verify_token = getattr(settings, "WHATSAPP_VERIFY_TOKEN", None) or os.environ.get("WHATSAPP_VERIFY_TOKEN")
        mode = request.GET.get("hub.mode")
        token = request.GET.get("hub.verify_token")
        challenge = request.GET.get("hub.challenge")
        logger.info("Webhook GET: %s from %s", dict(request.GET), request.META.get("REMOTE_ADDR"))
        if not mode:
            return HttpResponse(
                "<h3>Endpoint de Webhook WhatsApp</h3>"
                "<p>Este endpoint é usado pelo Meta para verificação/recebimento de mensagens.</p>"
                "<p>Para testar a verificação, faça um GET com <code>?hub.mode=subscribe&hub.verify_token=SEU_TOKEN&hub.challenge=NUMERO</code></p>",
                content_type="text/html"
            )
        if mode == "subscribe" and verify_token and token == verify_token:
            return HttpResponse(challenge or "", content_type="text/plain", status=200)
        return HttpResponse("Erro de verificação", status=403)
    elif request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))

            import json as _json
            logger.info("==== WEBHOOK COMPLETO ====\n%s",
                        _json.dumps(data, indent=4, ensure_ascii=False))
            entry_list = data.get("entry", [])
            if not entry_list:
                return JsonResponse({"status": "no entry"})
            changes_list = entry_list[0].get("changes", [])
            if not changes_list:
                return JsonResponse({"status": "no changes"})
            value = changes_list[0].get("value", {})
            contacts = value.get("contacts", [])
            nome = None
            if contacts:
                nome = contacts[0].get("profile", {}).get("name")
            statuses = value.get("statuses")
            if statuses:
                st = statuses[0]
                wamid_status = st.get("id")
                status_raw = st.get("status")
                numero = st.get("recipient_id")  # 👈 importante
                mapa = {"sent": "sent", "delivered": "delivered", "read": "read"}
                novo_status = mapa.get(status_raw)
                if wamid_status and novo_status:
                    WhatsAppMensagem.objects.filter(wamid=wamid_status, direcao="enviado").update(status=novo_status, atualizado_em=timezone.now())
                if status_raw == "read" and numero:
                    contato = WhatsAppContato.objects.filter(numero=numero).first()
                    if contato:
                        contato.ultimo_acesso = timezone.now()
                        contato.save(update_fields=["ultimo_acesso"])
                return JsonResponse({"status": "ok"})
            messages = value.get("messages")
            if not messages:
                return JsonResponse({"status": "no message"})
            mensagem_recebida = messages[0]
            numero = mensagem_recebida.get("from")
            tipo = mensagem_recebida.get("type")
            wamid = mensagem_recebida.get("id")  # pode ser None
            if wamid and WhatsAppMensagem.objects.filter(wamid=wamid).exists():
                return JsonResponse({"status": "duplicate"})
            contato, created = WhatsAppContato.objects.get_or_create(numero=numero)
            if nome and not contato.nome:
                contato.nome = nome
                contato.save(update_fields=["nome"])
            contato.ultimo_acesso = timezone.now()
            contato.save(update_fields=["ultimo_acesso"])
            if not contato.foto_url:
                try:
                    foto = get_profile_picture(numero)
                    if foto:
                        contato.foto_url = foto
                        contato.save(update_fields=["foto_url"])
                except Exception:
                    pass
            msg = WhatsAppMensagem.objects.create(contato=contato, direcao="recebido", tipo=tipo, wamid=wamid, lido=False)
            if tipo == "text":
                msg.texto = mensagem_recebida["text"]["body"]
            elif tipo in ["image", "document", "video", "audio"]:
                media_id = mensagem_recebida[tipo]["id"]
                msg.media_id = media_id
                arquivo = baixar_midia(media_id)
                if arquivo:
                    msg.arquivo.save(arquivo.name, arquivo)
            msg.save()
            logger.info("Mensagem salva de %s (%s) wamid=%s", numero, tipo, wamid)
        except Exception as e:
            logger.exception("Erro webhook: %s", e)
            return JsonResponse({"status": "error", "detail": str(e)}, status=500)
        return JsonResponse({"status": "ok"})

def nome_exibicao(contato):
    if contato.nome:
        return contato.nome

    numero = contato.numero
    return f"Cliente {numero[-4:]}"

@login_required
def whatsapp_app_view(request):
    return render(request, 'chat/app.html')

@login_required
def chat_view(request, numero):
    contato, _ = WhatsAppContato.objects.get_or_create(numero=numero)
    msgs = WhatsAppMensagem.objects.filter(contato=contato).order_by('criado_em')[:200]
    return render(request, 'chat/chat.html', {'contato': contato, 'mensagens': msgs})

@login_required
def chat_messages_api(request, numero):
    contato = get_object_or_404(WhatsAppContato, numero=numero)
    after = request.GET.get('after_id')
    after_int = 0
    if after:
        try:
            after_int = int(after)
        except (ValueError, TypeError):
            after_int = 0
    if after_int:
        qs = WhatsAppMensagem.objects.filter(contato=contato, id__gt=after_int).order_by('criado_em')
    else:
        qs = WhatsAppMensagem.objects.filter(contato=contato).order_by('-criado_em')[:200]
        qs = reversed(list(qs))
    data = []
    for m in qs:
        data.append({'id': m.id, 'direcao': m.direcao, 'tipo': m.tipo, 'texto': m.texto, 'media_id': m.media_id, 'arquivo_url': m.arquivo.url if m.arquivo else None, 'criado_em': m.criado_em.isoformat(), 'status': m.status})
    return JsonResponse({'mensagens': data})

@login_required
@require_POST
def chat_send_api(request, numero):
    contato, _ = WhatsAppContato.objects.get_or_create(numero=numero)
    body = json.loads(request.body.decode('utf-8'))
    texto = (body.get('texto') or '').strip()
    temp_id = body.get('temp_id')
    if not texto:
        return HttpResponseBadRequest("texto ausente")
    msg = WhatsAppMensagem.objects.create(contato=contato, direcao='enviado', tipo='text', texto=texto, status='pending')
    resp = enviar_texto(numero, texto)
    if resp.get('messages'):
        wamid = resp['messages'][0].get('id')
        msg.wamid = wamid
        msg.status = 'sent'
        msg.save()
    else:
        msg.status = 'failed'
        msg.save()
    return JsonResponse({'status': 'ok', 'message_id': msg.id, 'temp_id': temp_id})

@login_required
@require_POST
def chat_upload_media(request, numero):
    contato, _ = WhatsAppContato.objects.get_or_create(numero=numero)
    f = request.FILES.get('file')
    if not f:
        return HttpResponseBadRequest("arquivo ausente")
    mime = f.content_type or mimetypes.guess_type(f.name)[0] or ''
    if mime.startswith('image/'):
        tipo = 'image'
    elif mime.startswith('video/'):
        tipo = 'video'
    elif mime.startswith('audio/'):
        tipo = 'audio'
    else:
        tipo = 'document'
    msg = WhatsAppMensagem.objects.create(contato=contato, direcao='enviado', tipo=tipo, status='pending')
    msg.arquivo.save(f.name, f)
    msg.save()
    try:
        media_id = upload_midia(msg.arquivo.path)
        msg.media_id = media_id
        msg.save(update_fields=["media_id"])
        resp = enviar_midia(numero=numero, media_id=media_id, tipo=tipo, nome=f.name if tipo == "document" else None)
        if resp.get("messages"):
            wamid = resp["messages"][0].get("id")
            msg.wamid = wamid
            msg.status = "sent"
            msg.save(update_fields=["wamid", "status", "atualizado_em"])
        else:
            msg.status = "failed"
            msg.save(update_fields=["status", "atualizado_em"])
    except Exception:
        msg.status = "failed"
        msg.save(update_fields=["status", "atualizado_em"])
    return JsonResponse({"status": "ok", "message_id": msg.id, "tipo": msg.tipo, "arquivo_url": msg.arquivo.url if msg.arquivo else None, "wamid": msg.wamid, "msg_status": msg.status})

@login_required
def inbox_view(request):
    return render(request, 'chat/inbox.html')

@login_required
def inbox_list_api(request):
    q = (request.GET.get('q') or '').strip()
    contatos = WhatsAppContato.objects.all()
    if q:
        contatos = contatos.filter(Q(numero__icontains=q) | Q(nome__icontains=q))
    resposta = []
    for c in contatos:
        last_msg = WhatsAppMensagem.objects.filter(contato=c).order_by('-criado_em').first()

        last_text = ""
        last_tipo = "text"

        if last_msg:
            last_tipo = last_msg.tipo
            if last_msg.tipo == "text":
                last_text = last_msg.texto or ""
        else:
            mapa = {
                "image": "Foto",
                "video": "Vídeo",
                "audio": "Áudio",
                "document": "Documento",
            }
            last_text = mapa.get(last_msg.tipo, "Mensagem")

        resposta.append({
            "numero": c.numero,
            "nome": c.nome or f"Cliente {c.numero[-4:]}",
            "foto": c.foto_url,
            "last_text": last_text,
            "last_tipo": last_tipo,
            "last_time": last_msg.criado_em.isoformat() if last_msg else None,
        })
    resposta.sort(key=lambda x: x['last_time'], reverse=True)
    return JsonResponse({'conversas': resposta})

@login_required
@require_POST
def inbox_mark_read(request, numero):
    contato = get_object_or_404(WhatsAppContato, numero=numero)
    WhatsAppMensagem.objects.filter(contato=contato, direcao='recebido', lido=False).update(lido=True)
    return JsonResponse({'status': 'ok'})

@login_required
def chat_status_delta_api(request, numero):
    contato = get_object_or_404(WhatsAppContato, numero=numero)
    since = request.GET.get("since")
    since_dt = parse_datetime(since) if since else None
    if since_dt is None:
        since_dt = timezone.now() - timezone.timedelta(seconds=30)
    qs = (WhatsAppMensagem.objects.filter(contato=contato, direcao="enviado", atualizado_em__gt=since_dt).values("id", "status", "atualizado_em").order_by("atualizado_em"))
    updates = []
    last_ts = since_dt
    for m in qs:
        updates.append({"id": m["id"], "status": m["status"]})
        ts = m.get("atualizado_em")
        if ts and ts > last_ts:
            last_ts = ts
    return JsonResponse({"updates": updates, "server_time": timezone.now().isoformat(), "next_since": last_ts.isoformat()})

@login_required
def chat_info_api(request, numero):
    contato = get_object_or_404(WhatsAppContato, numero=numero)
    return JsonResponse({"numero": contato.numero,
        "nome": contato.nome or "", "foto": contato.foto_url, "ultimo_acesso": contato.ultimo_acesso.isoformat() if contato.ultimo_acesso else None})
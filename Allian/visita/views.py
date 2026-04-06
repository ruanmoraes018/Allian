from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import VisitaForm
from .models import Visita
from tarefas.models import Colaborador
from datetime import datetime, date, timedelta
from django.db.models.functions import Concat, Substr
from django.db.models import CharField
from math import radians, sin, cos, sqrt, atan2
from empresas.models import Empresa
import requests
from django.db.models.functions import Lower
import unicodedata
from django.db.models import Q
from django.http import JsonResponse

def gerar_visitas(cidade_origem_nome, user, colaboradores, request, latt, longg):
    def calcular_distancia(lat1, lon1, lat2, lon2):
        R = 6371.0  # Raio da Terra em km
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat / 2)**2 + cos(lat1) * cos(lat2) * sin(dlon / 2)**2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))
        return R * c
    def definir_intervalo(distancia):
        if distancia < 50:
            return 7  # Visitas semanais
        elif distancia < 200:
            return 30  # Visitas mensais
        else:
            return 90  # Visitas trimestrais
    minha_cidade_latitude = -1.7458
    minha_cidade_longitude = -47.0621
    empresas_origem = Empresa.objects.filter(cidade=cidade_origem_nome)
    if not empresas_origem.exists():
        try:
            if cidade_origem_nome == '':
                raise ValueError("Nenhuma empresa encontrada na cidade informada.")
            else:
                raise ValueError(f"Nenhuma empresa encontrada na cidade '{cidade_origem_nome}'.")
        except ValueError as e:
            messages.info(request, str(e))
    hoje = datetime.now()
    visitas = []
    for empresa in empresas_origem:
        if not empresa.latitude or not empresa.longitude:
            print(f"Coordenadas ausentes para {empresa.nome}. Consultando API...")
            cidade = empresa.cidade
            url = f"https://nominatim.openstreetmap.org/search?q={cidade}&format=json&limit=1"
            response = requests.get(url)
            if empresa.latitude is None and empresa.longitude is None:
                latt = request.POST.get('latitude')
                longg = request.POST.get('longitude')
                empresa.latitude = float(latt)
                empresa.longitude = float(longg)
                empresa.save()  # Salvar as coordenadas no banco de dados
                print(f"Coordenadas atualizadas para {empresa.nome}: {empresa.latitude}, {empresa.longitude}")
            else:
                print(f"Erro ao consultar API para {empresa.nome}. Ignorando.")
                continue
        distancia = calcular_distancia(
            float(empresa.latitude), float(empresa.longitude),
            minha_cidade_latitude, minha_cidade_longitude
        )
        intervalo = definir_intervalo(distancia)
        proxima_visita = hoje + timedelta(days=intervalo)
        visita = Visita(
            emp=empresa,
            servico="Manutenção Preventiva",
            dt_visita=hoje.strftime('%d/%m/%Y'),
            px_visita=proxima_visita.strftime('%d/%m/%Y'),
            sit="Pendente",
            user=user
        )
        visita.save()
        if colaboradores:
            visita.colaboradores.set(colaboradores)
        visitas.append(visita)
        print(f"Visita criada para {empresa.nome}.")
    return visitas

@login_required
def gerar_visitas_view(request):
    if request.method == 'POST':
        cidade_origem_nome = request.POST.get('cidade_origem')
        colaboradores_ids = request.POST.getlist('colaboradores')
        latt = request.POST.get('latitude')
        longg = request.POST.get('longitude')
        try:
            colaboradores = Colaborador.objects.filter(id__in=colaboradores_ids) if colaboradores_ids else []
            visitas = gerar_visitas(cidade_origem_nome, request.user, colaboradores, request, latt, longg)
            if visitas:
                messages.success(request, f"Visitas geradas com sucesso para '{cidade_origem_nome}'. Total: {len(visitas)}.")
        except ValueError as e:
            messages.error(request, str(e))
        except Exception as e:
            messages.error(request, f"Erro ao gerar visitas: {str(e)}")
        return redirect('/visitas/lista/')

def remove_accents(input_str):
    nfkd_form = unicodedata.normalize('NFKD', input_str)
    return ''.join([c for c in nfkd_form if not unicodedata.combining(c)])

@login_required
def lista_visitas(request):
    hoje = date.today()
    search = request.GET.get('search')
    dt_ini = request.GET.get('dt_ini')
    dt_fim = request.GET.get('dt_fim')
    sit = request.GET.get('sit')
    por_dt = request.GET.get('por_dt')
    emp = request.GET.get('emp')
    reg = request.GET.get('reg', '10')
    visitas = Visita.objects.filter(user=request.user).order_by('dt_visita')
    visitas = visitas.annotate(
        dt_visita_sortable=Concat(
            Substr('dt_visita', 7, 4),
            Substr('dt_visita', 4, 2),
            Substr('dt_visita', 1, 2),
            output_field=CharField()
        )
    )
    if search:
        normalized_search = remove_accents(search).lower()
        visitas = visitas.annotate(
            cidade_lower=Lower('emp__cidade')  # Use __ para acessar o campo relacionado
        ).filter(
            Q(cidade_lower__icontains=normalized_search) | Q(emp__cidade__icontains=search)
        ).order_by('dt_visita')
    if por_dt == 'Sim' and dt_ini and dt_fim:  # Verifica se o filtro por data está habilitado
        try:
            dt_ini_dt = datetime.strptime(dt_ini, '%d/%m/%Y')
            dt_fim_dt = datetime.strptime(dt_fim, '%d/%m/%Y')
            dt_ini_sort = dt_ini_dt.strftime('%Y%m%d')
            dt_fim_sort = dt_fim_dt.strftime('%Y%m%d')
            visitas = visitas.filter(dt_visita_sortable__gte=dt_ini_sort, dt_visita_sortable__lte=dt_fim_sort)
        except ValueError:
            visitas = Visita.objects.none()
    if sit == 'Pendente' or sit == 'Realizada':
        visitas = visitas.filter(sit=sit)
    if emp:
        visitas = visitas.filter(emp=emp)
    if not sit and not por_dt and not emp:
        hoje_sort = hoje.strftime('%Y%m%d')
        visitas = visitas.filter(dt_visita_sortable=hoje_sort)
    if reg == 'todas':
        num_pagina = visitas.count()  # Mostra todas as visitas
    else:
        try:
            num_pagina = int(reg)  # Converte 'registros' em um número
        except ValueError:
            num_pagina = 10  # Valor padrão se não for possível converter
    paginator = Paginator(visitas, num_pagina)
    page = request.GET.get('page')
    visitas_paginadas = paginator.get_page(page)
    visitas_pagina_atual = visitas_paginadas.object_list
    visitas_realizadas_pagina_atual = sum(1 for visita in visitas_pagina_atual if visita.sit == 'Realizada')
    visitas_pendentes_pagina_atual = sum(1 for visita in visitas_pagina_atual if visita.sit == 'Pendente')
    colaboradores = Colaborador.objects.all()
    return render(request, 'visita/lista_visitas.html', {
        'visitas': visitas_paginadas,
        'colaboradores': colaboradores,
        'sit': sit,
        'dt_ini': dt_ini,
        'dt_fim': dt_fim,
        'por_dt': por_dt,
        'reg': reg,
        'visitas_pendentes': visitas_pendentes_pagina_atual,
        'visitas_realizadas': visitas_realizadas_pagina_atual,
    })

@login_required
def lista_visitas_ajax(request):
    search = request.GET.get('search')
    dt_ini = request.GET.get('dt_ini')
    dt_fim = request.GET.get('dt_fim')
    por_dt = request.GET.get('por_dt')
    visitas = Visita.objects.filter(user=request.user).order_by('dt_visita')
    visitas = visitas.annotate(
        dt_visita_sortable=Concat(
            Substr('dt_visita', 7, 4),
            Substr('dt_visita', 4, 2),
            Substr('dt_visita', 1, 2),
            output_field=CharField()
        )
    )
    if search:
        normalized_search = remove_accents(search).lower()
        visitas = visitas.annotate(
            cidade_lower=Lower('emp__cidade')  # Use __ para acessar o campo relacionado
        ).filter(
            Q(cidade_lower__icontains=normalized_search) | Q(emp__cidade__icontains=search)
        ).order_by('dt_visita')
    else:
        visitas = Visita.objects.select_related('emp').filter(user=request.user, sit='Pendente')
    visitas_data = [{'id': visita.id, 'empresa_visita': visita.emp.nome, 'cidade_empresa': visita.emp.cidade, 'data': visita.dt_visita} for visita in visitas]
    hoje = date.today()
    sete_dias_adiante = hoje + timedelta(days=7)
    notificacoes_visitas = []
    for i in range(8):
        dia_atual = hoje + timedelta(days=i)
        data_str = dia_atual.strftime('%d/%m')
        visitas_agendadas = Visita.objects.filter(
            user=request.user,
            dt_visita__contains=data_str,
            sit='Pendente'
        ).select_related('emp').values('emp__nome', 'dt_visita', 'emp__cidade')
        for visita in visitas_agendadas:
            notificacoes_visitas.append({
                'empresa_visita': visita['emp__nome'],
                'data': visita['dt_visita'],
                'cidade_empresa': visita['emp__cidade']
            })
    return JsonResponse({'notificacoes_visitas': notificacoes_visitas, 'visitas': visitas_data})

@login_required
def atualizar_visitas_em_massa(request):
    if request.method == "POST":
        visitas_ids = request.POST.getlist('multi')  # IDs das visitas selecionadas
        colaboradores_ids = request.POST.getlist('colaborador')  # IDs dos colaboradores selecionados
        switch_visita = request.POST.get('switchVisita')  # Estado do switch 'Finalizar Visitas'
        data_visita = request.POST.get('dt_visita')  # Nova data da visita
        proxima_visita = request.POST.get('px_visita')  # Próxima visita
        visitas = Visita.objects.filter(id__in=visitas_ids)
        colaboradores = Colaborador.objects.filter(id__in=colaboradores_ids)
        if not visitas.exists():
            messages.error(request, 'Nenhuma visita selecionada.')
            return redirect('/visitas/lista/')
        alguma_alteracao = False  # Rastreamento de alterações
        for visita in visitas:
            if colaboradores_ids:
                visita.colaboradores.set(colaboradores)
                alguma_alteracao = True
            if switch_visita == 'on':  # O switch envia "on" quando ativo
                serv = 'MANUTENÇÃO PREVENTIVA'
                if visita.sit == 'Pendente':
                    nv_visita, created = Visita.objects.get_or_create(
                        emp=visita.emp,
                        dt_visita=visita.px_visita,
                        px_visita='',  # Limpa a data da próxima visita
                        defaults={
                            'user': request.user,
                            'sit': visita.sit,
                            'servico': serv,
                        }
                    )
                    if created:
                        nv_visita.colaboradores.set(visita.colaboradores.all())
                    visita.sit = "Realizada"
                    visita.save()  # Não esqueça de salvar as mudanças
                    alguma_alteracao = True
            if data_visita and proxima_visita:
                visita.dt_visita = data_visita
                visita.px_visita = proxima_visita
                alguma_alteracao = True
            visita.save()
        if alguma_alteracao:
            messages.success(request, 'Visitas atualizadas com sucesso!')
        else:
            messages.info(request, 'Nenhuma alteração realizada.')
    else:
        messages.info(request, 'Nenhuma alteração realizada.')
    return redirect('/visitas/lista/')

@login_required
def adicionar_visita(request):
    if request.method == 'POST':
        form = VisitaForm(request.POST)
        if form.is_valid():
            visita = form.save(commit=False)
            visita.sit = 'Pendente'
            visita.user = request.user
            visita.save()
            form.save_m2m()  # Salvar os relacionamentos ManyToMany
            colaboradores = visita.colaboradores.all()
            if colaboradores.count() == 1:
                colaboradores_nomes = colaboradores[0].nome_colaborador  # Um único colaborador
            else:
                colaboradores_nomes = ', '.join([colaborador.nome_colaborador for colaborador in colaboradores])
                print(colaboradores_nomes)
            messages.success(request, 'Visita agendada com sucesso!')
            id_emp = str(visita.emp.id)
            return redirect('/visitas/lista/?emp=' + id_emp)
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'visita/adicionar-visita.html', {'form': form, 'error_messages': error_messages})
    else:
        form = VisitaForm()
    return render(request, 'visita/adicionar-visita.html', {'form': form})

@login_required
def clonar_visita(request, id):
    visita = get_object_or_404(Visita, pk=id)
    if request.method == 'POST':
        form = VisitaForm(request.POST)
        if form.is_valid():
            nova_visita = form.save(commit=False)
            nova_visita.user = request.user  # Atribui o usuário atual
            nova_visita.sit = "Pendente"
            nova_visita.save()
            form.save_m2m()  # Salva relações Many-to-Many, se houver
            messages.success(request, 'Visita agendada com sucesso!')
            id_emp = str(visita.emp.id)
            return redirect('/visitas/lista/?emp=' + id_emp)  # Redireciona para a lista ou outro lugar
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'visita/clonar_visita.html', {'form': form, 'error_messages': error_messages})
    else:
        form = VisitaForm(instance=visita)
    return render(request, 'visita/clonar_visita.html', {'form': form})

@login_required
def atualizar_visita(request, id):
    visita = get_object_or_404(Visita, pk=id)
    if request.method == 'POST':
        form = VisitaForm(request.POST, instance=visita)
        if form.is_valid():
            visita = form.save(commit=False)
            visita.save()
            form.save_m2m()  # Save the ManyToMany relationships
            colaboradores = visita.colaboradores.all()
            if colaboradores.count() == 1:
                colaboradores_nomes = colaboradores[0].nome_colaborador  # Um único colaborador
            else:
                colaboradores_nomes = ', '.join([colaborador.nome_colaborador for colaborador in colaboradores])  # Vários colaboradores
            print(colaboradores_nomes)
            messages.success(request, 'Visita atualizada com sucesso!')
            id_emp = str(visita.emp.id)
            return redirect('/visitas/lista/?emp=' + id_emp)
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'visita/atualizar_visita.html', {'form': form, 'visita': visita, 'error_messages': error_messages})
    else:
        form = VisitaForm(instance=visita)
    return render(request, 'visita/atualizar_visita.html', {'form': form, 'visita': visita})

@login_required
def deletar_visita(request, id):
    visita = get_object_or_404(Visita, pk=id)
    visita.delete()
    messages.success(request, 'Visita deletada com sucesso!')
    return redirect('/visitas/lista/')

@login_required
def finalizar_visita(request, id):
    visita = get_object_or_404(Visita, pk=id)
    if(visita.sit == 'Pendente'):
        serv = 'MANUTENÇÃO PREVENTIVA'
        nv_visita, created = Visita.objects.get_or_create(
            emp=visita.emp,
            dt_visita=visita.px_visita,
            px_visita='',  # Limpa a data da próxima visita
            defaults={
                'user': request.user,
                'sit': visita.sit,
                'servico': serv,
            }
        )
        if created:
            nv_visita.colaboradores.set(visita.colaboradores.all())
        visita.sit = 'Realizada'
        messages.success(request, 'Visita Realizada com êxito!')
    else:
        visita.sit = 'Pendente'
        messages.warning(request, 'Visita Reaberta com êxito!')
    visita.save()
    id_emp = str(visita.emp.id)
    dt = str(visita.dt_visita)
    return redirect('/visitas/lista/?emp=' + id_emp + '&col=&sit=&por_dt=Sim&dt_ini=' + dt + '&dt_fim=' + dt)

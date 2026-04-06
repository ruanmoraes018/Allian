from django.core.paginator import Paginator
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from datetime import date, datetime, timedelta
from .forms import TarefaForm, ColaboradorForm
from .models import Tarefa, Colaborador
from empresas.models import Empresa
from django.db.models import Q
import requests

@login_required
def lista_tarefas(request):
    today = date.today()
    tp = request.GET.get('tp')
    search = request.GET.get('search')
    filter_status = request.GET.get('sit')
    dt_ini = request.GET.get('dt_ini')
    dt_fim = request.GET.get('dt_fim')
    por_dt = request.GET.get('por_dt')
    reg = request.GET.get('reg', '10')  # Valor padrão de 10 registros
    col = request.GET.get('col')
    tarefas = Tarefa.objects.filter(user=request.user).order_by('data_realizacao')
    if tp == 'desc' and search: tarefas = tarefas.filter(Q(atividade__icontains=search.strip()))
    elif tp == 'cod' and search:
        try:
            codigo = int(search)
            tarefas = tarefas.filter(id=codigo)
        except ValueError: tarefas = Tarefa.objects.none()
    if por_dt == 'Sim' and dt_ini and dt_fim:
        try:
            dt_ini = datetime.strptime(dt_ini, '%d-%m-%Y')
            dt_fim = datetime.strptime(dt_fim, '%d-%m-%Y') + timedelta(days=1)
            tarefas = tarefas.filter(data_realizacao__range=(dt_ini, dt_fim))
        except ValueError: pass  # Ignorar erro de data inválida
    if filter_status == 'Resolvida': tarefas = tarefas.filter(finalizada='Resolvida')
    elif filter_status == 'Pendente': tarefas = tarefas.filter(finalizada='Pendente')
    elif filter_status == 'Todas': tarefas = tarefas.filter(user=request.user)
    if col: tarefas = tarefas.filter(colaboradores=col)
    if not search and not filter_status and not por_dt and not col: tarefas = tarefas.filter(data_realizacao__date=today, finalizada='Pendente')
    if reg == 'todas':
        num_pagina = tarefas.count()
        if num_pagina == 0:
            num_pagina = 1  # Evita divisão por zero
    else:
        try: num_pagina = int(reg)  # Converte 'registros' em um número
        except ValueError: num_pagina = 10  # Valor padrão se não for possível converter
    paginator = Paginator(tarefas, num_pagina)
    page = request.GET.get('page')
    tarefas_paginadas = paginator.get_page(page)
    tarefas_pagina_atual = tarefas_paginadas.object_list
    tarefas_resolvidas_pagina_atual = sum(1 for tarefa in tarefas_pagina_atual if tarefa.finalizada == 'Resolvida')
    tarefas_pendentes_pagina_atual = sum(1 for tarefa in tarefas_pagina_atual if tarefa.finalizada == 'Pendente')
    colaboradores = Colaborador.objects.all()
    return render(request, 'tarefas/lista_tarefas.html', { 'tarefas': tarefas_paginadas, 'search': search, 'tp': tp, 'sit': filter_status, 'dt_ini': dt_ini, 'dt_fim': dt_fim, 'por_dt': por_dt, 'reg': reg, 'colaboradores': colaboradores, 'tarefas_pendentes': tarefas_pendentes_pagina_atual, 'tarefas_resolvidas': tarefas_resolvidas_pagina_atual})

@login_required
def atualizar_tarefas_em_massa(request):
    if request.method == "POST":
        tarefas_ids = request.POST.getlist('multi')
        colaboradores_ids = request.POST.getlist('colaborador')
        empresas_ids = request.POST.getlist('empresa')
        switchTarefa = request.POST.getlist('switchTarefa')
        if not tarefas_ids:
            messages.info(request, 'Nenhuma tarefa selecionada.')
            return redirect('/tarefas/lista/')
        tarefas = Tarefa.objects.filter(id__in=tarefas_ids)
        if colaboradores_ids: colaboradores = Colaborador.objects.filter(id__in=colaboradores_ids)
        if empresas_ids: empresa = Empresa.objects.get(id=empresas_ids[0])  # Pega a primeira empresa (ajuste conforme necessário)
        for tarefa in tarefas:
            if empresas_ids: tarefa.nome_emp_cli = empresa
            elif colaboradores_ids: tarefa.colaboradores.set(colaboradores)
            elif switchTarefa: tarefa.finalizada = "Resolvida"
            elif empresas_ids and colaboradores_ids and switchTarefa:
                tarefa.nome_emp_cli = empresa
                tarefa.colaboradores.set(colaboradores)
                tarefa.finalizada = "Resolvida"
            tarefa.save()
        if empresas_ids: messages.success(request, 'Empresas alteradas na(s) tarefa(s) com sucesso!')
        elif colaboradores_ids: messages.success(request, 'Colaboradores alterados na(s) tarefa(s) com sucesso!')
        elif switchTarefa:
            messages.success(request, 'Tarefa(s) Finalizada(s) com sucesso!')
            # message = client.messages.create( from_='whatsapp:+14155238886', body=f'*{len(tarefas)} Tarefa(s) Finalizada(s) com sucesso!*', to='whatsapp:+559185246381')
            # print(message.sid)
        elif empresas_ids and colaboradores_ids and switchTarefa: messages.success(request, 'Tarefa(s) alterada(s) e Finalizada(s) com sucesso!')
        if not empresas_ids and not colaboradores_ids and not switchTarefa: messages.info(request, 'Nenhuma alteração realizada.')
    else: messages.info(request, 'Nenhum colaborador ou empresa definido.')
    return redirect('/tarefas/lista/')

@login_required
def adicionar_tarefas(request):
    if request.method == 'POST':
        form = TarefaForm(request.POST)
        if form.is_valid():
            tarefa = form.save(commit=False)
            tarefa.finalizada = 'Pendente'
            tarefa.user = request.user
            agora = datetime.now()
            if tarefa.data_agendamento is None: tarefa.data_realizacao = agora  # agora já é um objeto datetime
            else: tarefa.data_realizacao = datetime.strptime(request.POST.get('data_agendamento'), '%Y-%m-%dT%H:%M')
            tarefa.save()
            messages.success(request, 'Tarefa adicionada com sucesso!')
            form.save_m2m()  # Salvar os relacionamentos ManyToMany
            # colaboradores = tarefa.colaboradores.all()
            # if colaboradores.count() == 1: colaboradores_nomes = colaboradores[0].nome  # Um único colaborador
            # else: colaboradores_nomes = ', '.join([colaborador.nome for colaborador in colaboradores])  # Vários colaboradores
            # if tarefa.data_agendamento:
            #     numero = '5591982817656'
            #     mensagem = (f'*NOVA TAREFA AGENDADA - ID: {tarefa.id}*\n\n' +
            #         f'Empresa: *{tarefa.nome_emp_cli}*\n\n' +
            #         f'Horário do Agendamento: *{tarefa.data_realizacao.strftime("%d/%m/%Y | %H:%M")}*')
            #     enviar_msg(numero, mensagem)
            # else:
            #     numero = '5591982817656'
            #     mensagem = (f'*NOVA TAREFA - ID: {tarefa.id}*\n\n' +
            #         f'Empresa: *{tarefa.nome_emp_cli}*\n\n' +
            #         f'Horário: *{tarefa.data_realizacao.strftime("%d/%m/%Y | %H:%M")}*')
            #     enviar_msg(numero, mensagem)

            # print(message.sid)
            id_tarefa = str(tarefa.id)
            return redirect('/tarefas/lista/?tp=cod&search=' + id_tarefa)
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'tarefas/adicionar_tarefa.html', {'form': form, 'error_messages': error_messages})
    else: form = TarefaForm()
    tarefas = Tarefa.objects.all()
    return render(request, 'tarefas/adicionar_tarefa.html', {'form': form, 'tarefas': tarefas})

@login_required
def atualizar_tarefa(request, id):
    tarefa = get_object_or_404(Tarefa, pk=id)
    if request.method == 'POST':
        form = TarefaForm(request.POST, instance=tarefa)
        if form.is_valid():
            tarefa = form.save(commit=False)
            agora = datetime.now()
            if tarefa.data_agendamento is None: tarefa.data_realizacao = agora
            else: tarefa.data_realizacao = form.cleaned_data['data_agendamento']
            tarefa.save()
            form.save_m2m()  # Save the ManyToMany relationships
            # colaboradores = tarefa.colaboradores.all()
            # if colaboradores.count() == 1: colaboradores_nomes = colaboradores[0].nome  # Um único colaborador
            # else: colaboradores_nomes = ', '.join([colaborador.nome for colaborador in colaboradores])  # Vários colaboradores
            # numero = '5591982817656'
            # mensagem = (f'*TAREFA ({tarefa.id}) Atualizada, vide alterações:*\n\n' +
            #     f'Empresa: *{tarefa.nome_emp_cli}*\n\n' +
            #     f'Horário: *{tarefa.data_realizacao.strftime("%d/%m/%Y | %H:%M")}*')
            # enviar_msg(numero, mensagem)
            messages.success(request, 'Tarefa atualizada com sucesso!')
            id_tarefa = str(tarefa.id)
            return redirect('/tarefas/lista/?tp=cod&search=' + id_tarefa)
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'tarefas/atualizar_tarefa.html', {'form': form, 'tarefa': tarefa, 'error_messages': error_messages})
    else: form = TarefaForm(instance=tarefa)
    return render(request, 'tarefas/atualizar_tarefa.html', {'form': form, 'tarefa': tarefa})

@login_required
def deletar_tarefa(request, id):
    tarefa = get_object_or_404(Tarefa, pk=id)
    tarefa.delete()
    messages.success(request, 'Tarefa deletada com sucesso!')
    return redirect('/tarefas/lista/')

@login_required
def mudar_status(request, id):
    tarefa = get_object_or_404(Tarefa, pk=id)
    agora = datetime.now()
    if(tarefa.finalizada == 'Pendente' or tarefa.finalizada == 'pendente'):
        tarefa.finalizada = 'Resolvida'
        tarefa.updated_at = agora
        # messages.success(request, 'Tarefa concluída com sucesso!')
        # numero = '5591982817656'
        # mensagem = (f'*TAREFA ({tarefa.id}) Finalizada com sucesso pelo sistema!*\n\n' +
        #     f'Horário de Término: *{tarefa.updated_at.strftime("%d/%m/%Y | %H:%M")}*')
        # enviar_msg(numero, mensagem)
    else:
        tarefa.finalizada = 'Pendente'
        messages.warning(request, 'Tarefa reaberta com sucesso!')
    agora = datetime.now()
    tarefa.updated_at = agora
    tarefa.save()
    id_tarefa = str(tarefa.id)
    return redirect('/tarefas/lista/?tp=cod&search=' + id_tarefa)

@login_required
def lista_colaboradores(request):
    tp = request.GET.get('tp')
    search = request.GET.get('s')
    sit = request.GET.get('sit', 'Ativo')
    reg = request.GET.get('reg', '10')
    colaboradores = Colaborador.objects.filter(user=request.user).order_by('nome_colaborador')
    if tp == 'desc' and search: colaboradores = colaboradores.filter(nome_colaborador__icontains=search)
    elif tp == 'cod' and search:
        try:
            codigo = int(search)
            colaboradores = colaboradores.filter(id=codigo)
        except ValueError: colaboradores = Colaborador.objects.none()
    if sit in ['Ativo', 'Inativo']: colaboradores = colaboradores.filter(situacao=sit)
    elif sit == 'Todos': colaboradores = colaboradores.filter(user=request.user)
    if reg == 'todos':
        num_pagina = colaboradores.count()
        if num_pagina == 0:
            num_pagina = 1  # Evita divisão por zero
    else:
        try: num_pagina = int(reg)  # Converte 'registros' em um número
        except ValueError: num_pagina = 10  # Valor padrão se não for possível converter
    paginator = Paginator(colaboradores, num_pagina)
    page = request.GET.get('page')
    colaboradores = paginator.get_page(page)
    return render(request, 'colaboradores/lista.html', { 'colaboradores': colaboradores, 'search': search, 'tp': tp, 'sit': sit, 'reg': reg})

@login_required
def add_colaborador(request):
    if request.method == 'POST':
        form = ColaboradorForm(request.POST)
        if form.is_valid():
            col = form.save(commit=False)
            col.user = request.user
            col.save()
            messages.success(request, 'Colaborador adicionado com sucesso!')
            return redirect('/tarefas/colaboradores/?tp=cod&s=' + str(col.id))
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'colaboradores/add.html', {'form': form, 'error_messages': error_messages})
    else: form = ColaboradorForm()
    return render(request, 'colaboradores/add.html', {'form': form})

@login_required
def att_colaborador(request, id):
    col = get_object_or_404(Colaborador, pk=id)
    form = ColaboradorForm(request.POST, instance=col)
    if request.method == 'POST':
        form = ColaboradorForm(request.POST, instance=col)
        if form.is_valid():
            col = form.save(commit=False)
            col.save()
            messages.success(request, 'Colaborador atualizado com sucesso!')
            return redirect('/tarefas/colaboradores/?tp=cod&s=' + str(col.id))
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'colaboradores/att.html', {'form': form, 'col': col, 'error_messages': error_messages})
    else: form = ColaboradorForm(instance=col)
    return render(request, 'colaboradores/att.html', {'form': form, 'col': col})

@login_required
def del_colaborador(request, id):
    col = get_object_or_404(Colaborador, pk=id)
    col.delete()
    messages.success(request, 'Colaborador deletado com sucesso!')
    return redirect('/tarefas/colaboradores/')

@login_required
def alt_sit_col(request, id):
    col = get_object_or_404(Colaborador, pk=id)
    if col.situacao == "Ativo":
        col.situacao = 'Inativo'
        messages.success(request, 'Colaborador Inativado com sucesso!')
    else:
        col.situacao = 'Ativo'
        messages.success(request, 'Colaborador Reativado com sucesso!')
    col.save()
    return redirect('/tarefas/colaboradores/?tp=cod&s=' + str(col.id))
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import MembroForm
from .models import Membro
from datetime import datetime, date, timedelta
from django.http import JsonResponse
from django.db.models import Q
import unicodedata
from django.db.models.functions import Substr

def remove_accents(input_str):
    nfkd_form = unicodedata.normalize('NFKD', input_str)
    return ''.join([c for c in nfkd_form if not unicodedata.combining(c)])

@login_required
def lista_membros(request):
    search = request.GET.get('search')
    data = request.GET.get('data')
    sit = request.GET.get('sit')
    por_dt = request.GET.get('por_dt')
    emp = request.GET.get('emp')
    reg = request.GET.get('reg', '10')
    membros = Membro.objects.filter(user=request.user).order_by('nome')
    if search:
        normalized_search = remove_accents(search).lower()
        membros = membros.filter(Q(nome_normalizado__icontains=normalized_search))
    if por_dt == 'Sim' and data:  # Verifica se o filtro por data está habilitado
        try:
            data_date = datetime.strptime(data, '%d/%m/%Y')
            dia_mes = data_date.strftime('%d/%m')
            membros = membros.annotate(dia_mes=Substr('data_aniversario', 1, 5)).filter(dia_mes=dia_mes)
        except ValueError:
            pass  # Ignorar erro de data inválida
    if sit == 'Ativo':
        membros = membros.filter(situacao=sit)
    elif sit == 'Inativo':
        membros = membros.filter(situacao=sit)
    if emp:
        membros = membros.filter(empresa_cliente=emp)
    if not search and not sit and not por_dt and not emp:
        membros = membros.filter(situacao='Ativo')
    if reg == 'todas':
        num_pagina = membros.count()  # Mostra todas as tarefas
    else:
        try:
            num_pagina = int(reg)  # Converte 'registros' em um número
        except ValueError:
            num_pagina = 10  # Valor padrão se não for possível converter
    paginator = Paginator(membros, num_pagina)
    page = request.GET.get('page')
    membros_paginados = paginator.get_page(page)
    return render(request, 'membros/lista_membros.html', {
        'membros': membros_paginados,
        'search': search,
        'sit': sit,
        'data': data,
        'por_dt': por_dt,
        'reg': reg,
    })

@login_required
def lista_membros_ajax(request):
    search = request.GET.get('search')
    data = request.GET.get('data')
    if search:
        membros = Membro.objects.filter(nome__icontains=search, user=request.user, situacao='Ativo')
    elif data:
        data_date = datetime.strptime(data, '%d/%m/%Y')
        data_str = data_date.strftime('%d/%m/%Y')
        membros = Membro.objects.filter(data_aniversario=data_str, user=request.user, situacao='Ativo')
    else:
        membros = Membro.objects.select_related('empresa_cliente').filter(user=request.user, situacao='Ativo')
    membros_data = [{'id': membro.id, 'nome': membro.nome, 'nome_empresa': membro.empresa_cliente.nome} for membro in membros]
    hoje = date.today()
    notificacoes_aniversarios = []

    for i in range(10):  # agora são 10 dias
        dia_atual = hoje + timedelta(days=i)
        data_str = dia_atual.strftime('%d/%m')

        membros_aniversariantes = Membro.objects.filter(
            user=request.user,
            data_aniversario__contains=data_str,
            situacao='Ativo'
        ).select_related('empresa_cliente').values(
            'nome',
            'data_aniversario',
            'empresa_cliente__nome'
        )

        for membro in membros_aniversariantes:
            notificacoes_aniversarios.append({
                'nome': membro['nome'],
                'tipo': 'Aniversário',
                'data': membro['data_aniversario'],
                'empresa': membro['empresa_cliente__nome']
            })
    return JsonResponse({'notificacoes_aniversarios': notificacoes_aniversarios, 'membros': membros_data})

@login_required
def adicionar_membro(request):
    if request.method == 'POST':
        form = MembroForm(request.POST)
        if form.is_valid():
            membro = form.save(commit=False)
            if not membro.data_aniversario:
                membro.data_aniversario = "-"
            membro.user = request.user
            membro.save()
            messages.success(request, 'Membro adicionado com sucesso!')
            return redirect('/membros/lista/')
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'membros/adicionar_membro.html', {'form': form, 'error_messages': error_messages})
    else:
        form = MembroForm()
    return render(request, 'membros/adicionar_membro.html', {'form': form})

@login_required
def atualizar_membro(request, id):
    membro = get_object_or_404(Membro, pk=id)
    form = MembroForm(instance=membro)
    if(request.method == 'POST'):
        form = MembroForm(request.POST, instance=membro)
        if(form.is_valid()):
            membro.save()
            messages.success(request, 'Membro atualizado com sucesso!')
            return redirect('/membros/lista/?search=' + membro.nome)
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'membros/atualizar_membro.html', {'form': form, 'membro': membro, 'error_messages': error_messages})
    else:
        return render(request, 'membros/atualizar_membro.html', {'form': form, 'membro': membro})

@login_required
def deletar_membro(request, id):
    membro = get_object_or_404(Membro, pk=id)
    membro.delete()
    messages.success(request, 'Membro deletado com sucesso!')
    return redirect('/membros/lista/')

@login_required
def mudar_situacao_membro(request, id):
    membro = get_object_or_404(Membro, pk=id)
    if(membro.situacao == 'Ativo'):
        membro.situacao = 'Inativo'
        messages.warning(request, 'Membro Inativado com sucesso!')
    else:
        membro.situacao = 'Ativo'
        messages.success(request, 'Membro Ativado com sucesso!')
    membro.save()
    return redirect('/membros/lista/?search=' + membro.nome)


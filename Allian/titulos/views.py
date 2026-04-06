from django.core.paginator import Paginator
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from datetime import date, datetime
from .forms import TituloEmpForm
from .models import Titulo
from django.http import JsonResponse
from django.db.models.functions import Concat, Substr

@login_required
def lista_titulos(request):
    hoje = date.today()
    filter_status = request.GET.get('sit')
    dt_ini = request.GET.get('dt_ini')
    dt_fim = request.GET.get('dt_fim')
    por_dt = request.GET.get('por_dt')
    reg = request.GET.get('reg', '10')
    cliente = request.GET.get('cli')

    titulos = Titulo.objects.filter(user=request.user)

    # Se temos dt_emi_date (novo campo), use ele — é a forma correta no SQLite
    # Fallback para dt_emi_sortable (string) se dt_emi_date for NULL para muitos registros
    if not filter_status and not por_dt and not cliente:
        # prefere comparar com dt_emi_date
        titulos = titulos.filter(dt_emi_date=hoje, situacao='Aberta')

    if cliente:
        titulos = titulos.filter(empresa_tit=cliente)

    if por_dt == 'Sim' and dt_ini and dt_fim:
        try:
            dt_ini_dt = datetime.strptime(dt_ini, '%d/%m/%Y').date()
            dt_fim_dt = datetime.strptime(dt_fim, '%d/%m/%Y').date()
            titulos = titulos.filter(dt_emi_date__gte=dt_ini_dt, dt_emi_date__lte=dt_fim_dt)
        except ValueError:
            titulos = Titulo.objects.none()

    if filter_status in ('Aberta', 'Baixada'):
        titulos = titulos.filter(situacao=filter_status)
    elif filter_status == 'Todas':
        titulos = titulos.filter(user=request.user)

    if reg == 'todas':
        num_pagina = titulos.count()
    else:
        try:
            num_pagina = int(reg)
        except (ValueError, TypeError):
            num_pagina = 10

    # Ordena por dt_emi_date quando possível, caso haja nulos, ordenar por dt_emi (string) em seguida
    titulos = titulos.order_by('dt_emi_date', 'dt_emi')

    paginator = Paginator(titulos, num_pagina)
    page = request.GET.get('page')
    titulos_page = paginator.get_page(page)

    return render(request, 'titulos/lista_titulos.html', {
        'titulos': titulos_page,
        'cli': cliente,
        'sit': filter_status,
        'dt_ini': dt_ini,
        'dt_fim': dt_fim,
        'por_dt': por_dt,
        'reg': reg,
    })

@login_required
def lista_titulos_ajax(request):
    titulos = Titulo.objects.all()
    data = [{'id': titulo.id, 'situacao': titulo.situacao, 'dt_emi': titulo.dt_emi, 'dt_venc': titulo.dt_venc, 'cliente': {'id': titulo.cli.id, 'nome': titulo.cli.nome, 'empresa': {'id': titulo.cli.empresa_cliente.id, 'nome': titulo.cli.empresa_cliente.nome}}, 'vl_parc': titulo.vl_parc, 'obs': titulo.obs} for titulo in titulos]
    return JsonResponse(data, safe=False)

@login_required
def detalhes_titulos_ajax(request, titulo_id):
    try:
        titulo = Titulo.objects.get(pk=titulo_id)
        data = {'id': titulo.id, 'situacao': titulo.situacao, 'dt_emi': titulo.dt_emi, 'dt_venc': titulo.dt_venc, 'cliente': {'id': titulo.cli.id, 'nome': titulo.cli.nome, 'empresa': {'id': titulo.cli.empresa_cliente.id, 'nome': titulo.cli.empresa_cliente.nome}}, 'vl_parc': titulo.vl_parc, 'obs': titulo.obs}
        return JsonResponse(data)
    except Titulo.DoesNotExist:
        return JsonResponse({'error': 'Título não encontrado'}, status=404)

@login_required
def adicionar_titulo(request):
    if request.method == 'POST':
        form = TituloEmpForm(request.POST)
        if form.is_valid():
            titulo = form.save(commit=False)
            titulo.situacao = 'Aberta'
            titulo.user = request.user
            titulo.save()
            titulo.nr_tit = f'{titulo.id:02d}-01'
            titulo.save()
            titulo.vl_parc = titulo.vl_parc.replace(',', '.')
            titulo.save()
            messages.success(request, 'Título adicionado com sucesso!')
            id_cliente = str(titulo.empresa_tit.id)
            return redirect('/titulos/lista/?cli=' + id_cliente)
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'titulos/adicionar-titulo.html', {'form': form, 'error_messages': error_messages})
    else:
        form = TituloEmpForm()

    titulos = Titulo.objects.all()
    return render(request, 'titulos/adicionar-titulo.html', {'form': form, 'titulos': titulos})

@login_required
def atualizar_titulo(request, id):
    titulo = get_object_or_404(Titulo, pk=id)
    form = TituloEmpForm(instance=titulo)
    if request.method == 'POST':
        form = TituloEmpForm(request.POST, instance=titulo)
        if form.is_valid():
            titulo.nr_tit = titulo.nr_tit
            titulo.save()
            messages.success(request, 'Título atualizado com sucesso!')
            id_cliente = str(titulo.empresa_tit.id)
            return redirect('/titulos/lista/?cli=' + id_cliente + '&sit=Aberta&por_dt=Nao')
        else:
            error_messages = []
            for field in form:
                if field.errors:
                    for error in field.errors:
                        error_messages.append(f"<i class='fa-solid fa-xmark'></i> Campo ({field.label}) é obrigatório!")
            return render(request, 'titulos/atualizar-titulo.html', {'form': form, 'titulo': titulo, 'error_messages': error_messages})
    return render(request, 'titulos/atualizar-titulo.html', {'form': form, 'titulo': titulo})

@login_required
def deletar_titulo(request, id):
    titulo = get_object_or_404(Titulo, pk=id)
    titulo.delete()
    messages.success(request, 'Título deletado com sucesso!')
    return redirect('/titulos/lista/')

@login_required
def alterar_situacao_titulo(request, id):
    titulo = get_object_or_404(Titulo, pk=id)
    data = datetime.now()
    if(titulo.situacao == 'Aberta'):
        titulo.dt_pg = data.strftime('%d/%m/%Y')
        titulo.situacao = 'Baixada'
        messages.success(request, 'Título baixado com êxito!')
        titulo.save()
        id_cliente = str(titulo.empresa_tit.id)
        return redirect('/titulos/lista/?cli=' + id_cliente + '&sit=Aberta&por_dt=Nao')
    else:
        titulo.dt_pg = ""
        titulo.situacao = 'Aberta'
        messages.info(request, 'Título estornado com êxito!')
        id_cliente = str(titulo.empresa_tit.id)
        titulo.save()
        id_cliente = str(titulo.empresa_tit.id)
        return redirect('/titulos/lista/?cli=' + id_cliente + '&sit=Aberta&por_dt=Nao')


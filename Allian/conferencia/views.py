# app/views.py
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.db import transaction
from django.middleware.csrf import get_token
from .models import Conferencia, ItemConferencia
import json
from django.contrib import messages

def lista_conferencia(request):
    conferencias = Conferencia.objects.prefetch_related("itens").order_by("-criado_em")
    paginator = Paginator(conferencias, 10)
    page = request.GET.get("page")
    conferencias_paginadas = paginator.get_page(page)
    return render(request, "conferencia/lista.html", {"conferencias": conferencias_paginadas})

def add_conferencia(request):
    conf = Conferencia.objects.create()
    return redirect("detalhe-conferencia", pk=conf.id)

def detalhe_conferencia(request, pk):
    conf = get_object_or_404(Conferencia, pk=pk)
    itens = conf.itens.all().order_by('codigo')  # Ordena os itens pelo código
    return render(request, "conferencia/conferencia.html", {
        "conf": conf,
        "conf_id": conf.id,
        "itens": itens,
        "csrf_token": get_token(request)
    })

from django.views.decorators.http import require_GET

@require_GET
def conferencia_itens(request, pk):
    conf = get_object_or_404(Conferencia, pk=pk)
    itens = conf.itens.values('codigo', 'quantidade')  # Obter os itens como um dicionário
    return JsonResponse(list(itens), safe=False)

def deletar_conferencia(request, pk):
    conf = get_object_or_404(Conferencia, pk=pk)
    conf.delete()
    messages.success(request, 'Conferência deletada com sucesso!')
    return redirect("lista-conferencia")

def finalizar_conferencia(request, pk):
    conf = get_object_or_404(Conferencia, pk=pk)
    if conf.situacao == 'Aberta':
        conf.situacao = 'Finalizada'
        conf.save()
        messages.warning(request, 'Conferência Finalizada com sucesso!')
    else:
        messages.warning(request, 'Conferência já possui o status Finalizada!')
    return redirect('/conferencia/lista/')

@require_POST
def conferencia_sync(request, pk):
    conf = get_object_or_404(Conferencia, pk=pk)
    try:
        payload = json.loads(request.body.decode("utf-8"))
        items = payload.get("items", [])
        removed_items = payload.get("removed", [])  # Ajuste aqui
    except Exception:
        return JsonResponse({"ok": False, "error": "JSON inválido"}, status=400)

    with transaction.atomic():
        for it in items:
            codigo = (it.get("codigo") or "").strip()
            try:
                quantidade = int(it.get("quantidade") or 0)
            except ValueError:
                quantidade = 0
            if not codigo or quantidade <= 0:
                continue

            ItemConferencia.objects.update_or_create(
                conferencia=conf, codigo=codigo,
                defaults={"quantidade": quantidade}
            )
        # Remover itens
        for codigo in removed_items:  # Garantir que o código esteja correto
            ItemConferencia.objects.filter(conferencia=conf, codigo=codigo).delete()

    return JsonResponse({"ok": True})

@require_POST
def conferencia_observacao(request, pk):
    conf = get_object_or_404(Conferencia, pk=pk)
    try:
        payload = json.loads(request.body.decode("utf-8"))
        conf.observacao = payload.get("observacao", "")
        conf.descricao = payload.get("descricao", "")

        conf.tot_cod = payload.get("tot_cod", "")
        conf.tot_quant = payload.get("tot_quant", "")
        # ✅ BOOLEAN CORRETO
        conf.lerCodExt = bool(payload.get("lerCodExt", False))
        conf.lerCodNormal = bool(payload.get("lerCodNormal", False))
        conf.save(update_fields=["observacao", "descricao", "tot_cod", "tot_quant", "lerCodExt", "lerCodNormal"])
        return JsonResponse({"ok": True})
    except Exception:
        return JsonResponse({"ok": False}, status=400)

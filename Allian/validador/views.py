import os
from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from .utils import validar_planilha
from django.conf import settings
import pandas as pd
from django.http import HttpResponse

COLUNAS_OBRIGATORIAS = ["NCM", "Descricão"]

def baixar_modelo_importacao(request):
    colunas = COLUNAS_OBRIGATORIAS
    df = pd.DataFrame(columns=colunas)
    df.loc[0] = ["99999999", "Descrição exemplo"]
    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="modelo_importacao.xlsx"'
    with pd.ExcelWriter(response, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False)
    return response

def validar_ncm_view(request):
    resultados = None
    if request.method == 'POST' and request.FILES.get('arquivo'):
        arquivo = request.FILES['arquivo']
        fs = FileSystemStorage()
        filename = fs.save(arquivo.name, arquivo)
        caminho_arquivo = fs.path(filename)
        caminho_ncm = os.path.join(settings.MEDIA_ROOT, 'Tb_ncm_oficial.xlsx')
        resultados = validar_planilha(caminho_arquivo, caminho_ncm)
    return render(request, 'validador/validar_ncm.html', {'resultados': resultados})
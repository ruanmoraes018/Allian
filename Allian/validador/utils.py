import pandas as pd
import re
import numpy as np
from rapidfuzz import process, fuzz
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# 🔥 MODELO IA (carrega 1x só)
model = SentenceTransformer('all-MiniLM-L6-v2')

# 🔥 CACHE GLOBAL
DF_NCM_CACHE = None
EMBEDDINGS_CACHE = None
# UTILIDADES
def limpar_ncm(ncm):
    return ''.join(filter(str.isdigit, str(ncm))).zfill(8)

def normalizar_texto(texto):
    texto = str(texto).upper()
    texto = re.sub(r'\b\d+\s*(KG|G|L|ML|UN|UND)\b', '', texto)
    texto = re.sub(r'[^A-Z0-9 ]', ' ', texto)
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto

def encontrar_coluna(colunas, possiveis):
    for col in colunas:
        col_limpa = col.strip().upper()
        for p in possiveis:
            if p in col_limpa:
                return col
    return None
# SUGESTÃO FUZZY
def sugerir_ncm_fuzzy(descricao_prod, df_ncm, top_k=3):
    descricao_norm = normalizar_texto(descricao_prod)
    resultados = process.extract(
        descricao_norm,
        df_ncm['descricao_norm'],
        scorer=fuzz.token_set_ratio,
        limit=top_k
    )
    sugestoes = []
    for desc, score, idx in resultados:
        linha = df_ncm.iloc[idx]
        sugestoes.append({
            'NCM': linha['NCM'],
            'Descricao': linha['descricao_ncm'],
            'score': int(score)
        })
    return sugestoes
# SUGESTÃO IA (EMBEDDINGS)
def sugerir_ncm_ia(descricao_prod, df_ncm, embeddings, top_k=3):
    emb_prod = model.encode([descricao_prod])[0]
    similaridades = cosine_similarity(
        [emb_prod],
        embeddings
    )[0]
    top_indices = similaridades.argsort()[-top_k:][::-1]
    sugestoes = []
    for idx in top_indices:
        linha = df_ncm.iloc[idx]
        score = similaridades[idx] * 100
        sugestoes.append({
            'NCM': linha['NCM'],
            'Descricao': linha['descricao_ncm'],
            'score': int(score)
        })
    return sugestoes
# COMBINAÇÃO INTELIGENTE
def combinar_sugestoes(fuzzy, ia):
    sugestoes = []
    for i in range(min(len(fuzzy), len(ia))):
        f = fuzzy[i]
        i_a = ia[i]
        score_final = int((f['score'] * 0.4) + (i_a['score'] * 0.6))
        sugestoes.append({
            'NCM': i_a['NCM'],
            'Descricao': i_a['Descricao'],
            'score': score_final
        })
    return sugestoes
# CARREGAR BASE NCM (COM CACHE)
def carregar_base_ncm(caminho_ncm):
    global DF_NCM_CACHE, EMBEDDINGS_CACHE
    if DF_NCM_CACHE is not None and EMBEDDINGS_CACHE is not None:
        return DF_NCM_CACHE, EMBEDDINGS_CACHE
    df_ncm = pd.read_excel(caminho_ncm, dtype=str, header=0)
    df_ncm.columns = df_ncm.columns.str.strip()
    col_ncm = encontrar_coluna(df_ncm.columns, ['NCM', 'COD'])
    col_desc = encontrar_coluna(df_ncm.columns, ['DESCR'])
    if not col_ncm or not col_desc:
        raise Exception(f'Colunas da tabela NCM não encontradas: {df_ncm.columns.tolist()}')
    df_ncm = df_ncm.rename(columns={
        col_ncm: 'NCM',
        col_desc: 'descricao_ncm'
    })
    df_ncm['NCM'] = df_ncm['NCM'].apply(limpar_ncm)
    df_ncm['descricao_ncm'] = df_ncm['descricao_ncm'].fillna('')
    df_ncm = df_ncm[df_ncm['NCM'].str.len() == 8]
    df_ncm['descricao_norm'] = df_ncm['descricao_ncm'].apply(normalizar_texto)
    embeddings = np.vstack(model.encode(df_ncm['descricao_ncm'].tolist()))
    DF_NCM_CACHE = df_ncm
    EMBEDDINGS_CACHE = embeddings
    return df_ncm, embeddings
# FUNÇÃO PRINCIPAL
def validar_planilha(caminho_cliente, caminho_ncm):
    df_cliente = pd.read_excel(caminho_cliente, dtype=str)
    df_cliente.columns = df_cliente.columns.str.strip()
    col_ncm_cliente = encontrar_coluna(df_cliente.columns, ['NCM'])
    col_desc_cliente = encontrar_coluna(df_cliente.columns, ['DESCR'])
    if not col_ncm_cliente or not col_desc_cliente:
        raise Exception(f'Colunas do cliente não encontradas: {df_cliente.columns.tolist()}')
    df_cliente = df_cliente.rename(columns={
        col_ncm_cliente: 'NCM',
        col_desc_cliente: 'Descricao'
    })
    df_cliente['NCM'] = df_cliente['NCM'].apply(limpar_ncm)
    df_cliente['Descricao'] = df_cliente['Descricao'].fillna('')
    df_ncm, embeddings = carregar_base_ncm(caminho_ncm)
    mapa_ncm = dict(zip(df_ncm['NCM'], df_ncm['descricao_ncm']))
    resultados = []
    for _, row in df_cliente.iterrows():
        descricao_prod = str(row.get('Descricao', '')).upper()
        ncm = row.get('NCM')
        descricao_oficial = mapa_ncm.get(ncm)
        fuzzy = sugerir_ncm_fuzzy(descricao_prod, df_ncm)
        ia = sugerir_ncm_ia(descricao_prod, df_ncm, embeddings)
        sugestoes = combinar_sugestoes(fuzzy, ia)
        if not descricao_oficial:
            resultados.append({
                'produto': descricao_prod,
                'ncm_informado': ncm,
                'status': 'NCM INVÁLIDO',
                'similaridade': 0,
                'descricao_ncm': '',
                'sugestoes': sugestoes
            })
            continue
        similaridade = fuzz.token_set_ratio(
            normalizar_texto(descricao_prod),
            normalizar_texto(descricao_oficial)
        )
        status = 'OK' if similaridade >= 70 else 'INCOMPATÍVEL'
        resultados.append({
            'produto': descricao_prod,
            'ncm_informado': ncm,
            'descricao_ncm': descricao_oficial,
            'similaridade': int(similaridade),
            'status': status,
            'sugestoes': [] if status == 'OK' else sugestoes
        })
    return resultados
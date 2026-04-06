import os
import requests
import tempfile

WHATSAPP_VERIFY_TOKEN = os.environ.get('WHATSAPP_VERIFY_TOKEN')  # sem fallback em produção
WHATSAPP_TOKEN = os.environ.get('WHATSAPP_TOKEN')
WHATSAPP_PHONE_ID = os.environ.get('WHATSAPP_PHONE_ID')
WHATSAPP_GRAPH_VERSION = os.environ.get('WHATSAPP_GRAPH_VERSION', 'v22.0')

BASE_URL = f"https://graph.facebook.com/{WHATSAPP_GRAPH_VERSION}"
WHATSAPP_API_URL = f"{BASE_URL}/{WHATSAPP_PHONE_ID}/messages"

if WHATSAPP_TOKEN and WHATSAPP_PHONE_ID:
    WHATSAPP_API_URL = f"{BASE_URL}/{WHATSAPP_PHONE_ID}/messages"
else:
    WHATSAPP_API_URL = None
    print("⚠️ WhatsApp não configurado (variáveis ausentes)")
HEADERS_JSON = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json",}
HEADERS_AUTH = {"Authorization": f"Bearer {WHATSAPP_TOKEN}",}

def _post(url, payload=None, files=None, headers=None):
    try:
        if files:
            response = requests.post(url, headers=headers, files=files)
        else:
            response = requests.post(url, headers=headers, json=payload)
        if response.status_code not in (200, 201):
            print("Erro WhatsApp:", response.status_code, response.text)
        return response.json()
    except Exception as e:
        print("Erro requisição WhatsApp:", str(e))
        return {"error": str(e)}

def baixar_boleto(link_boleto):
    try:
        r = requests.get(link_boleto, timeout=30)
        if r.status_code == 200:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
            tmp.write(r.content)
            tmp.close()
            return tmp.name
    except Exception as e:
        print("Erro ao baixar boleto:", e)
    return None

def enviar_cobranca(numero_destino, data_venc, nome_empresa, link_pix):
    payload = {
        "messaging_product": "whatsapp",
        "to": numero_destino,
        "type": "template",
        "template": {
            "name": "env_mens",
            "language": {"code": "pt_BR"},
            "components": [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": data_venc},
                        {"type": "text", "text": nome_empresa},
                        {"type": "text", "text": link_pix},
                    ],
                }
            ],
        },
    }
    return _post(WHATSAPP_API_URL, payload, headers=HEADERS_JSON)

def confirmar_envio(numero_destino, data_venc, nome_empresa):
    payload = {
        "messaging_product": "whatsapp",
        "to": numero_destino,
        "type": "template",
        "template": {
            "name": "confirm_env",
            "language": {"code": "pt_BR"},
            "components": [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": data_venc},
                        {"type": "text", "text": nome_empresa},
                    ],
                }
            ],
        },
    }
    return _post(WHATSAPP_API_URL, payload, headers=HEADERS_JSON)

def enviar_boleto(numero_destino, link_pdf_publico):
    payload = {
        "messaging_product": "whatsapp",
        "to": numero_destino,
        "type": "document",
        "document": {
            "link": link_pdf_publico,
            "filename": "boleto.pdf",
            "caption": "Segue seu boleto"
        }
    }
    return _post(WHATSAPP_API_URL, payload, headers=HEADERS_JSON)

def upload_midia(caminho_arquivo):
    url = f"{BASE_URL}/{WHATSAPP_PHONE_ID}/media"
    try:
        with open(caminho_arquivo, 'rb') as f:
            files = {
                'file': f,
                'messaging_product': (None, 'whatsapp')
            }
            response = requests.post(url, headers=HEADERS_AUTH, files=files)
        if response.status_code not in (200, 201):
            print("Erro upload mídia:", response.text)
        return response.json().get('id')
    except Exception as e:
        print("Erro upload mídia:", e)
        return None

def enviar_documento(numero, media_id, nome_arquivo):
    payload = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "document",
        "document": {
            "id": media_id,
            "filename": nome_arquivo
        }
    }
    return _post(WHATSAPP_API_URL, payload, headers=HEADERS_JSON)

def obter_url_midia(media_id):
    url = f"{BASE_URL}/{media_id}"
    try:
        response = requests.get(url, headers=HEADERS_AUTH)
        if response.status_code == 200:
            return response.json().get("url")
        else:
            print("Erro obter URL mídia:", response.text)
    except Exception as e:
        print("Erro obter URL mídia:", e)
    return None

def baixar_midia(media_url, nome_arquivo):
    try:
        r = requests.get(media_url, headers=HEADERS_AUTH, timeout=60)
        if r.status_code == 200:
            with open(nome_arquivo, 'wb') as f:
                f.write(r.content)
            return True
        else:
            print("Erro download mídia:", r.text)
    except Exception as e:
        print("Erro download mídia:", e)
    return False

def iniciar_conversa(numero, nome, assunto):
    payload = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "template",
        "template": {
            "name": "primeiro_contato",
            "language": {"code": "pt_BR"},
            "components": [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": nome},
                        {"type": "text", "text": assunto},
                    ],
                }
            ],
        },
    }
    return _post(WHATSAPP_API_URL, payload, headers=HEADERS_JSON)
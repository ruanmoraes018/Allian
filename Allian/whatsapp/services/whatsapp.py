import requests
from django.conf import settings
from django.core.files.base import ContentFile
import mimetypes
import os
import re

BASE_URL = f"https://graph.facebook.com/{settings.WHATSAPP_GRAPH_VERSION}/{settings.WHATSAPP_PHONE_ID}"
HEADERS = {"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}", "Content-Type": "application/json"}
VERIFY_TOKEN = settings.WHATSAPP_VERIFY_TOKEN

def enviar_texto(numero, mensagem):
    url = f"{BASE_URL}/messages"
    data = {"messaging_product": "whatsapp", "to": numero, "type": "text", "text": {"body": mensagem}}
    r = requests.post(url, headers=HEADERS, json=data)
    return r.json()

def upload_midia(caminho):
    url = f"{BASE_URL}/media"
    headers = {"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}"}
    mime_type, _ = mimetypes.guess_type(caminho)
    if not mime_type:
        mime_type = "application/octet-stream"
    with open(caminho, 'rb') as f:
        files = {'file': (os.path.basename(caminho), f, mime_type), 'messaging_product': (None, 'whatsapp')}
        r = requests.post(url, headers=headers, files=files)
    print("STATUS:", r.status_code)
    print("RESPONSE:", r.text)
    data = r.json()
    if 'id' not in data:
        raise Exception(f"Erro upload mídia: {data}")
    return data['id']

def enviar_midia(numero, media_id, tipo, nome=None):
    url = f"{BASE_URL}/messages"
    payload = {"messaging_product": "whatsapp", "to": numero, "type": tipo, tipo: {"id": media_id}}
    if nome and tipo == "document":
        payload[tipo]["filename"] = nome
    r = requests.post(url, headers=HEADERS, json=payload)
    print("ENVIO STATUS:", r.status_code)
    print("ENVIO RESPONSE:", r.text)
    return r.json()

def baixar_midia(media_id):
    url = f"https://graph.facebook.com/{settings.WHATSAPP_GRAPH_VERSION}/{media_id}"
    headers = {"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}"}
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    j = r.json()
    media_url = j.get("url")
    if not media_url:
        raise Exception(f"Sem 'url' no retorno do media_id {media_id}: {j}")
    arquivo = requests.get(media_url, headers=headers, timeout=60)
    arquivo.raise_for_status()
    content_type = (arquivo.headers.get("Content-Type") or "").split(";")[0].strip().lower()
    content_disp = arquivo.headers.get("Content-Disposition") or ""
    filename = None
    m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', content_disp, re.IGNORECASE)
    if m:
        filename = m.group(1).strip()
    if not filename:
        ext = mimetypes.guess_extension(content_type) if content_type else None
        if content_type == "video/mp4":
            ext = ".mp4"
        elif content_type == "image/jpeg":
            ext = ".jpg"
        elif content_type == "image/png":
            ext = ".png"
        elif content_type == "application/pdf":
            ext = ".pdf"
        elif content_type == "audio/ogg":
            ext = ".ogg"
        elif content_type == "audio/mpeg":
            ext = ".mp3"
        if not ext:
            ext = ".bin"
        filename = f"media_{media_id}{ext}"
    return ContentFile(arquivo.content, name=filename)

def get_profile_picture(wa_id):
    url = f"{BASE_URL}/contacts"
    headers = {"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "contacts": [wa_id], "fields": ["profile_picture_url"]}
    r = requests.post(url, headers=headers, json=payload)
    print("PROFILE STATUS:", r.status_code)
    print("PROFILE RESPONSE:", r.text)
    data = r.json()
    if "contacts" in data and len(data["contacts"]) > 0:
        return data["contacts"][0].get("profile_picture_url")
    return None
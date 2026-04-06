import requests
from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from empresas.models import Empresa  # Altere para o nome real do seu app

class Command(BaseCommand):
    help = 'Verifica se as empresas estão com mensalidade em atraso'

    def handle(self, *args, **kwargs):
        empresas = Empresa.objects.exclude(url_carteira__isnull=True).exclude(url_carteira__exact='')

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

        for empresa in empresas:
            try:
                response = requests.get(empresa.url_carteira, headers=headers, timeout=10)
                response.encoding = response.apparent_encoding
                soup = BeautifulSoup(response.text, 'html.parser')
                texto = soup.get_text().lower()

                if "em atraso" in texto:
                    empresa.mensalidade_atrasada = "Atrasado"
                else:
                    empresa.mensalidade_atrasada = "Ok"

                empresa.save()
                self.stdout.write(self.style.SUCCESS(f'Empresa {empresa.id} verificada.'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Erro ao verificar empresa {empresa.id}: {e}'))
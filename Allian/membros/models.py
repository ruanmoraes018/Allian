from django.db import models
from django.contrib.auth import get_user_model
from empresas.models import Empresa
import unicodedata
from datetime import datetime

def remove_accents(input_str):
    nfkd_form = unicodedata.normalize('NFKD', input_str)
    return ''.join([c for c in nfkd_form if not unicodedata.combining(c)])

class Membro(models.Model):
    empresa_cliente = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='membros')
    nome = models.CharField(max_length=100)
    nome_normalizado = models.CharField(max_length=255, editable=False)
    data_aniversario = models.CharField(max_length=10, null=True)
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    tel = models.CharField(max_length=15)

    status = (
        ('Ativo', 'ATIVO'),
        ('Inativo', 'SUSPENSO'),
    )
    situacao = models.CharField(
        max_length=15,
        verbose_name="Situação",
        choices=status,
    )

    def __str__(self):
        return self.nome

    def save(self, *args, **kwargs):
        self.nome_normalizado = remove_accents(self.nome).lower()
        # Converta a data para o formato DD/MM/YYYY antes de salvar
        try:
            if self.data_aniversario:
                date_obj = datetime.strptime(self.data_aniversario, '%Y-%m-%d')
                self.data_aniversario = date_obj.strftime('%d/%m/%Y')
            else:
                self.data_aniversario = '-'
        except ValueError:
            pass  # Se a data já estiver no formato DD/MM/YYYY, não faça nada
        super(Membro, self).save(*args, **kwargs)

    class Meta:
        verbose_name_plural = "Membros"



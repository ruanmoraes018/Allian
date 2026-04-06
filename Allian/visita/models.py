from django.db import models
from django.contrib.auth import get_user_model
from empresas.models import Empresa
from tarefas.models import Colaborador
import unicodedata

def remove_accents(input_str):
    nfkd_form = unicodedata.normalize('NFKD', input_str)
    return ''.join([c for c in nfkd_form if not unicodedata.combining(c)])

class Visita(models.Model):
    emp = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='visitas')
    servico = models.CharField(max_length=150)
    colaboradores = models.ManyToManyField(Colaborador)
    dt_visita = models.CharField(max_length=20, null=True)
    px_visita = models.CharField(max_length=20, null=True)
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    status = (
        ('Pendente', 'Pendente'),
        ('Realizada', 'Realizada'),
    )

    sit = models.CharField(
        max_length=15,
        verbose_name="Situação",
        choices=status,
    )
    def __str__(self):
        return f'{self.emp} - {self.dt_visita}'

    def save(self, *args, **kwargs):
        self.servico = self.servico.upper()
        super(Visita, self).save(*args, **kwargs)
    class Meta:
        verbose_name_plural = "Visitas"


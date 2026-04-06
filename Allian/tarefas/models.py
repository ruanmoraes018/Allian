from django.db import models
from django.contrib.auth import get_user_model
from empresas.models import Empresa

class Colaborador(models.Model):
    nome_colaborador = models.CharField(max_length=100)
    STATUS = (
        ('Ativo', 'Ativo'),
        ('Inativo', 'Inativo'),
    )
    situacao = models.CharField(
        max_length=9,
        verbose_name='Situação',
        choices=STATUS,
    )
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)

    def save(self, *args, **kwargs):
        self.nome_colaborador = self.nome_colaborador.upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome_colaborador
    class Meta:
        verbose_name_plural = "Colaboradores"

class Tarefa(models.Model):
    STATUS = (
        ('Pendente', 'Pendente'),
        ('Resolvida', 'Resolvida'),
    )

    atividade = models.TextField(default='')
    data_realizacao = models.DateTimeField()
    data_agendamento = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    nome_emp_cli = models.ForeignKey(Empresa, on_delete=models.CASCADE)
    colaboradores = models.ManyToManyField(Colaborador)
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    finalizada = models.CharField(
        max_length=9,
        choices=STATUS,
    )

    def save(self, *args, **kwargs):
        self.atividade = self.atividade.upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.atividade

    class Meta:
        verbose_name_plural = "Tarefas"

from django.db import models
from membros.models import Membro
from django.contrib.auth import get_user_model

class OrdemServico(models.Model):
    responsavel = (
        ('RUAN', 'RUAN'),
    )
    status = (
        ('Aberta', 'ABERTA'),
        ('Finalizada', 'FINALIZADA'),
        ('Cancelada', 'CANCELADA'),
    )
    protocolo = models.CharField(max_length=20, verbose_name="Protocolo")
    serial = models.CharField(max_length=20, verbose_name="Núm. Série")
    data_emissao = models.CharField(max_length=10, verbose_name="Data de Emissão")
    data_entrega = models.CharField(max_length=18, verbose_name="Data de Entrega")
    cliente = models.ForeignKey(Membro, on_delete=models.CASCADE, related_name='membros')
    descricao = models.CharField(max_length=100, verbose_name="Descrição")
    defeito = models.CharField(max_length=100, verbose_name="Defeito Apresentado")
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    colaborador = models.CharField(
        max_length=30,
        verbose_name="Colaborador",
        choices=responsavel,
    )
    solucao = models.CharField(max_length=100, verbose_name="Ação Realizada")
    valores = models.JSONField(default=list)
    vl_tot = models.CharField(max_length=1000, blank=True, null=True)
    situacao = models.CharField(
        max_length=15,
        verbose_name="Situação",
        choices=status,
    )
    obs = models.TextField(default="", blank=True)

    def save(self, *args, **kwargs):
        self.obs = self.obs.upper()
        self.descricao = self.descricao.upper()
        self.defeito = self.defeito.upper()
        self.solucao = self.solucao.upper()
        self.vl_tot = sum(float(item.get('valor', '0').replace(',', 'X').replace('.', ',').replace('X', '.')) for item in self.valores)
        # Formata o valor total com 2 casas decimais e substitui o ponto por vírgula
        self.vl_tot = f"{self.vl_tot:.2f}".replace('.', ',')
        super().save(*args, **kwargs)

    def __str__(self):
        return self.serial

    class Meta:
        verbose_name_plural = "Ordens de Serviços"
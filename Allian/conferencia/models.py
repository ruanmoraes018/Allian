# app/models.py
from django.db import models

class Conferencia(models.Model):
    descricao = models.CharField(max_length=100, verbose_name='Descrição')
    situacao = models.CharField(max_length=10, choices=[('Aberta', 'Aberta'), ('Finalizada', 'Finalizada')], default='Aberta')
    criado_em = models.DateTimeField(auto_now_add=True)
    finalizado_em = models.DateTimeField(auto_now=True)
    observacao = models.CharField(max_length=255, blank=True, default="")
    tot_cod = models.IntegerField(verbose_name='Total de Códigos', null=True, blank=True)
    tot_quant = models.IntegerField(verbose_name='Total de Quantidades', null=True, blank=True)
    lerCodExt = models.BooleanField(default=False, verbose_name="Leitura c/ Letra e Nº")
    lerCodNormal = models.BooleanField(default=False, verbose_name="Leitura de Cód. 13/14 dig.")

    def save(self, *args, **kwargs):
        self.descricao = self.descricao.upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Conferência #{self.id} - {self.descricao[:20]}"

    class Meta:
        verbose_name_plural = "Conferências"

class ItemConferencia(models.Model):
    conferencia = models.ForeignKey(Conferencia, on_delete=models.CASCADE, related_name="itens")
    codigo = models.CharField(max_length=100)
    quantidade = models.IntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["conferencia", "codigo"], name="uniq_conf_codigo")
        ]

    def __str__(self):
        return f"{self.codigo} = {self.quantidade}"

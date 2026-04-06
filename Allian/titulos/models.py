from django.db import models
from ordem_servicos.models import OrdemServico
from empresas.models import Empresa
from django.contrib.auth import get_user_model
from datetime import datetime, date
from decimal import Decimal, InvalidOperation

class Titulo(models.Model):
    empresa_tit = models.ForeignKey(Empresa, on_delete=models.CASCADE, null=True, blank=True)
    ordem_servico = models.ForeignKey(OrdemServico, on_delete=models.CASCADE, null=True, blank=True)
    nr_tit = models.CharField(max_length=20, blank=True, null=True)
    dt_emi = models.CharField(max_length=10)  # mantém por compatibilidade com o que já tem
    dt_emi_date = models.DateField(blank=True, null=True)  # NOVO campo
    dt_venc = models.DateField(blank=True, null=True)
    vl_parc = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    dt_pg = models.CharField(max_length=10, null=True, blank=True)
    obs = models.TextField(blank=True)
    situacao = models.CharField(max_length=10, choices=[('Aberta', 'Aberta'), ('Baixada', 'Baixada')])
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)

    def get_cliente(self):
        return self.empresa_tit if self.empresa_tit else self.ordem_servico.cliente.empresa

    def save(self, *args, **kwargs):
        # Uppercase seguro
        if self.obs:
            self.obs = self.obs.upper()

        # Normalizar vl_parc caso venha string (ex: "1.234,56" ou "1234,56")
        if isinstance(self.vl_parc, str):
            s = self.vl_parc.strip()
            s = s.replace('.', '').replace(',', '.')
            try:
                self.vl_parc = Decimal(s)
            except (InvalidOperation, ValueError):
                self.vl_parc = Decimal('0.00')

        # Tentar parsear dt_emi (string dd/mm/YYYY) para dt_emi_date
        if self.dt_emi:
            try:
                dt = datetime.strptime(self.dt_emi.strip(), '%d/%m/%Y').date()
                self.dt_emi_date = dt
            except (ValueError, TypeError):
                # Se não conseguir parsear, deixa dt_emi_date como None (ou tenta outros formatos se necessário)
                self.dt_emi_date = None

        super().save(*args, **kwargs)

    @property
    def atrasada(self):
        """True se aberto e dt_venc já passou."""
        if self.situacao != 'Aberta' or not self.dt_venc:
            return False
        return date.today() > self.dt_venc

    @property
    def dias_atraso(self):
        if self.situacao == 'Aberta' and self.dt_venc and date.today() > self.dt_venc:
            return (date.today() - self.dt_venc).days
        return 0

    def __str__(self):
        return f'{self.nr_tit} - {self.empresa_tit or self.ordem_servico}'

    class Meta:
        verbose_name_plural = "Títulos"
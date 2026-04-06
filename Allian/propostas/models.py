from django.db import models
from django.contrib.auth import get_user_model

# Create your models here.
class Proposta(models.Model):
    VERSAO = (
        ('GLOBO MANAGER', 'GLOBO MANAGER'),
        ('MANAGER WEB', 'MANAGER WEB'),
        ('NEX', 'NEX'),
        ('KYTE WEB', 'KYTE WEB'),
        ('SIGE LITE', 'SIGE LITE'),
    )

    STATUS = (
        ('Aberta', 'Aberta'),
        ('Confirmada', 'Confirmada'),
    )

    num_prop = models.CharField(max_length=20)
    empresa = models.CharField(max_length=100, default='ALLIAN SISTEMAS')
    desc_imp = models.CharField(max_length=200)
    sistema = models.CharField(max_length=50, choices=VERSAO)
    qtd_usu = models.CharField(max_length=50)
    vl_imp = models.CharField(max_length=20)
    qtd_fil = models.IntegerField()
    dsct_imp = models.CharField(max_length=20)
    vl_fin_imp = models.CharField(max_length=20)
    desc_ass = models.CharField(max_length=200)
    vl_ass = models.CharField(max_length=20)
    qtd_ass = models.IntegerField()
    dsct_ass = models.CharField(max_length=20)
    vl_fin_ass = models.CharField(max_length=20)
    cidade = models.CharField(max_length=100, default='CAPITÃO POÇO')
    data_prop = models.CharField(max_length=20)
    nome_emp = models.CharField(max_length=100)
    obs = models.TextField(blank=True, null=True)

    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)

    situacao_prop = models.CharField(
        max_length=10,
        choices=STATUS,
    )
    data_confirmacao = models.CharField(max_length=10, verbose_name="Data de Confirmação")

    def save(self, *args, **kwargs):
        self.num_prop = self.num_prop.upper()
        self.empresa = self.empresa.upper()
        self.desc_imp = self.desc_imp.upper()
        self.sistema = self.sistema.upper()
        self.qtd_usu = self.qtd_usu.upper()
        self.vl_imp = self.vl_imp.upper()
        self.dsct_imp = self.dsct_imp.upper()
        self.vl_fin_imp = self.vl_fin_imp.upper()
        self.desc_ass = self.desc_ass.upper()
        self.vl_ass = self.vl_ass.upper()
        self.dsct_ass = self.dsct_ass.upper()
        self.vl_fin_ass = self.vl_fin_ass.upper()
        self.cidade = self.cidade.upper()
        self.data_prop = self.data_prop.upper()
        self.nome_emp = self.nome_emp.upper()

        super(Proposta, self).save(*args, **kwargs)

    def __str__(self):
        return f"Proposta Nº {self.num_prop} - {self.nome_emp}"

    class Meta:
        verbose_name_plural = "Propostas"


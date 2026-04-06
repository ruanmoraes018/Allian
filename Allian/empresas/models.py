from django.db import models
from django.contrib.auth import get_user_model
import unicodedata
from PIL import Image
from io import BytesIO
from django.core.files.base import ContentFile
import re
from django.utils.text import slugify

def remove_accents(input_str):
    nfkd_form = unicodedata.normalize('NFKD', input_str)
    return ''.join([c for c in nfkd_form if not unicodedata.combining(c)])

class Empresa(models.Model):
    VERSAO = (
        ('GLOBO MANAGER', 'GLOBO MANAGER'),
        ('MANAGER WEB', 'MANAGER WEB')
    )
    ESTADO = (
        ('SOLTEIRO(A)', 'SOLTEIRO(A)'),
        ('CASADO(A)', 'CASADO(A)'),
        ('SEPARADO(A)', 'SEPARADO(A)'),
        ('DIVORCIADO(A)', 'DIVORCIADO(A)'),
        ('VIÚVO(A)', 'VIÚVO(A)'),
    )
    DIAS = (
        ('', ''),
        ('05', '05'),
        ('10', '10'),
        ('15', '15'),
        ('20', '20'),
        ('25', '25'),
        ('30', '30'),
    )
    status = (
        ('Ativo', 'ATIVO'),
        ('Suspenso', 'SUSPENSO'),
        ('Cancelado', 'CANCELADO'),
        ('Rillsoft', 'Rillsoft'),
    )
    situacao = models.CharField(
        max_length=15,
        verbose_name="Situação",
        choices=status,
    )
    formas = (
        ('Boleto', 'Boleto'),
        ('Pix', 'Pix'),
    )
    tipo_mensalidade = models.CharField(
        max_length=15,
        verbose_name="Tipo de Mensalidade",
        choices=formas,
        default='Pix'
    )
    pessoa = models.CharField(
        max_length=10,
        verbose_name="Pessoa",
        choices=[
            ('Física', 'Física'),
            ('Jurídica', 'Jurídica')
        ]
    )
    latitude = models.FloatField(null=True, blank=True, default=0.0)
    longitude = models.FloatField(null=True, blank=True, default=0.0)
    logo = models.ImageField(upload_to='logo_empresas/', null=True, blank=True, default='media/logo_empresas/default_logo.png')
    id_sistema = models.CharField(max_length=50, default="S/ID")

    id_aux = models.IntegerField(verbose_name="ID Sacweb", default=0)
    num_contrato = models.CharField(verbose_name="Nº Contrato", default=0, max_length=50)
    cnpj = models.CharField(max_length=25)
    inscricao_estadual = models.CharField(max_length=20)
    razao_social = models.CharField(max_length=100)
    endereco = models.CharField(max_length=100)
    cep = models.CharField(max_length=10)
    numero = models.CharField(max_length=10)
    bairro = models.CharField(max_length=20)
    cidade = models.CharField(max_length=30)
    estado = models.CharField(max_length=2)
    fone = models.CharField(max_length=15)
    email = models.EmailField(max_length=40)
    email_cont = models.EmailField(max_length=40, null=True, blank=True)
    nome = models.CharField(max_length=100)

    nome_normalizado = models.CharField(max_length=255, editable=False)

    valor_instalacao = models.CharField(max_length=8)
    valor_assessoria = models.CharField(max_length=8)
    quant_usuarios = models.CharField(max_length=10)
    qtd_fil = models.CharField(max_length=10, blank=True, null=True)
    sistema = models.CharField(max_length=13, choices=VERSAO,)
    dia_vencimento = models.CharField(max_length=2, choices=DIAS,)

    cnae_cod = models.CharField(max_length=50, blank=True)
    cnae_desc = models.CharField(max_length=150, blank=True)

    administrador = models.CharField(max_length=100)
    cpf = models.CharField(max_length=15)
    orgao_emissor = models.CharField(max_length=30)
    data_nascimento = models.CharField(max_length=20)
    estado_civil = models.CharField(max_length=15, choices=ESTADO,)
    endereco_administrador = models.CharField(max_length=100)
    cep_administrador = models.CharField(max_length=10)
    numero_administrador = models.CharField(max_length=10)
    bairro_administrador = models.CharField(max_length=20)
    cidade_administrador = models.CharField(max_length=30)
    estado_administrador = models.CharField(max_length=2)
    contato_administrador = models.CharField(max_length=15)
    email_administrador = models.EmailField(max_length=40)
    data_certificado = models.CharField(max_length=10, verbose_name="Vencimento do Certificado", default="-")
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    enviar = (
        ('Não', 'Não'),
        ('Sim', 'Sim'),
    )
    envio_xml = models.CharField(
        max_length=3,
        verbose_name="Enviar XML?",
        choices=enviar,
    )

    envio_mensalidade = models.CharField(
        max_length=3,
        verbose_name="Enviar Mensalidade?",
        choices=enviar,
        default="Não"
    )

    princ = (
        ('Não', 'Não'),
        ('Sim', 'Sim'),
    )
    principal = models.CharField(
        max_length=3,
        verbose_name="Principal?",
        choices=princ,
        default='Sim'
    )
    reajuste = models.CharField(
        max_length=3,
        verbose_name="Reajuste?",
        choices=princ,
        default="Não"
    )

    seg = (
        ('Supermercados', 'Supermercados'),
        ('Açougues', 'Açougues'),
        ('Vestuários', 'Vestuários'),
        ('Armarinhos', 'Armarinhos'),
        ('Bijuterias', 'Bijuterias'),
        ('Auto Peças', 'Auto Peças'),
        ('Moto Peças', 'Moto Peças'),
        ('Mat. Construção', 'Mat. Construção'),
        ('Panificadoras', 'Panificadoras'),
        ('Agronegócio', 'Agronegócio'),
        ('Informática', 'Informática'),
        ('Art. Aniversário', 'Art. Aniversário'),
        ('Som e Iluminação', 'Som e Iluminação'),
        ('Calçados/Acessórios', 'Calçados/Acessórios'),
        ('Restaurantes', 'Restaurantes'),
        ('Refrigeração', 'Refrigeração'),
        ('Outros', 'Outros'),
    )
    ramo = models.CharField(
        max_length=30,
        verbose_name="Segmento",
        choices=seg,
        default=''
    )

    tel_mens = models.CharField(max_length=20, default='')
    tel_mens_form = models.CharField(max_length=20, blank=True)

    data_doc = models.CharField(max_length=20, blank=True, null=True)
    motivo1 = models.CharField(max_length=150, blank=True, null=True)
    motivo2 = models.CharField(max_length=50, blank=True, null=True, default="")

    url_pdf = models.URLField(max_length=200, blank=True, null=True)
    url_carteira = models.URLField(max_length=200, blank=True, null=True)
    url_boleto_atual = models.URLField(max_length=255, blank=True, null=True)
    url_boleto_px_mes = models.URLField(max_length=255, blank=True, null=True)

    mes_atual = models.IntegerField(default=0)  # contador de 1 a 12
    data_ultima_att = models.DateField(null=True, blank=True)

    mensalidade_atrasada = models.CharField(max_length=20, blank=True, null=True, default="Em dia")

    dias_atrasado = models.IntegerField(blank=True, null=True, default=0)

    def save(self, *args, **kwargs):
        self.id_sistema = self.id_sistema.upper()
        self.inscricao_estadual = self.inscricao_estadual.upper()
        self.razao_social = self.razao_social.upper()
        self.endereco = self.endereco.upper()
        self.cep = self.cep.upper()
        self.numero = self.numero.upper()
        self.bairro = self.bairro.upper()
        self.cidade = self.cidade.upper()
        self.estado = self.estado.upper()
        self.fone = self.fone.upper()
        self.email = self.email.lower()
        self.nome = self.nome.upper()
        self.valor_instalacao = self.valor_instalacao.upper()
        self.valor_assessoria = self.valor_assessoria.upper()
        self.cnae_desc = self.cnae_desc.upper()
        self.administrador = self.administrador.upper()
        self.cpf = self.cpf.upper()
        self.orgao_emissor = self.orgao_emissor.upper()
        self.data_nascimento = self.data_nascimento.upper()
        self.endereco_administrador = self.endereco_administrador.upper()
        self.cep_administrador = self.cep_administrador.upper()
        self.numero_administrador = self.numero_administrador.upper()
        self.bairro_administrador = self.bairro_administrador.upper()
        self.cidade_administrador = self.cidade_administrador.upper()
        self.estado_administrador = self.estado_administrador.upper()
        self.contato_administrador = self.contato_administrador.upper()
        self.email_administrador = self.email_administrador.lower()
        self.data_certificado = self.data_certificado.upper()

        cnpj_formatado = re.sub('[./-]', '', self.cnpj)

        self.url_carteira = f"https://rillsoft.app/acessar?cnpjcpf={cnpj_formatado}&acesso=0000"

        self.url_boleto_atual = f"https://rillsoft.app/sacweb/controller/rotinacobrancabancaria.php?op=gerarboleto&codtit=000000{self.num_contrato}-{self.mes_atual}/12&codcli={self.id_aux}"

        px_mes = self.mes_atual + 1
        if self.mes_atual == 12:
            px_mes = 1

        self.url_boleto_px_mes = f"https://rillsoft.app/sacweb/controller/rotinacobrancabancaria.php?op=gerarboleto&codtit=000000{self.num_contrato}-{px_mes}/12&codcli={self.id_aux}"

        self.nome_normalizado = remove_accents(self.nome).lower()
        numeros = re.sub(r'\D', '', self.tel_mens)

        # Adiciona o código do país '55' se ainda não estiver presente
        if not numeros.startswith('55'):
            numeros = '55' + numeros

        self.tel_mens_form = numeros

        if self.logo and self.logo.name != 'media/logo_empresas/default_logo.png':

            # Abrir a imagem
            img = Image.open(self.logo)

            # Tamanho máximo
            max_size = (300, 300)
            img.thumbnail(max_size)

            # Normaliza o nome da empresa
            nome_empresa = slugify(self.nome)
            id_sistema = slugify(self.id_sistema)

            # Monta o nome do arquivo
            nome_arquivo = f"{id_sistema} - {nome_empresa}.png"

            # Salva em memória
            img_io = BytesIO()
            img.save(img_io, format='PNG')

            img_content = ContentFile(
                img_io.getvalue(),
                name=nome_arquivo
            )

            # Atribui ao campo logo
            self.logo.save(nome_arquivo, img_content, save=False)


        super(Empresa, self).save(*args, **kwargs)

    def __str__(self):
        return f"{self.id_sistema} - {self.nome}"

    class Meta:
        verbose_name_plural = "Empresas"
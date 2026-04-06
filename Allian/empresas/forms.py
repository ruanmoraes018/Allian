from django import forms
from datetime import datetime
from .models import Empresa

class DatePickerWidget(forms.DateInput):
    def __init__(self, *args, **kwargs):
        super(DatePickerWidget, self).__init__(*args, **kwargs)
        self.format = '%d/%m/%y'  # Define o formato de data desejado

    def format_value(self, value):
        if isinstance(value, datetime):
            return value.strftime(self.format)
        return value

class EmpresaForm(forms.ModelForm):
    situacao = forms.ChoiceField(
        label='Situação',
        choices = (
            ('Ativo', 'Ativo'),
            ('Suspenso', 'Susp.'),
            ('Cancelado', 'Canc.'),
            ('Rillsoft', 'Rillsoft'),
        ),
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'})
    )
    tipo_mensalidade = forms.ChoiceField(
        label='Tp. Mensal.',
        choices = (
            ('Boleto', 'Boleto'),
            ('Pix', 'Pix'),
        ),
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'})
    )
    pessoa = forms.ChoiceField(label="Pessoa", choices=[('Física', 'Física'), ('Jurídica', 'Jurídica')],
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'}))
    cnpj = forms.CharField(label='CPF',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    envio_mensalidade = forms.ChoiceField(
        label='Env. Mens.',
        choices = (
            ('Sim', 'Sim'),
            ('Não', 'Não'),
        ),
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'})
    )
    id_sistema = forms.CharField(label='ID Sistema', required=False,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    nome = forms.CharField(label='Fantasia',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    bairro = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    data_certificado = forms.CharField(label='Venc. Certif.', required=False,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    inscricao_estadual = forms.CharField(label='Inscrição Estadual',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    razao_social = forms.CharField(label='Razão Social',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    endereco = forms.CharField(label='Endereço',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    cidade = forms.CharField(label='Cidade',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    cep = forms.CharField(label='CEP',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    estado = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    fone = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    numero = forms.CharField(label='Nº',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    email = forms.CharField(label='E-mail',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle text-lowercase'}))
    email_cont = forms.CharField(label='E-mail Contabilidade', required=False,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle text-lowercase'}))
    valor_instalacao = forms.CharField(label='Instalação',
                    widget=forms.TextInput(attrs={'placeholder': '0,00', 'style': 'color: #2E8B57; font-weight: bold;', 'class': 'form-control form-control-sm border-dark-subtle'}))
    valor_assessoria = forms.CharField(label='Assessoria',
                    widget=forms.TextInput(attrs={'placeholder': '0,00', 'style': 'color: #2E8B57; font-weight: bold;', 'class': 'form-control form-control-sm border-dark-subtle'}))
    quant_usuarios = forms.IntegerField(label='Nº Usu.',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    qtd_fil = forms.CharField(label='Qtde. Filiais', required=False,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    sistema = forms.ChoiceField(
        choices=(
            ('', ''),
            ('GLOBO MANAGER', 'GLOBO MANAGER'),
            ('MANAGER WEB', 'MANAGER WEB')
        ),
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'}), required=False)
    envio_xml = forms.ChoiceField(
        label='Env. XML',
        choices=(
            ('Não', 'Não'),
            ('Sim', 'Sim')
        ),
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'})
    )
    principal = forms.ChoiceField(
        label='Principal',
        choices=(
            ('Não', 'Não'),
            ('Sim', 'Sim')
        ),
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'})
    )
    dia_vencimento = forms.ChoiceField(
        label='Vencimento',
        choices=(
            ('', ''),
            ('05', '05'),
            ('10', '10'),
            ('15', '15'),
            ('20', '20'),
            ('25', '25'),
            ('30', '30'),
            # Repita as mesmas opções do modelo para consistência
        ),
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'})
    )

    administrador = forms.CharField(label='Administrador',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    cpf = forms.CharField(label='CPF', required=False,
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    orgao_emissor = forms.CharField(label='Órgão Emissor',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    data_nascimento = forms.CharField(label='Data de Nascimento',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    estado_civil = forms.ChoiceField(
        label='Estado Civil',
        choices=(
            ('', ''),
            ('SOLTEIRO(A)', 'SOLTEIRO(A)'),
            ('CASADO(A)', 'CASADO(A)'),
            ('SEPARADO(A)', 'SEPARADO(A)'),
            ('DIVORCIADO(A)', 'DIVORCIADO(A)'),
            ('VIÚVO(A)', 'VIÚVO(A)'),
        ),
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'})
    )
    endereco_administrador = forms.CharField(label='Endereço',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    cep_administrador = forms.CharField(label='CEP',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    numero_administrador = forms.CharField(label='Nº',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    bairro_administrador = forms.CharField(label='Bairro',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    cidade_administrador = forms.CharField(label='Cidade',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    estado_administrador = forms.CharField(label='Estado',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    contato_administrador = forms.CharField(label='Contato',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))
    email_administrador = forms.CharField(label='E-mail',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle text-lowercase'}))
    latitude = forms.FloatField(required=False)
    longitude = forms.FloatField(required=False)

    tel_mens = forms.CharField(label='Nº p/ Env. Mens.',
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle'}))

    ramo = forms.ChoiceField(
        label='Segmento',
        choices=(
            ('', ''),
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
        ),
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'})
    )

    mes_atual = forms.IntegerField(
        label='Nº Mens.',
        widget=forms.NumberInput(attrs={
            'class': 'form-control form-control-sm border-dark-subtle'
        })
    )

    id_aux = forms.IntegerField(
        label='ID Sacweb',
        widget=forms.NumberInput(attrs={
            'class': 'form-control form-control-sm border-dark-subtle'
        }),
        required=False
    )

    num_contrato = forms.CharField(
        label='Nº Contrato',
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-sm border-dark-subtle'
        }),
        required=False
    )

    def clean(self):
        cleaned_data = super().clean()

        # Aplicando a conversão para maiúsculas para cada campo
        cleaned_data['id_sistema'] = self.maiusculas(cleaned_data.get('id_sistema'))
        cleaned_data['nome'] = self.maiusculas(cleaned_data.get('nome'))
        cleaned_data['administrador'] = self.maiusculas(cleaned_data.get('administrador'))

        return cleaned_data

    def maiusculas(self, valor):
        if valor:
            return valor.upper()
        return valor

    class Meta:
        model = Empresa
        fields = (
            'id_sistema', 'principal', 'cnpj', 'situacao', 'inscricao_estadual', 'razao_social', 'nome', 'envio_xml', 'cep', 'endereco', 'numero', 'email_cont',
            'bairro', 'cidade', 'estado', 'fone', 'email', 'valor_instalacao', 'valor_assessoria', 'sistema', 'tipo_mensalidade', 'dia_vencimento', 'pessoa',
            'data_certificado', 'quant_usuarios', 'ramo', 'tel_mens', 'administrador', 'cpf', 'orgao_emissor', 'envio_mensalidade', 'mes_atual',
            'data_nascimento', 'estado_civil', 'cep_administrador', 'endereco_administrador', 'numero_administrador', 'id_aux', 'num_contrato',
            'bairro_administrador', 'cidade_administrador', 'estado_administrador', 'contato_administrador', 'email_administrador', 'logo', 'latitude', 'longitude'
        )

class DocumentoForm(forms.ModelForm):
    data_doc = forms.CharField(label='Data do Documento')
    motivo1 = forms.CharField(
        label='Motivo',
        widget=forms.Textarea(attrs={'rows': 2})
    )

    class Meta:
        model = Empresa
        fields = (
            'data_doc', 'motivo1'
        )

class DocMigracaoForm(forms.ModelForm):
    data_doc = forms.CharField(label='Data da Migração')
    qtd_fil = forms.CharField(label='Nº Filiais')
    quant_usuarios = forms.CharField(label='Nº Usuários')
    sistema = forms.ChoiceField(
        choices=(
            ('', ''),
            ('GLOBO MANAGER', 'GLOBO MANAGER'),
            ('MANAGER WEB', 'MANAGER WEB')
        )
    )

    class Meta:
        model = Empresa
        fields = (
            'data_doc', 'qtd_fil', 'quant_usuarios', 'sistema'
        )


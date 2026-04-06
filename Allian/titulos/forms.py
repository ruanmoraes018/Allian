from django import forms
from .models import Titulo
from empresas.models import Empresa
from ordem_servicos.models import OrdemServico  # Certifique-se de importar corretamente

class TituloEmpForm(forms.ModelForm):
    empresa_tit = forms.ModelChoiceField(
        label='Cliente (Empresa)',
        queryset=Empresa.objects.all(),
        required=False
    )
    nr_tit = forms.CharField(
        label='Nr. Título',
        required=False,
        widget=forms.TextInput(attrs={'disabled': 'disabled'})
    )
    dt_emi = forms.CharField(label='Data de Emissão')
    dt_venc = forms.DateField(
        label='Data de Vencimento',
        input_formats=['%d/%m/%Y'],  # formato aceito na entrada
        widget=forms.DateInput(
            format='%d/%m/%Y',
            attrs={'class': 'form-control', 'placeholder': 'dd/mm/yyyy'}
        )
    )
    vl_parc = forms.DecimalField(label='Valor', max_digits=10, decimal_places=2, widget=forms.TextInput(attrs={'placeholder': '0,00', 'style': 'background-color: #2E8B57; color: white; font-weight: bold;'}))
    dt_pg = forms.CharField(label='Data de Pagamento', required=False)
    obs = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)
    situacao = forms.ChoiceField(label="Situação", choices=[('Aberta', 'Aberta'), ('Baixada', 'Baixada')])

    class Meta:
        model = Titulo
        fields = ('empresa_tit', 'nr_tit', 'dt_emi', 'dt_venc', 'dt_pg', 'vl_parc', 'obs')
        widgets = {
            'dt_venc': forms.TextInput(attrs={
                'class': 'form-control form-control-sm border-dark-subtle',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Formatar os valores se o form está sendo carregado com uma instância
        if self.instance and self.instance.pk:
            if self.instance.dt_venc:
                self.initial['dt_venc'] = self.instance.dt_venc.strftime('%d/%m/%Y')

    def clean(self):
        cleaned_data = super().clean()
        empresa_tit = cleaned_data.get("empresa_tit")

        if not empresa_tit:
            raise forms.ValidationError("É necessário selecionar uma Empresa!")

        return cleaned_data

    def clean_nr_tit(self):
        """ Garante que o valor do campo não seja alterado no salvamento """
        if self.instance and self.instance.pk:
            return self.instance.nr_tit  # Retorna o valor original do banco
        return self.cleaned_data['nr_tit']

class TituloOSForm(forms.ModelForm):
    ordem_servico = forms.ModelChoiceField(
        label='Ordem de Serviço',
        queryset=OrdemServico.objects.all(),
        required=False
    )
    nr_tit = forms.CharField(label='Nr. Título', required=False)
    dt_emi = forms.CharField(label='Data de Emissão')
    dt_venc = forms.DateField(
        label='Data de Vencimento',
        input_formats=['%d/%m/%Y'],  # formato aceito na entrada
        widget=forms.DateInput(
            format='%d/%m/%Y',
            attrs={'class': 'form-control', 'placeholder': 'dd/mm/yyyy'}
        )
    )
    vl_parc = forms.CharField(label='Valor', widget=forms.TextInput(attrs={'placeholder': '0,00'}))
    dt_pg = forms.CharField(label='Data de Pagamento', required=False)
    obs = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)
    situacao = forms.ChoiceField(label="Situação", choices=[('Aberta', 'Aberta'), ('Baixada', 'Baixada')])

    class Meta:
        model = Titulo
        fields = ('ordem_servico', 'nr_tit', 'dt_emi', 'dt_venc', 'dt_pg', 'vl_parc', 'obs')
        widgets = {
            'dt_venc': forms.TextInput(attrs={
                'class': 'form-control form-control-sm border-dark-subtle',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Formatar os valores se o form está sendo carregado com uma instância
        if self.instance and self.instance.pk:
            if self.instance.dt_venc:
                self.initial['dt_venc'] = self.instance.dt_venc.strftime('%d/%m/%Y')

    def clean(self):
        cleaned_data = super().clean()
        ordem_servico = cleaned_data.get("ordem_servico")

        if not ordem_servico:
            raise forms.ValidationError("É necessário selecionar uma Ordem de Serviço!")

        return cleaned_data
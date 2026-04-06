from django import forms
from .models import Proposta

class PropostaForm(forms.ModelForm):
    num_prop = forms.CharField(label='Nº Proposta')
    empresa = forms.CharField(label='Empresa Responsável'
    )
    desc_imp = forms.CharField(label='Descrição da Implantação')
    sistema = forms.ChoiceField(
        label='Sistema',
        choices = (
            ('', ''),
            ('GLOBO MANAGER', 'GLOBO MANAGER'),
            ('MANAGER WEB', 'MANAGER WEB'),
            ('NEX', 'NEX'),
            ('KYTE WEB', 'KYTE WEB'),
            ('SIGE LITE', 'SIGE LITE'),
        )
    )
    qtd_usu = forms.IntegerField(label='Nº Usu.')
    vl_imp = forms.CharField(label='Vl. Impl.',
                    widget=forms.TextInput(attrs={'placeholder': '0,00', 'style': 'color: #2E8B57; font-weight: bold;'}))
    qtd_fil = forms.IntegerField(label='Nº Filiais')
    dsct_imp = forms.CharField(label='Dscto. Impl.', required=False,
                    widget=forms.TextInput(attrs={'placeholder': '0,00', 'style': 'color: #2E8B57; font-weight: bold;'}))
    vl_fin_imp = forms.CharField(label='Vl. Fin.',
                    widget=forms.TextInput(attrs={'placeholder': '0,00', 'style': 'color: #2E8B57; font-weight: bold;'}))
    desc_ass = forms.CharField(label='Descrição Descrição da Assessoria')
    vl_ass = forms.CharField(label='Vl. Ass.',
                    widget=forms.TextInput(attrs={'placeholder': '0,00', 'style': 'color: #2E8B57; font-weight: bold;'}))
    qtd_ass = forms.IntegerField(label='Nº Asses.')
    dsct_ass = forms.CharField(label='Dscto. Ass.', required=False,
                    widget=forms.TextInput(attrs={'placeholder': '0,00', 'style': 'color: #2E8B57; font-weight: bold;'}))
    vl_fin_ass = forms.CharField(label='Vl. Fin.',
                    widget=forms.TextInput(attrs={'placeholder': '0,00', 'style': 'color: #2E8B57; font-weight: bold;'}))
    cidade = forms.CharField(label='Cidade')
    data_prop = forms.CharField(label='Dt. Proposta')
    nome_emp = forms.CharField(label='Empresa da Proposta',
        widget=forms.TextInput(attrs={'class': 'text-uppercase'}))
    obs = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 2})
    )
    class Meta:
        model = Proposta
        fields = ('num_prop', 'empresa', 'desc_imp', 'sistema', 'qtd_usu', 'vl_imp', 'qtd_fil', 'dsct_imp', 'vl_fin_imp',
        'desc_ass', 'vl_ass', 'qtd_ass', 'dsct_ass', 'vl_fin_ass', 'cidade', 'data_prop', 'nome_emp', 'obs')
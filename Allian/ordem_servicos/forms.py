from django import forms
from .models import OrdemServico
from membros.models import Membro

class OSForm(forms.ModelForm):
    cliente = forms.ModelChoiceField(
        label='Cliente',
        queryset=Membro.objects.all()
    )
    serial = forms.CharField(
        label='Núm. Série',
        widget=forms.TextInput(attrs={'class': 'col-md-4'})
    )
    data_emissao = forms.CharField(
        label='Data de Emissão',
        widget=forms.TextInput(attrs={'class': 'col-md-4'})
    )
    data_entrega = forms.CharField(
        label='Data de Entrega',
        widget=forms.TextInput(attrs={'class': 'col-md-4'}),
        required=False
    )
    obs = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 2}),
        required=False
    )
    colaborador = forms.ChoiceField(
        label="Colaborador",
        choices=(
            ('', 'Selecione'),
            ('RUAN', 'RUAN'),
            # Repita as mesmas opções do modelo para consistência
        )
    )

    def clean(self):
        cleaned_data = super().clean()

        # Aplicando a conversão para maiúsculas para cada campo
        cleaned_data['id_descricao'] = self.maiusculas(cleaned_data.get('id_descricao'))
        cleaned_data['id_solucao'] = self.maiusculas(cleaned_data.get('id_solucao'))
        cleaned_data['id_defeito'] = self.maiusculas(cleaned_data.get('id_defeito'))
        cleaned_data['id_itens'] = self.maiusculas(cleaned_data.get('id_itens'))

        return cleaned_data

    def maiusculas(self, valor):
        if valor:
            return valor.upper()
        return valor

    class Meta:
        model = OrdemServico
        fields = ('protocolo', 'serial', 'data_emissao', 'data_entrega', 'cliente', 'descricao', 'defeito', 'colaborador', 'solucao', 'obs')
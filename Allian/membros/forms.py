from django import forms
from empresas.models import Empresa
from .models import Membro

class MembroForm(forms.ModelForm):
    nome = forms.CharField(label='Nome')
    situacao = forms.ChoiceField(
        label='Situação',
        choices = (
            ('Ativo', 'ATIVO'),
            ('Inativo', 'INATIVO'),
        )
    )
    empresa_cliente = forms.ModelChoiceField(
        label='Empresa',
        queryset=Empresa.objects.all(),
        widget=forms.Select(attrs={'class': 'col-12 col-md-6 col-lg-4 d-flex flex-column mb-4'})
    )
    data_aniversario = forms.DateField(label='Data de Aniversário', required=False, widget=forms.DateInput(format='%d/%m/%Y'), input_formats=['%d/%m/%Y'])
    tel = forms.CharField(label="Telefone")
    def clean(self):
        cleaned_data = super().clean()

        # Aplicando a conversão para maiúsculas para cada campo
        cleaned_data['nome'] = self.maiusculas(cleaned_data.get('nome'))

        return cleaned_data

    def maiusculas(self, valor):
        if valor:
            return valor.upper()
        return valor

    class Meta:
        model = Membro
        fields = ('situacao', 'nome', 'tel', 'empresa_cliente', 'data_aniversario')

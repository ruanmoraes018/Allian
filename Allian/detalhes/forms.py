from django import forms
from .models import Computador

class ComputadorForm(forms.ModelForm):
    nome_computador = forms.CharField(label='Nome do Computador')
    numero_anydesk = forms.IntegerField(label='Numeração do AnyDesk')
    numero_supremo = forms.IntegerField(label='Numeração do Supremo', required=False)
    obs = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 2}),
        required=False
    )

    def clean(self):
        cleaned_data = super().clean()

        # Aplicando a conversão para maiúsculas para cada campo
        cleaned_data['nome_computador'] = self.maiusculas(cleaned_data.get('nome_computador'))

        return cleaned_data

    def maiusculas(self, valor):
        if valor:
            return valor.upper()
        return valor

    class Meta:
        model = Computador
        fields = ["nome_computador", "numero_anydesk", "numero_supremo", "obs"]
from django import forms
from .models import Visita, Colaborador
from empresas.models import Empresa

class VisitaForm(forms.ModelForm):
    emp = forms.ModelChoiceField(
        label='Empresa',
        queryset=Empresa.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    servico = forms.CharField(label='Serviço Realizado',
        widget=forms.Textarea(attrs={'rows': 2})
    )
    colaboradores = forms.ModelMultipleChoiceField(
        label="Colaborador(es)",
        queryset=Colaborador.objects.filter(situacao='Ativo'),
        widget=forms.SelectMultiple(attrs={'class': 'form-control select2-multiple'})
    )
    dt_visita = forms.CharField(
        label='Data da Visita',
        widget=forms.TextInput(attrs={'class': 'col-md-4'})
    )
    px_visita = forms.CharField(
        label='Próxima Visita',
        widget=forms.TextInput(attrs={'class': 'col-md-4'}),
        required=False
    )

    class Meta:
        model = Visita
        fields = ('emp', 'servico', 'colaboradores', 'dt_visita', 'px_visita')

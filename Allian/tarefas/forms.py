from django import forms
from .models import Tarefa, Colaborador
from empresas.models import Empresa

class TarefaForm(forms.ModelForm):
    nome_emp_cli = forms.ModelChoiceField(
        label='Empresa',
        queryset=Empresa.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    habilitar_dt_agend = forms.BooleanField(
        label="Habilitar Dt. Agend.",
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'toggle-data-agendamento'})
    )
    atividade = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 2})
    )

    data_agendamento = forms.DateTimeField(
        label='Data de Agendamento (opcional)',
        input_formats=['%Y-%m-%d %H:%M'],
        widget=forms.DateTimeInput(
            attrs={
                'type': 'datetime-local',
                'class': 'form-control',
                'placeholder': 'Selecione a data e hora',
                'id': 'id_data_agendamento',
                'disabled': 'disabled',  # Inicialmente desabilitado
            }
        ),
        required=False
    )
    colaboradores = forms.ModelMultipleChoiceField(
        label="Colaborador(es)",
        queryset=Colaborador.objects.filter(situacao='Ativo'),
        widget=forms.SelectMultiple(attrs={'class': 'form-control select2-multiple'})
    )

    class Meta:
        model = Tarefa
        fields = ('atividade', 'nome_emp_cli', 'colaboradores', 'habilitar_dt_agend', 'data_agendamento')

class ColaboradorForm(forms.ModelForm):
    nome_colaborador = forms.CharField(
        label="Nome",
        widget=forms.TextInput(attrs={'class': 'form-control form-control-sm border-dark-subtle text-uppercase'})
    )
    situacao = forms.ChoiceField(
        label='Situação',
        choices = (
            ('Ativo', 'Ativo'),
            ('Inativo', 'Inativo'),
        ),
        widget=forms.Select(attrs={'class': 'form-select form-select-sm border-dark-subtle'})
    )
    class Meta:
        model = Colaborador
        fields = ('nome_colaborador', 'situacao')
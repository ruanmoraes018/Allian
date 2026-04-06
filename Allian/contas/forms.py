# No arquivo forms.py dentro da sua aplicação

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User, Permission

class UserRegisterForm(UserCreationForm):
    first_name = forms.CharField(label="Nome", max_length=30, required=True)

    class Meta:
        model = User
        fields = ['first_name', 'username', 'password1', 'password2']

class UserPermissionsForm(forms.ModelForm):
    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Permissões"
    )

    class Meta:
        model = User
        fields = ['permissions']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance:
            self.fields['permissions'].initial = self.instance.user_permissions.all()

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_permissions.set(self.cleaned_data['permissions'])  # Atualiza as permissões do usuário
        if commit:
            user.save()
        return user
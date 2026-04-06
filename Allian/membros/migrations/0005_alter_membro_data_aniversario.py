from django.db import migrations, models
from datetime import datetime

def convert_datefield_to_charfield(apps, schema_editor):
    Membro = apps.get_model('membros', 'Membro')
    for membro in Membro.objects.all():
        try:
            # Se a data já estiver no formato DD/MM/YYYY, não faça nada
            datetime.strptime(membro.data_aniversario, '%d/%m/%Y')
        except ValueError:
            try:
                # Se a data estiver no formato YYYY-MM-DD, converta para DD/MM/YYYY
                data_date = datetime.strptime(membro.data_aniversario, '%Y-%m-%d')
                membro.data_aniversario = data_date.strftime('%d/%m/%Y')
                membro.save()
            except ValueError:
                pass  # Se a data estiver em um formato inesperado, ignore

class Migration(migrations.Migration):

    dependencies = [
        ('membros', '0004_alter_membro_data_aniversario'),  # Atualize para o nome correto da última migração
    ]

    operations = [
        migrations.AlterField(
            model_name='membro',
            name='data_aniversario',
            field=models.CharField(max_length=10),
        ),
        migrations.RunPython(convert_datefield_to_charfield),
    ]
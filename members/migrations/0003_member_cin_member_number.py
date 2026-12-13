from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('members', '0002_traininglocation_trainingschedule'),
    ]

    operations = [
        migrations.AddField(
            model_name='member',
            name='cin',
            field=models.CharField(blank=True, help_text='Obligatoire si majeur (18 ans et plus)', max_length=30, verbose_name='N° CIN'),
        ),
        migrations.AddField(
            model_name='member',
            name='member_number',
            field=models.CharField(blank=True, max_length=20, null=True, unique=True, verbose_name='N° Membre'),
        ),
    ]

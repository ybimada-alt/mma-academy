from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('members', '0004_coach'),
    ]

    operations = [
        migrations.AlterField(
            model_name='coach',
            name='club',
            field=models.ForeignKey(
                blank=True, editable=False, null=True,
                on_delete=models.deletion.SET_NULL,
                related_name='coaches_legacy',
                to='members.club',
                verbose_name='Discipline principale (ancien)',
            ),
        ),
        migrations.AddField(
            model_name='coach',
            name='clubs',
            field=models.ManyToManyField(
                blank=True, related_name='coaches',
                to='members.club', verbose_name='Disciplines',
            ),
        ),
    ]

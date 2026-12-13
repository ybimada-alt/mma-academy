from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('members', '0003_member_cin_member_number'),
    ]

    operations = [
        migrations.CreateModel(
            name='Coach',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('first_name', models.CharField(max_length=80, verbose_name='Prénom')),
                ('last_name', models.CharField(max_length=80, verbose_name='Nom')),
                ('photo', models.ImageField(blank=True, null=True, upload_to='coaches/', verbose_name='Photo')),
                ('specialty', models.CharField(blank=True, max_length=150, verbose_name='Spécialité')),
                ('grade', models.CharField(blank=True, max_length=100, verbose_name='Grade / Ceinture')),
                ('phone', models.CharField(blank=True, max_length=30, verbose_name='Téléphone')),
                ('email', models.EmailField(blank=True, max_length=254, verbose_name='Email')),
                ('bio', models.TextField(blank=True, verbose_name='Biographie')),
                ('years_experience', models.PositiveIntegerField(blank=True, null=True, verbose_name="Années d'expérience")),
                ('is_active', models.BooleanField(default=True, verbose_name='Actif')),
                ('order', models.PositiveIntegerField(default=0, verbose_name="Ordre d'affichage")),
                ('club', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='coaches', to='members.club', verbose_name='Discipline principale')),
            ],
            options={
                'verbose_name': 'Coach',
                'verbose_name_plural': 'Coachs',
                'ordering': ['order', 'last_name', 'first_name'],
            },
        ),
    ]

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('members', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='TrainingLocation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=150, verbose_name='Nom du lieu')),
                ('address', models.TextField(verbose_name='Adresse')),
                ('city', models.CharField(default='Antananarivo', max_length=100, verbose_name='Ville')),
                ('description', models.TextField(blank=True, verbose_name='Description / Accès')),
                ('map_link', models.URLField(blank=True, verbose_name='Lien Google Maps')),
                ('phone', models.CharField(blank=True, max_length=50, verbose_name='Téléphone du lieu')),
                ('is_active', models.BooleanField(default=True, verbose_name='Actif')),
                ('order', models.PositiveIntegerField(default=0, verbose_name='Ordre')),
            ],
            options={
                'verbose_name': "Lieu d'entraînement",
                'verbose_name_plural': "Lieux d'entraînement",
                'ordering': ['order', 'name'],
            },
        ),
        migrations.CreateModel(
            name='TrainingSchedule',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('day_of_week', models.IntegerField(choices=[(0, 'Lundi'), (1, 'Mardi'), (2, 'Mercredi'), (3, 'Jeudi'), (4, 'Vendredi'), (5, 'Samedi'), (6, 'Dimanche')], verbose_name='Jour')),
                ('start_time', models.TimeField(verbose_name='Heure début')),
                ('end_time', models.TimeField(verbose_name='Heure fin')),
                ('level', models.CharField(choices=[('all', 'Tous niveaux'), ('beginner', 'Débutants'), ('intermediate', 'Intermédiaires'), ('advanced', 'Avancés'), ('kids', 'Enfants'), ('competition', 'Compétition')], default='all', max_length=20, verbose_name='Niveau')),
                ('coach_name', models.CharField(blank=True, max_length=100, verbose_name='Coach / Instructeur')),
                ('notes', models.CharField(blank=True, max_length=255, verbose_name='Notes')),
                ('is_active', models.BooleanField(default=True, verbose_name='Actif')),
                ('club', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='schedules', to='members.club', verbose_name='Club / Discipline')),
                ('location', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='schedules', to='members.traininglocation', verbose_name='Lieu')),
            ],
            options={
                'verbose_name': "Horaire d'entraînement",
                'verbose_name_plural': "Horaires d'entraînement",
                'ordering': ['day_of_week', 'start_time'],
            },
        ),
    ]

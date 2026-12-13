from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('members', '0005_coach_clubs_m2m'),
    ]

    operations = [
        migrations.AddField(
            model_name='club',
            name='women_only',
            field=models.BooleanField(
                default=False,
                help_text='Cocher pour Self Defense / cours femmes uniquement',
                verbose_name='Réservé aux femmes',
            ),
        ),
        migrations.AlterField(
            model_name='club',
            name='slug',
            field=models.SlugField(
                choices=[
                    ('mma', 'MMA'),
                    ('yoseikan', 'Yoseikan Budo Iarivo'),
                    ('nihon', 'Nihon Budo'),
                    ('selfdefense', 'Self Defense Spéciale pour Femmes'),
                ],
                unique=True,
            ),
        ),
    ]

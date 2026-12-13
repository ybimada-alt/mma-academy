from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('content', '0001_initial'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='galleryimage',
            options={
                'ordering': ['order', '-id'],
                'verbose_name': 'Média discipline (photo / vidéo)',
                'verbose_name_plural': 'Médias disciplines (photos & vidéos)',
            },
        ),
        migrations.AddField(
            model_name='galleryimage',
            name='bio',
            field=models.TextField(blank=True, help_text='Texte affiché sous la photo ou la vidéo sur la page de la discipline.', verbose_name='Biographie / description'),
        ),
        migrations.AddField(
            model_name='galleryimage',
            name='media_type',
            field=models.CharField(choices=[('image', 'Photo'), ('video', 'Vidéo')], default='image', max_length=10, verbose_name='Type'),
        ),
        migrations.AddField(
            model_name='galleryimage',
            name='video_file',
            field=models.FileField(blank=True, help_text='Alternative au lien YouTube : uploader un fichier .mp4', null=True, upload_to='videos/', verbose_name='Fichier vidéo (mp4)'),
        ),
        migrations.AddField(
            model_name='galleryimage',
            name='video_url',
            field=models.URLField(blank=True, help_text='Ex: https://www.youtube.com/watch?v=... ou https://youtu.be/...', verbose_name='Lien vidéo (YouTube / Vimeo)'),
        ),
        migrations.AlterField(
            model_name='galleryimage',
            name='caption',
            field=models.CharField(blank=True, max_length=255, verbose_name='Légende courte'),
        ),
        migrations.AlterField(
            model_name='galleryimage',
            name='club_slug',
            field=models.CharField(choices=[('mma', 'MMA'), ('yoseikan', 'Yoseikan Budo'), ('nihon', 'Nihon Budo'), ('selfdefense', 'Self Defense Femmes'), ('general', 'Général')], max_length=20, verbose_name='Discipline'),
        ),
        migrations.AlterField(
            model_name='galleryimage',
            name='image',
            field=models.ImageField(blank=True, help_text='Obligatoire pour une photo. Pour une vidéo : image de couverture (optionnel).', null=True, upload_to='gallery/', verbose_name='Photo / miniature'),
        ),
        migrations.AlterField(
            model_name='galleryimage',
            name='is_active',
            field=models.BooleanField(default=True, verbose_name='Actif'),
        ),
        migrations.AlterField(
            model_name='galleryimage',
            name='order',
            field=models.PositiveIntegerField(default=0, verbose_name='Ordre'),
        ),
        migrations.AlterField(
            model_name='galleryimage',
            name='title',
            field=models.CharField(blank=True, max_length=150, verbose_name='Titre'),
        ),
    ]

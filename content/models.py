from django.db import models


class PageSection(models.Model):
    """Sections de contenu éditables (histoires, etc.)."""
    SECTION_CHOICES = [
        ('home_hero', 'Accueil — Hero'),
        ('home_about', 'Accueil — À propos'),
        ('mma_history', 'MMA — Histoire'),
        ('yoseikan_history', 'Yoseikan Budo — Histoire'),
        ('nihon_history', 'Nihon Budo — Histoire'),
        ('selfdefense_history', 'Self Defense Spéciale pour Femmes — Histoire'),
        ('contact', 'Page Contact'),
    ]
    section_key = models.CharField(max_length=50, choices=SECTION_CHOICES, unique=True)
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='sections/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Section de contenu"
        verbose_name_plural = "Sections de contenu"

    def __str__(self):
        return self.get_section_key_display()


class GalleryImage(models.Model):
    """Photos et vidéos par discipline (avec biographie / légende)."""
    MEDIA_TYPES = [
        ('image', 'Photo'),
        ('video', 'Vidéo'),
    ]
    CLUB_CHOICES = [
        ('mma', 'MMA'),
        ('yoseikan', 'Yoseikan Budo'),
        ('nihon', 'Nihon Budo'),
        ('selfdefense', 'Self Defense Spéciale pour Femmes'),
        ('general', 'Général'),
    ]
    club_slug = models.CharField(max_length=20, choices=CLUB_CHOICES, verbose_name="Discipline")
    media_type = models.CharField(
        max_length=10, choices=MEDIA_TYPES, default='image', verbose_name="Type"
    )
    title = models.CharField(max_length=150, blank=True, verbose_name="Titre")
    image = models.ImageField(
        upload_to='gallery/', blank=True, null=True,
        verbose_name="Photo / miniature",
        help_text="Obligatoire pour une photo. Pour une vidéo : image de couverture (optionnel).",
    )
    video_url = models.URLField(
        blank=True, verbose_name="Lien vidéo (YouTube / Vimeo)",
        help_text="Ex: https://www.youtube.com/watch?v=... ou https://youtu.be/...",
    )
    video_file = models.FileField(
        upload_to='videos/', blank=True, null=True,
        verbose_name="Fichier vidéo (mp4)",
        help_text="Alternative au lien YouTube : uploader un fichier .mp4",
    )
    caption = models.CharField(max_length=255, blank=True, verbose_name="Légende courte")
    bio = models.TextField(
        blank=True, verbose_name="Biographie / description",
        help_text="Texte affiché sous la photo ou la vidéo sur la page de la discipline.",
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    is_active = models.BooleanField(default=True, verbose_name="Actif")

    class Meta:
        verbose_name = "Média discipline (photo / vidéo)"
        verbose_name_plural = "Médias disciplines (photos & vidéos)"
        ordering = ['order', '-id']

    def __str__(self):
        kind = self.get_media_type_display()
        return f"{kind} — {self.title or self.id} ({self.club_slug})"

    @property
    def youtube_id(self):
        """Extrait l'ID YouTube pour l'embed."""
        url = self.video_url or ''
        if 'youtu.be/' in url:
            return url.split('youtu.be/')[-1].split('?')[0].split('/')[0]
        if 'watch?v=' in url:
            return url.split('watch?v=')[-1].split('&')[0]
        if 'youtube.com/embed/' in url:
            return url.split('embed/')[-1].split('?')[0]
        return ''

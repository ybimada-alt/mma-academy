from django.db import models


class SiteSettings(models.Model):
    """Paramètres globaux du site (singleton)."""
    site_name = models.CharField(max_length=100, default="MMA Academy")
    tagline = models.CharField(max_length=200, default="Mixte Martial Art Madagascar", blank=True)
    logo = models.ImageField(
        upload_to='logos/', blank=True, null=True,
        verbose_name="Logo du site",
        help_text="Affiché dans le menu en haut de toutes les pages.",
    )
    hero_background = models.ImageField(
        upload_to='backgrounds/', blank=True, null=True,
        verbose_name="Fond de l'accueil (bannière du haut)",
        help_text="Image de fond de la grande bannière de la page d'accueil.",
    )
    page_background = models.ImageField(
        upload_to='backgrounds/', blank=True, null=True,
        verbose_name="Fond général de la page d'accueil",
        help_text="Image de fond derrière les sections de la page d'accueil (optionnel).",
    )
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    whatsapp = models.CharField(max_length=50, blank=True)
    about_text = models.TextField(blank=True, help_text="Texte d'accueil principal")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Paramètres du site"
        verbose_name_plural = "Paramètres du site"

    def __str__(self):
        return self.site_name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class ContactInfo(models.Model):
    """Informations de contact gérées par l'admin (fiche unique)."""
    title = models.CharField(max_length=100, default="Contactez-nous")
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    hours = models.TextField(blank=True, help_text="Horaires d'ouverture")
    map_embed = models.TextField(blank=True, help_text="Code iframe Google Maps (optionnel)")
    extra_info = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Contact"
        verbose_name_plural = "Contact"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1, defaults={'title': 'Contactez-nous'})
        return obj


class ContactMessage(models.Model):
    """Messages envoyés via le formulaire de contact."""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Message de contact"
        verbose_name_plural = "Messages de contact"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.subject}"


class HomeSlide(models.Model):
    """Photos défilantes (gauche / droite) de la page d'accueil, gérées par l'admin."""
    image = models.ImageField(upload_to='home_slides/', verbose_name="Photo")
    title = models.CharField(max_length=150, blank=True, verbose_name="Titre")
    caption = models.CharField(max_length=255, blank=True, verbose_name="Légende")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    is_active = models.BooleanField(default=True, verbose_name="Actif")

    class Meta:
        verbose_name = "Photo de l'accueil (défilante)"
        verbose_name_plural = "Photos de l'accueil (défilantes)"
        ordering = ['order', '-id']

    def __str__(self):
        return self.title or f"Photo {self.pk}"

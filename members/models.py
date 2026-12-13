from django.db import models
from django.utils import timezone


class Club(models.Model):
    """Disciplines de MMA Academy."""
    SLUG_CHOICES = [
        ('mma', 'MMA'),
        ('yoseikan', 'Yoseikan Budo Iarivo'),
        ('nihon', 'Nihon Budo'),
        ('selfdefense', 'Self Defense Spéciale pour Femmes'),
    ]
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, choices=SLUG_CHOICES)
    short_description = models.CharField(max_length=255, blank=True)
    history = models.TextField(blank=True, help_text="Histoire complète de la discipline")
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    background_image = models.ImageField(upload_to='backgrounds/', blank=True, null=True)
    color_primary = models.CharField(max_length=7, default='#c41e3a', help_text="Couleur hex principale")
    women_only = models.BooleanField(
        default=False,
        verbose_name="Réservé aux femmes",
        help_text="Cocher pour Self Defense / cours femmes uniquement",
    )
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Club / Discipline"
        verbose_name_plural = "Clubs / Disciplines"
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Member(models.Model):
    """Membres / pratiquants."""
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('approved', 'Approuvé'),
        ('rejected', 'Refusé'),
        ('inactive', 'Inactif'),
    ]
    GENDER_CHOICES = [
        ('M', 'Homme'),
        ('F', 'Femme'),
        ('O', 'Autre'),
    ]

    first_name = models.CharField(max_length=80, verbose_name="Prénom")
    last_name = models.CharField(max_length=80, verbose_name="Nom")
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True)
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date de naissance")
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    address = models.TextField(blank=True, verbose_name="Adresse")
    city = models.CharField(max_length=100, blank=True, default="Antananarivo")
    photo = models.ImageField(upload_to='members/', blank=True, null=True)
    cin = models.CharField(max_length=30, blank=True, verbose_name="N° CIN",
                           help_text="Obligatoire si majeur (18 ans et plus)")
    member_number = models.CharField(max_length=20, blank=True, unique=True, null=True,
                                     verbose_name="N° Membre")

    club = models.ForeignKey(Club, on_delete=models.SET_NULL, null=True, related_name='members',
                             verbose_name="Club / Discipline")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    registration_date = models.DateTimeField(auto_now_add=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, help_text="Notes internes admin")

    fee_paid = models.BooleanField(default=False, verbose_name="Écolage payé")
    fee_amount = models.DecimalField(max_digits=10, decimal_places=0, default=0,
                                     verbose_name="Montant écolage (Ar)")
    fee_period = models.CharField(max_length=50, blank=True, help_text="Ex: Janvier 2025, Trimestre 1...")
    last_payment_date = models.DateField(null=True, blank=True)

    emergency_contact = models.CharField(max_length=100, blank=True)
    emergency_phone = models.CharField(max_length=30, blank=True)

    class Meta:
        verbose_name = "Membre"
        verbose_name_plural = "Membres"
        ordering = ['-registration_date']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self):
        if not self.date_of_birth:
            return None
        today = timezone.now().date()
        years = today.year - self.date_of_birth.year
        if (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day):
            years -= 1
        return years

    @property
    def is_minor(self):
        a = self.age
        return a is not None and a < 18

    def ensure_member_number(self):
        if not self.member_number:
            prefix = (self.club.slug.upper()[:3] if self.club else 'MMA')
            self.member_number = f"{prefix}-{self.pk:05d}"
            self.save(update_fields=['member_number'])
        return self.member_number

    def approve(self):
        self.status = 'approved'
        self.approval_date = timezone.now()
        self.save()
        self.ensure_member_number()

    def reject(self):
        self.status = 'rejected'
        self.save()


class Payment(models.Model):
    """Historique des paiements d'écolage."""
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=0)
    period = models.CharField(max_length=50)
    payment_date = models.DateField(default=timezone.now)
    method = models.CharField(max_length=50, blank=True, help_text="Espèces, Mobile Money, etc.")
    note = models.CharField(max_length=200, blank=True)
    recorded_by = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ['-payment_date']

    def __str__(self):
        return f"{self.member} — {self.amount} Ar ({self.period})"


class TrainingLocation(models.Model):
    """Lieux d'entraînement."""
    name = models.CharField(max_length=150, verbose_name="Nom du lieu")
    address = models.TextField(verbose_name="Adresse")
    city = models.CharField(max_length=100, default="Antananarivo", verbose_name="Ville")
    description = models.TextField(blank=True, verbose_name="Description / Accès")
    map_link = models.URLField(blank=True, verbose_name="Lien Google Maps")
    phone = models.CharField(max_length=50, blank=True, verbose_name="Téléphone du lieu")
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre")

    class Meta:
        verbose_name = "Lieu d'entraînement"
        verbose_name_plural = "Lieux d'entraînement"
        ordering = ['order', 'name']

    def __str__(self):
        return f"{self.name} — {self.city}"


class TrainingSchedule(models.Model):
    """Horaires d'entraînement par club et lieu."""
    DAY_CHOICES = [
        (0, 'Lundi'),
        (1, 'Mardi'),
        (2, 'Mercredi'),
        (3, 'Jeudi'),
        (4, 'Vendredi'),
        (5, 'Samedi'),
        (6, 'Dimanche'),
    ]
    LEVEL_CHOICES = [
        ('all', 'Tous niveaux'),
        ('beginner', 'Débutants'),
        ('intermediate', 'Intermédiaires'),
        ('advanced', 'Avancés'),
        ('kids', 'Enfants'),
        ('competition', 'Compétition'),
    ]

    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='schedules',
                             verbose_name="Club / Discipline")
    location = models.ForeignKey(TrainingLocation, on_delete=models.CASCADE, related_name='schedules',
                                 verbose_name="Lieu")
    day_of_week = models.IntegerField(choices=DAY_CHOICES, verbose_name="Jour")
    start_time = models.TimeField(verbose_name="Heure début")
    end_time = models.TimeField(verbose_name="Heure fin")
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='all',
                             verbose_name="Niveau")
    coach_name = models.CharField(max_length=100, blank=True, verbose_name="Coach / Instructeur")
    notes = models.CharField(max_length=255, blank=True, verbose_name="Notes")
    is_active = models.BooleanField(default=True, verbose_name="Actif")

    class Meta:
        verbose_name = "Horaire d'entraînement"
        verbose_name_plural = "Horaires d'entraînement"
        ordering = ['day_of_week', 'start_time']

    def __str__(self):
        return f"{self.club} — {self.get_day_of_week_display()} {self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}"


class Coach(models.Model):
    """Entraîneurs / coaches de MMA Academy."""
    first_name = models.CharField(max_length=80, verbose_name="Prénom")
    last_name = models.CharField(max_length=80, verbose_name="Nom")
    photo = models.ImageField(upload_to='coaches/', blank=True, null=True, verbose_name="Photo")
    club = models.ForeignKey(
        Club, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='coaches_legacy', verbose_name="Discipline principale (ancien)",
        editable=False,
    )
    clubs = models.ManyToManyField(
        Club, blank=True, related_name='coaches',
        verbose_name="Disciplines"
    )
    specialty = models.CharField(max_length=150, blank=True, verbose_name="Spécialité")
    grade = models.CharField(max_length=100, blank=True, verbose_name="Grade / Ceinture")
    phone = models.CharField(max_length=30, blank=True, verbose_name="Téléphone")
    email = models.EmailField(blank=True, verbose_name="Email")
    bio = models.TextField(blank=True, verbose_name="Biographie")
    years_experience = models.PositiveIntegerField(null=True, blank=True, verbose_name="Années d'expérience")
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre d'affichage")

    class Meta:
        verbose_name = "Coach"
        verbose_name_plural = "Coachs"
        ordering = ['order', 'last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

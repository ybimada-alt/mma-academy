from django.contrib import admin
from django.utils.html import format_html
from django.http import HttpResponse
from django.shortcuts import redirect
from .models import Club, Member, Payment, TrainingSchedule, TrainingLocation, Coach
from .pdf_utils import generate_member_dossier_pdf, generate_member_badge_pdf, generate_coach_badge_pdf


@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ['name', 'logo_preview', 'slug', 'women_only', 'is_active', 'order']
    list_editable = ['is_active', 'order']
    list_filter = ['is_active']
    search_fields = ['name', 'short_description']
    readonly_fields = ['logo_preview_large']
    fieldsets = (
        ('Informations', {
            'fields': ('name', 'slug', 'short_description', 'history'),
        }),
        ('Logos & images (page d\'accueil)', {
            'fields': ('logo_preview_large', 'logo', 'background_image'),
            'description': 'Le logo s\'affiche sur la page d\'accueil et la page de la discipline. '
                           'Formats conseillés : PNG ou JPEG, fond transparent si possible.',
        }),
        ('Apparence', {
            'fields': ('color_primary', 'women_only', 'is_active', 'order'),
        }),
    )

    def logo_preview(self, obj):
        from django.utils.html import format_html
        if obj.logo:
            return format_html(
                '<img src="{}" style="height:40px;width:auto;border-radius:6px;background:#111;padding:2px;" />',
                obj.logo.url
            )
        return "—"
    logo_preview.short_description = "Logo"

    def logo_preview_large(self, obj):
        from django.utils.html import format_html
        if obj and obj.logo:
            return format_html(
                '<img src="{}" style="max-height:120px;width:auto;border-radius:8px;background:#111;padding:6px;" />',
                obj.logo.url
            )
        return "Aucun logo — uploadez une image ci-dessous"
    logo_preview_large.short_description = "Aperçu actuel"


@admin.register(TrainingLocation)
class TrainingLocationAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'city', 'is_active', 'order']
    list_editable = ['is_active', 'order']
    list_filter = ['is_active', 'city']
    search_fields = ['name', 'address', 'city']


@admin.register(TrainingSchedule)
class TrainingScheduleAdmin(admin.ModelAdmin):
    list_display = ['club', 'location', 'day_display', 'start_time', 'end_time', 'level', 'is_active']
    list_filter = ['club', 'day_of_week', 'location', 'is_active', 'level']
    list_editable = ['is_active']
    search_fields = ['club__name', 'location__name', 'coach_name']
    ordering = ['day_of_week', 'start_time']

    def day_display(self, obj):
        return obj.get_day_of_week_display()
    day_display.short_description = "Jour"


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    fields = ['amount', 'period', 'payment_date', 'method', 'note']


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ['full_name_display', 'email', 'club', 'status_badge', 'fee_paid_display',
                    'cin', 'registration_date']
    list_filter = ['status', 'club', 'fee_paid', 'gender']
    search_fields = ['first_name', 'last_name', 'email', 'phone', 'cin', 'member_number']
    readonly_fields = ['registration_date', 'approval_date']
    inlines = [PaymentInline]
    actions = ['approve_members', 'reject_members', 'mark_fee_paid', 'mark_fee_unpaid',
               'export_dossier_pdf', 'export_badge_pdf']
    fieldsets = (
        ('Identité', {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'date_of_birth',
                       'gender', 'cin', 'photo', 'member_number')
        }),
        ('Adresse', {
            'fields': ('address', 'city')
        }),
        ('Statut', {
            'fields': ('status', 'registration_date', 'approval_date', 'notes')
        }),
        ('Écolage', {
            'fields': ('fee_paid', 'fee_amount', 'fee_period', 'last_payment_date')
        }),
        ('Urgence', {
            'fields': ('emergency_contact', 'emergency_phone'),
            'classes': ('collapse',)
        }),
    )

    def full_name_display(self, obj):
        return obj.full_name
    full_name_display.short_description = "Nom complet"

    def status_badge(self, obj):
        colors = {
            'pending': '#f59e0b',
            'approved': '#10b981',
            'rejected': '#ef4444',
            'inactive': '#6b7280',
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background:{};color:white;padding:3px 10px;border-radius:12px;font-size:12px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = "Statut"

    def fee_paid_display(self, obj):
        if obj.fee_paid:
            return format_html(
                '<span style="color:{};font-weight:bold;">{}</span>',
                '#10b981', '✓ Payé'
            )
        return format_html(
            '<span style="color:{};">{}</span>',
            '#ef4444', '✗ Non payé'
        )
    fee_paid_display.short_description = "Écolage"

    def approve_members(self, request, queryset):
        for m in queryset:
            m.approve()
        self.message_user(request, f"{queryset.count()} membre(s) approuvé(s).")
    approve_members.short_description = "✓ Approuver les demandes sélectionnées"

    def reject_members(self, request, queryset):
        for m in queryset:
            m.reject()
        self.message_user(request, f"{queryset.count()} membre(s) refusé(s).")
    reject_members.short_description = "✗ Refuser les demandes sélectionnées"

    def mark_fee_paid(self, request, queryset):
        queryset.update(fee_paid=True)
        self.message_user(request, f"Écolage marqué payé pour {queryset.count()} membre(s).")
    mark_fee_paid.short_description = "💰 Marquer écolage payé"

    def mark_fee_unpaid(self, request, queryset):
        queryset.update(fee_paid=False)
        self.message_user(request, f"Écolage marqué non payé pour {queryset.count()} membre(s).")
    mark_fee_unpaid.short_description = "Marquer écolage non payé"

    def export_dossier_pdf(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(
                request,
                "Cochez exactement 1 membre, puis choisissez l'action PDF dossier.",
                level='warning'
            )
            return
        member = queryset.first()
        member.ensure_member_number()
        return redirect('member_dossier_pdf', pk=member.pk)
    export_dossier_pdf.short_description = "PDF — Dossier & écolage (imprimer)"

    def export_badge_pdf(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(
                request,
                "Cochez exactement 1 membre, puis choisissez l'action PDF badge.",
                level='warning'
            )
            return
        member = queryset.first()
        member.ensure_member_number()
        return redirect('member_badge_pdf', pk=member.pk)
    export_badge_pdf.short_description = "PDF — Badge membre pro (imprimer)"

    # Admin peut modifier et supprimer (permissions Django par défaut = True)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['member', 'amount', 'period', 'payment_date', 'method']
    list_filter = ['payment_date', 'method']
    search_fields = ['member__first_name', 'member__last_name', 'period']


@admin.register(Coach)
class CoachAdmin(admin.ModelAdmin):
    list_display = ['full_name_display', 'photo_thumb', 'disciplines_display', 'specialty', 'grade', 'is_active', 'order']
    list_filter = ['clubs', 'is_active']
    list_editable = ['is_active', 'order']
    search_fields = ['first_name', 'last_name', 'specialty', 'phone', 'email']
    readonly_fields = ['photo_preview']
    filter_horizontal = ['clubs']
    actions = ['export_coach_badge_pdf']
    fieldsets = (
        ('Identité', {
            'fields': ('first_name', 'last_name', 'photo_preview', 'photo'),
            'description': 'La photo s\'affiche sur la page Coachs (cadre professionnel).',
        }),
        ('Disciplines & expertise', {
            'fields': ('clubs', 'specialty', 'grade', 'years_experience'),
            'description': 'Sélectionnez une ou plusieurs disciplines (MMA, Yoseikan, Nihon Budo).',
        }),
        ('Contact', {
            'fields': ('phone', 'email')
        }),
        ('Présentation', {
            'fields': ('bio',)
        }),
        ('Affichage', {
            'fields': ('is_active', 'order')
        }),
    )

    def full_name_display(self, obj):
        return obj.full_name
    full_name_display.short_description = "Nom"

    def disciplines_display(self, obj):
        try:
            names = list(obj.clubs.values_list("name", flat=True))
        except Exception:
            names = []
        if not names and getattr(obj, "club_id", None):
            names = [obj.club.name]
        return ", ".join(names) if names else "—"
    disciplines_display.short_description = "Disciplines"

    def photo_thumb(self, obj):
        from django.utils.html import format_html
        if obj.photo:
            return format_html(
                '<img src="{}" style="height:42px;width:42px;object-fit:cover;border-radius:8px;background:#fff;" />',
                obj.photo.url
            )
        return "—"
    photo_thumb.short_description = "Photo"

    def photo_preview(self, obj):
        from django.utils.html import format_html
        if obj and obj.photo:
            return format_html(
                '<img src="{}" style="max-height:140px;max-width:140px;object-fit:cover;border-radius:12px;background:#fff;padding:4px;border:1px solid #ddd;" />',
                obj.photo.url
            )
        return "Aucune photo — uploadez une image ci-dessous"
    photo_preview.short_description = "Aperçu photo"

    def export_coach_badge_pdf(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(
                request,
                "Cochez exactement 1 coach, puis choisissez l'action PDF badge.",
                level='warning'
            )
            return
        coach = queryset.first()
        return redirect('coach_badge_pdf', pk=coach.pk)
    export_coach_badge_pdf.short_description = "PDF — Badge instructeur (imprimer)"



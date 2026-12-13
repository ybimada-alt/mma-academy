from django.contrib import admin
from django.shortcuts import redirect
from django.utils.html import format_html
from .models import SiteSettings, ContactInfo, ContactMessage, HomeSlide


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """Singleton : une seule fiche de paramètres, toujours modifiable."""
    list_display = ['site_name', 'email', 'phone', 'updated_at']
    readonly_fields = ['updated_at']
    fieldsets = (
        ('Identité du site', {
            'fields': ('site_name', 'tagline', 'logo', 'about_text'),
        }),
        ('Fonds de la page d\'accueil', {
            'fields': ('hero_background', 'page_background'),
            'description': 'Changez ici les images de fond de l\'accueil. Laissez vide pour le fond par défaut.',
        }),
        ('Coordonnées', {
            'fields': ('phone', 'email', 'address', 'whatsapp'),
        }),
        ('Réseaux sociaux', {
            'fields': ('facebook', 'instagram'),
            'classes': ('collapse',),
        }),
        ('Infos', {
            'fields': ('updated_at',),
        }),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return True

    def changelist_view(self, request, extra_context=None):
        obj = SiteSettings.load()
        return redirect('admin:core_sitesettings_change', obj.pk)

    def change_view(self, request, object_id, form_url='', extra_context=None):
        extra_context = extra_context or {}
        extra_context['show_save_and_add_another'] = False
        extra_context['show_save_and_continue'] = True
        return super().change_view(request, object_id, form_url, extra_context)


@admin.register(ContactInfo)
class ContactInfoAdmin(admin.ModelAdmin):
    """Singleton : une seule fiche Contact, toujours modifiable."""
    list_display = ['title', 'phone', 'email', 'is_active']
    fieldsets = (
        (None, {
            'fields': ('title', 'is_active'),
        }),
        ('Coordonnées affichées sur le site', {
            'fields': ('phone', 'email', 'address', 'hours'),
        }),
        ('Compléments', {
            'fields': ('map_embed', 'extra_info'),
            'classes': ('collapse',),
        }),
    )

    def has_add_permission(self, request):
        return not ContactInfo.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return True

    def changelist_view(self, request, extra_context=None):
        obj = ContactInfo.load()
        return redirect('admin:core_contactinfo_change', obj.pk)

    def change_view(self, request, object_id, form_url='', extra_context=None):
        extra_context = extra_context or {}
        extra_context['show_save_and_add_another'] = False
        extra_context['show_save_and_continue'] = True
        return super().change_view(request, object_id, form_url, extra_context)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['name', 'email', 'phone', 'subject', 'message', 'created_at']
    list_editable = ['is_read']
    actions = ['mark_as_read']

    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
    mark_as_read.short_description = "Marquer comme lu"

    def has_add_permission(self, request):
        return False


@admin.register(HomeSlide)
class HomeSlideAdmin(admin.ModelAdmin):
    """Photos qui défilent à gauche / droite sur la page d'accueil."""
    list_display = ['thumb', 'title', 'caption', 'order', 'is_active']
    list_editable = ['order', 'is_active']
    list_filter = ['is_active']
    search_fields = ['title', 'caption']
    fields = ['image', 'title', 'caption', 'order', 'is_active']

    def thumb(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:44px;width:70px;object-fit:cover;border-radius:6px;" />',
                obj.image.url,
            )
        return "—"
    thumb.short_description = "Aperçu"

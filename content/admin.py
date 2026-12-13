from django.contrib import admin
from django.utils.html import format_html
from .models import PageSection, GalleryImage


@admin.register(PageSection)
class PageSectionAdmin(admin.ModelAdmin):
    list_display = ['section_key', 'title', 'is_active', 'updated_at']
    list_filter = ['is_active']
    search_fields = ['title', 'content']


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ['thumb', 'title', 'media_type', 'club_slug', 'order', 'is_active']
    list_filter = ['club_slug', 'media_type', 'is_active']
    list_editable = ['order', 'is_active']
    search_fields = ['title', 'caption', 'bio']
    fieldsets = (
        ('Discipline & type', {
            'fields': ('club_slug', 'media_type', 'title'),
            'description': 'Choisissez la discipline (page) où ce média s\'affiche.',
        }),
        ('Photo', {
            'fields': ('image',),
            'description': 'Pour une photo : uploadez l\'image. Pour une vidéo : miniature optionnelle.',
        }),
        ('Vidéo', {
            'fields': ('video_url', 'video_file'),
            'description': 'Remplir si Type = Vidéo. Lien YouTube recommandé, ou fichier mp4.',
        }),
        ('Textes', {
            'fields': ('caption', 'bio'),
            'description': 'Légende courte + biographie / description affichées sur la page discipline.',
        }),
        ('Publication', {
            'fields': ('order', 'is_active'),
        }),
    )

    def thumb(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:40px;width:40px;object-fit:cover;border-radius:6px;" />',
                obj.image.url,
            )
        if obj.media_type == 'video':
            return format_html('<span style="color:{};font-weight:700;">{}</span>', '#c41e3a', '▶ Vidéo')
        return "—"
    thumb.short_description = "Aperçu"

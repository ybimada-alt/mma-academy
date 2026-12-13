from .models import SiteSettings, ContactInfo


def site_settings(request):
    settings = SiteSettings.load()
    contact = ContactInfo.load()
    return {
        'site_settings': settings,
        'contact_info': contact,
    }

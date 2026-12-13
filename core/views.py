from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.generic import TemplateView
from members.models import Club, TrainingSchedule, TrainingLocation, Coach
from content.models import PageSection, GalleryImage
from .models import ContactInfo, ContactMessage, HomeSlide
from .forms import ContactForm


def home(request):
    clubs = Club.objects.filter(is_active=True)
    about = PageSection.objects.filter(section_key='home_about', is_active=True).first()
    slides = HomeSlide.objects.filter(is_active=True)
    return render(request, 'core/home.html', {
        'clubs': clubs,
        'about': about,
        'slides': slides,
    })


def club_detail(request, slug):
    club = get_object_or_404(Club, slug=slug, is_active=True)
    gallery = GalleryImage.objects.filter(club_slug=slug, is_active=True)[:24]
    # Fallback history from PageSection if club.history empty
    section_key = f"{slug}_history" if slug != 'yoseikan' else 'yoseikan_history'
    section = PageSection.objects.filter(section_key=section_key, is_active=True).first()
    return render(request, 'core/club_detail.html', {
        'club': club,
        'gallery': gallery,
        'section': section,
    })


def contact(request):
    contact_info = ContactInfo.load()
    form = ContactForm()
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            ContactMessage.objects.create(**form.cleaned_data)
            messages.success(request, "Votre message a été envoyé avec succès. Nous vous répondrons bientôt.")
            return redirect('contact')
    return render(request, 'core/contact.html', {
        'form': form,
        'contact_info': contact_info,
    })


def about(request):
    about = PageSection.objects.filter(section_key='home_about', is_active=True).first()
    clubs = Club.objects.filter(is_active=True)
    return render(request, 'core/about.html', {
        'about': about,
        'clubs': clubs,
    })


def schedules(request):
    """Page publique : horaires et lieux d'entraînement."""
    locations = TrainingLocation.objects.filter(is_active=True)
    schedules = TrainingSchedule.objects.filter(is_active=True).select_related('club', 'location')
    # Group by day
    days = {}
    day_names = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
    for s in schedules:
        day = s.get_day_of_week_display()
        if day not in days:
            days[day] = []
        days[day].append(s)
    # Keep order
    ordered_days = [(d, days[d]) for d in day_names if d in days]
    return render(request, 'core/schedules.html', {
        'locations': locations,
        'ordered_days': ordered_days,
        'schedules': schedules,
    })


def coaches(request):
    """Page publique des coachs."""
    coach_list = Coach.objects.filter(is_active=True).select_related('club').prefetch_related('clubs')
    return render(request, 'core/coaches.html', {'coaches': coach_list})

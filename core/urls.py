from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('club/<slug:slug>/', views.club_detail, name='club_detail'),
    path('contact/', views.contact, name='contact'),
    path('a-propos/', views.about, name='about'),
    path('horaires/', views.schedules, name='schedules'),
    path('coachs/', views.coaches, name='coaches'),
]

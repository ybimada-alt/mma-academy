from django.urls import path
from . import views

urlpatterns = [
    path('inscription/', views.register, name='register'),
    path('inscription/succes/', views.register_success, name='register_success'),
    path('pdf/dossier/<int:pk>/', views.member_dossier_pdf, name='member_dossier_pdf'),
    path('pdf/badge/<int:pk>/', views.member_badge_pdf, name='member_badge_pdf'),
    path('pdf/badge-coach/<int:pk>/', views.coach_badge_pdf, name='coach_badge_pdf'),
]

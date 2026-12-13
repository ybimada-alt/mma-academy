from django.urls import path
from . import views

urlpatterns = [
    path('galerie/', views.gallery, name='gallery'),
]

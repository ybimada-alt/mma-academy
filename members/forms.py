from django import forms
from django.utils import timezone
from .models import Member, Club


class MemberRegistrationForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = [
            'first_name', 'last_name', 'email', 'phone', 'date_of_birth',
            'gender', 'cin', 'address', 'city', 'club', 'photo',
            'emergency_contact', 'emergency_phone',
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@exemple.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+261 ...'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'cin': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'N° CIN (si majeur)'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Adresse'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ville'}),
            'club': forms.Select(attrs={'class': 'form-control'}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'emergency_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du contact'}),
            'emergency_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Téléphone urgence'}),
        }
        labels = {
            'first_name': 'Prénom *',
            'last_name': 'Nom *',
            'email': 'Email *',
            'phone': 'Téléphone',
            'date_of_birth': 'Date de naissance *',
            'gender': 'Genre',
            'cin': 'N° CIN',
            'address': 'Adresse',
            'city': 'Ville',
            'club': 'Club / Discipline *',
            'photo': 'Photo (optionnel)',
            'emergency_contact': 'Contact d\'urgence',
            'emergency_phone': 'Téléphone d\'urgence',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['club'].queryset = Club.objects.filter(is_active=True)
        self.fields['club'].empty_label = "— Choisir un club —"
        self.fields['club'].required = True
        self.fields['date_of_birth'].required = True
        self.fields['cin'].required = False
        self.fields['cin'].help_text = "Obligatoire si vous avez 18 ans ou plus. Laisser vide si mineur."

    def clean(self):
        cleaned = super().clean()
        dob = cleaned.get('date_of_birth')
        cin = (cleaned.get('cin') or '').strip()
        if dob:
            today = timezone.now().date()
            age = today.year - dob.year - (
                (today.month, today.day) < (dob.month, dob.day)
            )
            if age >= 18 and not cin:
                self.add_error(
                    'cin',
                    "Le N° CIN est obligatoire pour les majeurs (18 ans et plus)."
                )
            if age < 18 and not cleaned.get('emergency_contact'):
                self.add_error(
                    'emergency_contact',
                    "Pour un mineur, le contact d'urgence (parent/tuteur) est obligatoire."
                )
        return cleaned

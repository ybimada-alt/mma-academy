# MMA Academy — Application Web Django

Application web professionnelle pour **MMA Academy Madagascar**.

## Disciplines
- **MMA** (Mixed Martial Arts)
- **Yoseikan Budo Iarivo**
- **Nihon Budo**

## Fonctionnalités
- Page d'accueil avec logos et menu
- Pages détail de chaque discipline (histoire + galerie)
- Inscription membres (formulaire → validation admin)
- Admin complet :
  - Approuver / refuser les demandes
  - Gérer les écolages (cocher payé / non payé)
  - Gérer les contacts
  - Gérer les contenus et images
- Formulaire de contact
- Design dark moderne et responsive

## Installation rapide

```bash
# 1. Décompresser
unzip mma_academy.zip
cd mma_academy

# 2. Créer un environnement virtuel (recommandé)
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Installer les dépendances
pip install django pillow reportlab

# 4. (Optionnel) Recréer la base si besoin
python manage.py migrate
python manage.py setup_data
python manage.py createsuperuser

# 5. Lancer le serveur
python manage.py runserver
```

Ouvrir : http://127.0.0.1:8000/

## Compte admin par défaut
- **URL** : http://127.0.0.1:8000/admin/
- **Utilisateur** : `admin`
- **Mot de passe** : `admin123`

⚠️ Changez le mot de passe en production !

## Structure
```
mma_academy/
├── config/          # Settings & URLs projet
├── core/            # Accueil, contact, paramètres
├── members/         # Clubs, membres, paiements
├── content/         # Sections & galerie
├── templates/       # Templates HTML
├── static/css/      # Styles
├── media/logos/     # Logos des disciplines
└── manage.py
```

## Admin — Actions utiles
1. **Membres** → cocher les demandes → Action « Approuver » ou « Refuser »
2. **Membres** → cocher → Action « Marquer écolage payé »
3. **Contacts** → remplir téléphone, email, adresse, horaires
4. **Clubs** → modifier histoires et logos
5. **Messages de contact** → lire les messages reçus

Développé pour MMA Academy Madagascar.


## Sécurité (important)

### En local (développement)
```bash
python manage.py runserver
```
DEBUG est activé par défaut.

### En production (site public)
1. Générer une clé secrète :
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```
2. Définir les variables d'environnement Windows (Invite de commandes) :
```text
set DJANGO_SECRET_KEY=votre-cle-secrete-generee
set DJANGO_DEBUG=0
set DJANGO_ALLOWED_HOSTS=votredomaine.mg,www.votredomaine.mg
```
3. Mot de passe admin **fort** (8+ caractères, pas `admin123`)
4. Ne **jamais** exposer `db.sqlite3` ni le dossier projet sur Internet sans HTTPS
5. Faire des **sauvegardes** régulières de `db.sqlite3` et du dossier `media/`

### Protections déjà actives dans le projet
- CSRF (formulaires)
- Cookies de session HttpOnly
- Anti-clickjacking (X-Frame-Options DENY)
- Mots de passe validés (longueur, complexité)
- Admin réservé aux comptes staff
- PDF badges / dossiers : staff uniquement

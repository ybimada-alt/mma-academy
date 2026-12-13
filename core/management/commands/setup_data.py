"""Commande pour initialiser les données de MMA Academy."""
from django.core.management.base import BaseCommand
from django.core.files import File
from pathlib import Path
from members.models import Club, TrainingLocation, TrainingSchedule
from datetime import time
from core.models import SiteSettings, ContactInfo
from content.models import PageSection

BASE = Path(__file__).resolve().parent.parent.parent.parent
LOGOS = BASE / 'media' / 'logos'


class Command(BaseCommand):
    help = 'Initialise les clubs, contenus et paramètres de MMA Academy'

    def handle(self, *args, **options):
        self.stdout.write('Initialisation des données MMA Academy...')

        # Site settings
        settings = SiteSettings.load()
        settings.site_name = 'MMA Academy'
        settings.tagline = 'Mixte Martial Art Madagascar'
        settings.phone = '+261 34 00 000 00'
        settings.email = 'contact@mmaacademy.mg'
        settings.address = 'Antananarivo, Madagascar'
        settings.about_text = (
            "MMA Academy regroupe trois disciplines martiales d'excellence à Madagascar : "
            "le MMA, le Yoseikan Budo Iarivo, le Nihon Budo et la Self Defense Spéciale pour Femmes. Notre mission est de "
            "former des pratiquants complets, disciplinés et respectueux."
        )
        settings.save()
        self.stdout.write(self.style.SUCCESS('✓ Paramètres du site'))

        # Contact (fiche unique pk=1)
        contact = ContactInfo.load()
        contact.title = 'Contactez MMA Academy'
        contact.phone = '+261 34 00 000 00'
        contact.email = 'contact@mmaacademy.mg'
        contact.address = 'Centre Aska, Lot IVM 116 KL Antezanafovoany\n101 Antananarivo, Madagascar'
        contact.hours = 'Lundi – Vendredi : 17h – 21h\nSamedi : 9h – 12h & 15h – 18h\nDimanche : Fermé'
        contact.extra_info = "Pour toute inscription ou renseignement, n'hésitez pas à nous contacter ou à remplir le formulaire."
        contact.is_active = True
        contact.save()
        self.stdout.write(self.style.SUCCESS('✓ Contact'))

        # Clubs
        clubs_data = [
            {
                'name': 'MMA',
                'slug': 'mma',
                'short_description': 'Mixed Martial Arts — Le combat libre moderne, striking & grappling.',
                'color_primary': '#c41e3a',
                'order': 1,
                'logo_file': 'MMA M.jpeg',
                'history': """Le Mixed Martial Arts (MMA), ou arts martiaux mixtes, est un sport de combat de contact complet qui combine des techniques de boxe, de wrestling, de judo, de jiu-jitsu brésilien, de Muay Thai, de karaté et de nombreuses autres disciplines.

Ses racines remontent à l'Antiquité grecque avec le pankration, introduit aux Jeux Olympiques en 648 av. J.-C. Ce sport brutal combinait boxe et lutte avec très peu de règles.

Au XXe siècle, le MMA moderne émerge au Brésil à travers le « vale tudo » (tout est permis), popularisé par la famille Gracie et le développement du jiu-jitsu brésilien. Au Japon, le shoot wrestling des années 1970-80 (Shooto, Pancrase) contribue également à l'essor du combat libre.

En 1993, l'Ultimate Fighting Championship (UFC) est fondé à Denver. Le premier tournoi, remporté par Royce Gracie grâce au jiu-jitsu brésilien, marque le début de l'ère moderne du MMA. Après des années de controverses, les Unified Rules adoptées en 2000 légitiment le sport.

Aujourd'hui, le MMA est l'un des sports de combat les plus populaires au monde, avec des organisations comme l'UFC, ONE Championship et de nombreuses ligues nationales. À Madagascar, MMA Academy perpétue cette tradition d'excellence en formant des combattants polyvalents, disciplinés et respectueux des valeurs martiales.""",
            },
            {
                'name': 'Yoseikan Budo Iarivo',
                'slug': 'yoseikan',
                'short_description': 'Art martial complet japonais — Ondulation, efficacité et adaptation.',
                'color_primary': '#e85d04',
                'order': 2,
                'logo_file': 'Yoseikan budo iarivo.jpeg',
                'history': """Le Yoseikan Budo (養正館武道) est un art martial japonais complet fondé officiellement en 1975 par le maître Hiroo Mochizuki, fils de Minoru Mochizuki.

Minoru Mochizuki (1907-2003), élève direct de Jigorō Kanō (fondateur du judo) et de Morihei Ueshiba (fondateur de l'aïkido), crée le dojo Yoseikan à Shizuoka en 1931. Il y intègre jujutsu, aïkijujutsu, kobudo, karaté et kenjutsu.

Hiroo Mochizuki, installé en France dès 1957, synthétise ces enseignements avec la boxe, le savate et d'autres sports de combat occidentaux. En 1975, il isole un principe biomécanique commun à toutes les techniques : le mouvement ondulatoire. Ce principe permet d'optimiser la puissance et l'efficacité de chaque geste, à mains nues comme avec armes.

Le Yoseikan Budo est introduit à Madagascar en 1979 par Clark Raharimanantsoa et d'autres pionniers (Hugues Raharimanantsoa, Henri Razafintsalama, Stéphane Jacob…). Le fondateur Hiroo Mochizuki lui-même est venu enseigner sur l'île. Aujourd'hui, plusieurs clubs actifs existent à Antananarivo, affiliés à la Fédération malgache de karaté et à la World Yoseikan Federation.

Yoseikan Budo Iarivo perpétue cette lignée d'excellence : frappe, projection, contrôle au sol et armes, dans un esprit d'adaptation, de respect et de recherche permanente.""",
            },
            {
                'name': 'Nihon Budo',
                'slug': 'nihon',
                'short_description': 'La voie martiale japonaise — Corps, esprit et perfection du caractère.',
                'color_primary': '#c9a227',
                'order': 3,
                'logo_file': 'Nihon Budo.jpeg',
                'history': """Le Nihon Budō (日本武道), littéralement « la voie martiale japonaise », désigne l'ensemble des arts martiaux modernes du Japon. Le caractère « bu » (武) signifie « arrêter la violence », et « dō » (道) signifie « la voie » — indiquant une voie de développement personnel plutôt qu'une simple technique de combat.

Contrairement au bujutsu (techniques de guerre des samouraïs), le budō moderne met l'accent sur la formation du caractère, le respect, la discipline et l'harmonie corps-esprit. Les disciplines classiques du Nihon Budō comprennent le judo, le kendō, le kyūdō, le karaté-dō, l'aïkido, le jukendō et d'autres voies martiales reconnues par le Nippon Budō Kyōgikai.

Le terme budō s'est généralisé à partir de l'ère Meiji (fin XIXe – début XXe siècle), lorsque les anciennes techniques de combat (jutsu) ont été reformulées en « voies » (dō) éducatives et sportives, notamment sous l'influence de Jigorō Kanō.

À Madagascar, Nihon Budo s'inscrit dans cette tradition : transmettre non seulement des techniques efficaces, mais aussi les valeurs d'intégrité, de politesse, de courage et de modestie héritées de la culture martiale japonaise. Le symbole central de notre école rappelle les mon japonais traditionnels, expression d'identité et d'honneur.""",
            },
        ]

        for raw in clubs_data:
            data = dict(raw)
            logo_name = data.pop('logo_file', None)
            club, created = Club.objects.update_or_create(
                slug=data['slug'],
                defaults=data
            )
            if logo_name:
                logo_path = LOGOS / logo_name
                if logo_path.exists() and (created or not club.logo):
                    with open(logo_path, 'rb') as f:
                        club.logo.save(logo_name, File(f), save=True)
            self.stdout.write(self.style.SUCCESS(f'✓ Club : {club.name}'))

        # Nettoyage : une seule entrée par slug + forcer Self Defense Spéciale pour Femmes
        from django.db.models import Count
        for slug in ['mma', 'yoseikan', 'nihon', 'selfdefense']:
            qs = Club.objects.filter(slug=slug).order_by('id')
            if qs.count() > 1:
                keep = qs.first()
                qs.exclude(pk=keep.pk).delete()
        # Supprimer doublons de nom "Self Defense" avec mauvais slug
        Club.objects.filter(name__icontains='Self Defense').exclude(slug='selfdefense').delete()
        Club.objects.update_or_create(
            slug='selfdefense',
            defaults={
                'name': 'Self Defense Spéciale pour Femmes',
                'short_description': 'Self-défense spéciale pour femmes — autonomie, confiance et sécurité.',
                'color_primary': '#9b2d5a',
                'order': 4,
                'women_only': True,
                'is_active': True,
                'history': (
                    "La self-défense pour femmes est un programme dédié exclusivement aux femmes et adolescentes. "
                    "Techniques simples, efficaces et réalistes dans un cadre bienveillant. "
                    "Cours réservé aux femmes uniquement."
                ),
            }
        )

        self.stdout.write(self.style.SUCCESS('✓ Clubs nettoyés (1 Self Defense)'))

        # Page sections
        sections = [
            {
                'section_key': 'home_about',
                'title': 'Notre Mission',
                'content': (
                    "MMA Academy est le centre d'excellence des arts martiaux à Madagascar. "
                    "Nous réunissons sous une même bannière le MMA, le Yoseikan Budo Iarivo, le Nihon Budo et la Self Defense Spéciale pour Femmes, "
                    "pour offrir à chaque pratiquant un parcours complet, structuré et inspirant.\n\n"
                    "Que vous soyez débutant ou compétiteur confirmé, vous trouverez ici un encadrement "
                    "professionnel, des valeurs fortes (discipline, respect, fraternité) et une communauté "
                    "passionnée. Rejoignez-nous et écrivez votre propre histoire martiale."
                ),
            },
        ]
        for s in sections:
            PageSection.objects.update_or_create(
                section_key=s['section_key'],
                defaults={'title': s['title'], 'content': s['content'], 'is_active': True}
            )
        self.stdout.write(self.style.SUCCESS('✓ Sections de contenu'))

        
        # Lieux & Horaires
        loc1, _ = TrainingLocation.objects.update_or_create(
            name="Dojo Centre Aska",
            defaults={
                'address': 'Lot IVM 116 KL Antezanafovoany',
                'city': 'Antananarivo',
                'description': 'Dojo principal — tatamis et ring MMA',
                'phone': '+261 34 00 000 00',
                'is_active': True,
                'order': 1,
            }
        )
        loc2, _ = TrainingLocation.objects.update_or_create(
            name="Dojo Akka Ivandry",
            defaults={
                'address': 'Ivandry',
                'city': 'Antananarivo',
                'description': 'Salle Yoseikan Budo',
                'is_active': True,
                'order': 2,
            }
        )
        clubs_map = {c.slug: c for c in Club.objects.all()}
        if not TrainingSchedule.objects.exists():
            samples = [
                ('mma', loc1, 0, time(18,0), time(20,0), 'all', 'Coach MMA'),
                ('mma', loc1, 2, time(18,0), time(20,0), 'all', 'Coach MMA'),
                ('mma', loc1, 4, time(18,0), time(20,0), 'competition', 'Coach MMA'),
                ('mma', loc1, 5, time(9,0), time(11,0), 'beginner', 'Coach MMA'),
                ('yoseikan', loc2, 1, time(17,30), time(19,30), 'all', ''),
                ('yoseikan', loc2, 3, time(17,30), time(19,30), 'all', ''),
                ('yoseikan', loc2, 5, time(9,0), time(11,0), 'kids', ''),
                ('nihon', loc1, 0, time(16,0), time(17,30), 'all', ''),
                ('nihon', loc1, 2, time(16,0), time(17,30), 'all', ''),
                ('nihon', loc1, 5, time(14,0), time(16,0), 'beginner', ''),
            ]
            for slug, loc, day, start, end, level, coach in samples:
                club = clubs_map.get(slug)
                if club:
                    TrainingSchedule.objects.create(
                        club=club, location=loc, day_of_week=day,
                        start_time=start, end_time=end, level=level,
                        coach_name=coach, is_active=True
                    )
        self.stdout.write(self.style.SUCCESS('✓ Lieux & Horaires'))

        self.stdout.write(self.style.SUCCESS('\n✅ Initialisation terminée avec succès !'))
        self.stdout.write('Connectez-vous à /admin/ pour gérer le site.')

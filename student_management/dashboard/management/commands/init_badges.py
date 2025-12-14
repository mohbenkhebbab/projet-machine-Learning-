"""
Commande Django pour initialiser les badges par défaut
Usage: python manage.py init_badges
"""
from django.core.management.base import BaseCommand
from dashboard.models import Badge


class Command(BaseCommand):
    help = 'Initialise les badges par défaut dans la base de données'

    def handle(self, *args, **options):
        badges_data = [
            {
                'name': 'Premier Pas',
                'description': 'Vous avez obtenu votre premier score!',
                'icon': 'bi-star-fill',
                'color': 'success',
                'criteria': 'Obtenir au moins un score d\'examen'
            },
            {
                'name': 'Excellent Étudiant',
                'description': 'Moyenne supérieure à 90%!',
                'icon': 'bi-trophy-fill',
                'color': 'warning',
                'criteria': 'Avoir une moyenne supérieure à 90%'
            },
            {
                'name': 'Présence Parfaite',
                'description': '100% de présence sur les 30 derniers jours!',
                'icon': 'bi-check-circle-fill',
                'color': 'success',
                'criteria': '100% de présence sur 30 jours'
            },
            {
                'name': 'Marathon Pomodoro',
                'description': '50 sessions Pomodoro complétées!',
                'icon': 'bi-hourglass-split',
                'color': 'info',
                'criteria': 'Compléter 50 sessions Pomodoro'
            },
            {
                'name': 'Maître des Objectifs',
                'description': '5 objectifs d\'étude complétés!',
                'icon': 'bi-flag-fill',
                'color': 'primary',
                'criteria': 'Compléter 5 objectifs d\'étude'
            },
        ]

        created_count = 0
        for badge_data in badges_data:
            badge, created = Badge.objects.get_or_create(
                name=badge_data['name'],
                defaults=badge_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Badge créé: {badge.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'→ Badge existant: {badge.name}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n{created_count} nouveau(x) badge(s) créé(s) sur {len(badges_data)} au total.'
            )
        )






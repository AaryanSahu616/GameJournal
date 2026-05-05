import os
import requests
import datetime
from django.core.management.base import BaseCommand
from GameJournalApp.models import Games, Genres, Platforms, Publishers, Developers

class Command(BaseCommand):
    help = 'Fetches game data from the IGDB API and populates the database'

    def handle(self, *args, **options):
        client_id = os.environ.get('IGDB_CLIENT_ID')
        client_secret = os.environ.get('IGDB_CLIENT_SECRET')

        if not client_id or not client_secret or client_id == 'your_client_id_here':
            self.stdout.write(self.style.ERROR('Please set IGDB_CLIENT_ID and IGDB_CLIENT_SECRET in your .env file.'))
            return

        self.stdout.write('Authenticating with Twitch...')
        auth_response = requests.post(
            f'https://id.twitch.tv/oauth2/token?client_id={client_id}&client_secret={client_secret}&grant_type=client_credentials'
        )

        if auth_response.status_code != 200:
            self.stdout.write(self.style.ERROR('Failed to authenticate. Please check your Client ID and Secret.'))
            return

        access_token = auth_response.json()['access_token']
        self.stdout.write(self.style.SUCCESS('Successfully authenticated!'))

        headers = {
            'Client-ID': client_id,
            'Authorization': f'Bearer {access_token}',
            'Accept': 'application/json'
        }

        # Apicalypse query
        query = """
            fields name,summary,first_release_date,total_rating,genres.name,platforms.name,involved_companies.company.name,involved_companies.publisher,involved_companies.developer,cover.url;
            where total_rating != null & first_release_date != null & summary != null & cover != null;
            sort total_rating desc;
            limit 50;
        """

        self.stdout.write('Fetching games from IGDB...')
        response = requests.post('https://api.igdb.com/v4/games', headers=headers, data=query)

        if response.status_code != 200:
            self.stdout.write(self.style.ERROR(f'Failed to fetch data: {response.text}'))
            return

        games_data = response.json()
        self.stdout.write(f'Found {len(games_data)} games. Populating database...')

        count = 0
        for game_data in games_data:
            # Parse basic data
            title = game_data.get('name', 'Unknown Title')
            summary = game_data.get('summary', '')
            # Convert timestamp to date
            release_date = datetime.date.fromtimestamp(game_data['first_release_date']) if 'first_release_date' in game_data else datetime.date.today()
            rating = min(game_data.get('total_rating', 0) / 10.0, 10.0) # Convert 100 scale to 10 scale if needed, though models max_digits=3. Let's just put the raw value divided by 10 (so max 10.0).

            # Handle cover image
            cover_url = ''
            if 'cover' in game_data and 'url' in game_data['cover']:
                # IGDB gives URLs starting with // and usually t_thumb. We want a larger image.
                raw_url = game_data['cover']['url']
                if raw_url.startswith('//'):
                    raw_url = 'https:' + raw_url
                cover_url = raw_url.replace('t_thumb', 't_cover_big')

            # Find developer and publisher
            pub_obj = None
            dev_obj = None
            for company in game_data.get('involved_companies', []):
                comp_info = company.get('company', {})
                comp_name = comp_info.get('name')
                if not comp_name:
                    continue

                if company.get('publisher') and not pub_obj:
                    pub_obj, _ = Publishers.objects.get_or_create(name=comp_name, defaults={'description': 'Imported from IGDB', 'website': 'https://igdb.com'})
                if company.get('developer') and not dev_obj:
                    dev_obj, _ = Developers.objects.get_or_create(name=comp_name, defaults={'description': 'Imported from IGDB', 'website': 'https://igdb.com'})

            # Create or update the Game
            game_obj, created = Games.objects.update_or_create(
                title=title,
                defaults={
                    'description': summary,
                    'release_date': release_date,
                    'rating': rating,
                    'publisher': pub_obj,
                    'developer': dev_obj,
                    'cover_url': cover_url
                }
            )

            if created:
                count += 1
                # Add many-to-many fields
                for genre in game_data.get('genres', []):
                    g_obj, _ = Genres.objects.get_or_create(name=genre['name'], defaults={'description': 'Imported from IGDB'})
                    game_obj.genre.add(g_obj)

                for platform in game_data.get('platforms', []):
                    p_obj, _ = Platforms.objects.get_or_create(name=platform['name'], defaults={'description': 'Imported from IGDB'})
                    game_obj.platforms.add(p_obj)

        self.stdout.write(self.style.SUCCESS(f'Successfully added {count} new games to the database!'))

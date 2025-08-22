import time
import requests
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from movies.models import Movie, Author, Origin
from movies.utils import tmdb_get, normalize_movie, normalize_person

# Command ---

class Command(BaseCommand):
    help = "Importe un ou plusieurs films depuis TMDb (et leurs auteurs)."

    # Args ---

    def add_arguments(self, parser):
        g = parser.add_mutually_exclusive_group(required=True)
        g.add_argument("--query", help="Recherche de films par mots-clés (ex: 'Inception').")
        g.add_argument("--movie-id", type=int, help="Importer un film par son ID TMDb (ex: 27205).")

        parser.add_argument("--year", type=int, help="Filtrer par année de sortie (avec --query).")
        parser.add_argument("--limit", type=int, default=1, help="Nombre max de films à importer (défaut: 1).")
        parser.add_argument("--dry-run", action="store_true", help="N'écrit rien en base, affiche seulement.")
        parser.add_argument("--verbose", action="store_true", help="Affiche plus de détails.")

        # Politesse API
        parser.add_argument("--sleep", type=float, default=0.25, help="Pause en secondes entre appels API (défaut 0.25).")

    # Coeur Command ---

    def handle(self, *args, **opts):
        dry = opts["dry_run"]
        verbose = opts["verbose"]
        limit = opts["limit"]
        sleep = opts["sleep"]

        if opts.get("movie_id"):
            movies = [self.fetch_movie_by_id(opts["movie_id"], verbose=verbose)]
        else:
            movies = self.search_movies(opts["query"], year=opts.get("year"), limit=limit, verbose=verbose)

        imported = 0
        for m in movies:
            time.sleep(sleep)
            if not m:
                continue
            if dry:
                self.stdout.write(self.style.NOTICE(f"[DRY] {m.get('title')} (TMDb #{m.get('id')})"))
                continue

            with transaction.atomic():
                movie = self.upsert_movie(m, verbose=verbose)
                # Récupérer le casting/équipe pour les auteurs
                credits = tmdb_get(f"/movie/{m['id']}/credits")
                author_ids = self.extract_authors(credits, verbose=verbose)
                if author_ids:
                    movie.authors.set(author_ids)
                imported += 1

            self.stdout.write(self.style.SUCCESS(f"Importé: {movie.title} (id={movie.id}, tmdb={movie.tmdb_id})"))

        self.stdout.write(self.style.SUCCESS(f"Terminé. {imported} film(s) importé(s)."))

    #  Helpers ---

    def search_movies(self, query, year=None, limit=1, verbose=False):
        """
        Recherche movie par mots
        """
        params = {"query": query}
        if year:
            params["year"] = year
        data = tmdb_get("/search/movie", params=params)
        results = data.get("results") or []
        if verbose:
            self.stdout.write(f"Trouvés {len(results)} résultats pour '{query}' (year={year}).")
        return results[:limit]

    def fetch_movie_by_id(self, movie_id, verbose=False):
        """
        Récupère movie par id TMDb
        """
        try:
            data = tmdb_get(f"/movie/{movie_id}")
            if verbose:
                self.stdout.write(f"Film TMDb #{movie_id} : {data.get('title')}")
            return data
        except requests.HTTPError as e:
            raise CommandError(f"TMDb /movie/{movie_id} erreur: {e}")

    def upsert_movie(self, movie_data, verbose=False):
        """
        Ajoute un movie au model
        """
        mapped = normalize_movie(movie_data)
        tmdb_id = mapped.pop("tmdb_id")
        # update_or_create par tmdb_id
        movie, created = Movie.objects.update_or_create(
            tmdb_id=tmdb_id,
            defaults=mapped
        )
        if created and verbose:
            self.stdout.write(f"Créé Movie: {movie.title}")
        elif verbose:
            self.stdout.write(f"Mis à jour Movie: {movie.title}")
        return movie

    def extract_authors(self, credits, verbose=False):
        """
        Retourne une liste d'IDs d'auteurs (Author.id) à lier au film :
        - Réalisateurs (job='Director')
        - Scénaristes (department='Writing' ou job contenant 'Writer')
        """
        author_ids = []
        crew = credits.get("crew") or []
        # Sélectionner réalisateurs + scénaristes
        selected = [c for c in crew if (c.get("job") == "Director") or (c.get("department") == "Writing") or ("Writer" in (c.get("job") or ""))]

        for person in selected:
            a = self.upsert_author(person, verbose=verbose)
            author_ids.append(a.id)
        return author_ids

    def upsert_author(self, person, verbose=False):
        """
        Ajoute un author au model
        """
        mapped = normalize_person(person)
        tmdb_id = mapped.pop("tmdb_id")
        author, created = Author.objects.update_or_create(
            tmdb_id=tmdb_id,
            defaults={**mapped, "origin": Origin.TMDB}
        )
        if created and verbose:
            self.stdout.write(f"Créé Author: {author.name}")
        elif verbose:
            self.stdout.write(f"Mis à jour Author: {author.name}")
        return author


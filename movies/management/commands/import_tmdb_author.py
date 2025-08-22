import time
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from movies.models import Author
from movies.utils import tmdb_get, normalize_person

# Command ---

class Command(BaseCommand):
    help = "Importe un auteur (Author) depuis TMDb (par id personne ou recherche)."

    # Args ---

    def add_arguments(self, parser):
        g = parser.add_mutually_exclusive_group(required=True)
        g.add_argument("--person-id", type=int, help="ID TMDb de la personne (ex: 525).")
        g.add_argument("--query", help="Recherche de personne par nom (ex: 'Christopher Nolan').")

        parser.add_argument("--limit", type=int, default=1, help="Nombre maximum de personnes à importer en mode --query (défaut 1).")
        parser.add_argument("--dry-run", action="store_true", help="N'écrit rien en base, affiche seulement.")
        parser.add_argument("--verbose", action="store_true")

        # Politesse API
        parser.add_argument("--sleep", type=float, default=0.25, help="Pause en secondes entre appels API (défaut 0.25).")

    # Coeur Command ---

    def handle(self, *args, **opts):
        dry = opts["dry_run"]
        verbose = opts["verbose"]
        limit = opts["limit"]
        sleep = opts["sleep"]

        if opts.get("person_id"):
            persons = [ self.fetch_person_by_id(opts["person_id"], verbose=verbose) ]
        else:
            persons = self.search_persons(opts["query"], limit=opts["limit"], verbose=verbose)

        imported = 0
        for p in persons:
            time.sleep(sleep)
            if not p:
                continue

            if dry:
                self.stdout.write(self.style.NOTICE(f"[DRY] {p.get('name')} (TMDb #{p.get('id')})"))
                continue

            with transaction.atomic():
                author = self.upsert_author_person(p, verbose=verbose)
                self.stdout.write(self.style.SUCCESS(f"Importé: {author.name} (id={author.id}, tmdb={author.tmdb_id})"))
            imported += 1

        self.stdout.write(self.style.SUCCESS(f"Terminé. {imported} auteur(s) importé(s)."))

    # Helpers ---

    def fetch_person_by_id(self, person_id, verbose=False):
        """
        Récupère author par id TMDb
        """
        data = tmdb_get(f"/person/{person_id}")
        if verbose:
            self.stdout.write(f"Person TMDb #{person_id}: {data.get('name')}")
        return data

    def search_persons(self, query, limit=1, verbose=False):
        """
        Recherche author par nom
        """
        data = tmdb_get("/search/person", {"query": query})
        results = (data.get("results") or [])[:limit]
        if verbose:
            self.stdout.write(f"Trouvées {len(results)} personnes pour '{query}'.")
        persons_full = []
        for r in results:
            persons_full.append(self.fetch_person_by_id(r["id"], verbose=verbose))
        return persons_full

    def upsert_author_person(self, person_full, verbose=False):
        """
        Ajoute un author au model
        """
        mapped = normalize_person(person_full)
        tmdb_id = mapped.pop("tmdb_id")
        author, created = Author.objects.update_or_create(
            tmdb_id=tmdb_id,
            defaults=mapped
        )
        if created and verbose:
            self.stdout.write(f"Créé Author: {author.name}")
        elif verbose:
            self.stdout.write(f"Mis à jour Author: {author.name}")
        return author

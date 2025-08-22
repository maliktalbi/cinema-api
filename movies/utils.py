import time
import requests
from django.core.management.base import CommandError
from django.conf import settings
from .models import Origin, MovieStatus

API = settings.TMDB_BASE_URL
API_KEY = settings.TMDB_API_KEY

def tmdb_get(path, params=None):
    """
    Appel API TMDb
    """
    if not API_KEY:
        raise CommandError("TMDB_API_KEY manquant (variable d'environnement).")
    params = params or {}
    params["api_key"] = API_KEY
    params.setdefault("language", "fr-FR")
    url = f"{API}{path}"
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    return r.json()

def normalize_movie(movie):
    """
    Mappe les champs TMDb pour Movie
    """
    title = movie.get("title") or movie.get("name") or ""
    return dict(
        tmdb_id=movie.get("id"),
        title=title,
        description=movie.get("overview") or "",
        release_date=(movie.get("release_date") or None),
        origin=Origin.TMDB,
        status=MovieStatus.RELEASED if (movie.get("release_date") or "") <= time.strftime("%Y-%m-%d") else MovieStatus.DRAFT,
    )

def normalize_person(person):
    """
    Mappe les champs TMDb pour Author plus complet
    """
    return dict(
        tmdb_id = person.get("id"),
        name    = person.get("name") or "",
        birth_date = (person.get("birthday") or None),
        origin  = Origin.TMDB,
    )
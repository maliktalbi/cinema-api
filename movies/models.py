from django.core.validators import MinValueValidator, MaxValueValidator

from django.conf import settings
from django.db import models


# Enumérations ---

class Origin(models.TextChoices):
    """D'où vient la donnée : saisie par l'admin ou importée TMDb ?"""
    ADMIN = "ADMIN", "Admin"
    TMDB  = "TMDB",  "TMDb"

class MovieStatus(models.TextChoices):
    """État de vie du film (pour filtrer/organiser)."""
    DRAFT    = "DRAFT", "Brouillon"
    RELEASED = "RELEASED", "Sorti"
    ARCHIVED = "ARCHIVED", "Archivé"

class MovieEvaluation(models.IntegerChoices):
    """Appréciation éditoriale (1 à 5). Distincte des notes des spectateurs."""
    VERY_BAD = 1, "Très mauvais"
    BAD      = 2, "Mauvais"
    OK       = 3, "Moyen"
    GOOD     = 4, "Bon"
    EXCELLENT= 5, "Excellent"


# Tables ---

class Author(models.Model):
    """
    Auteur (réalisateur, scénariste, etc.).
    """
    name = models.CharField(max_length=255)
    email = models.EmailField(blank=True, null=True)
    birth_date = models.DateField(blank=True, null=True)
    origin = models.CharField(
        max_length=10,
        choices=Origin.choices,
        default=Origin.ADMIN,
        help_text="Source de la donnée (saisie admin ou import TMDb).",
    )
    tmdb_id = models.PositiveIntegerField(blank=True, null=True, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Movie(models.Model):
    """
    Film. Peut avoir plusieurs auteurs (ManyToMany).
    """
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    release_date = models.DateField(blank=True, null=True)

    authors = models.ManyToManyField(Author, related_name="movies", blank=True)

    evaluation = models.IntegerField(
        choices=MovieEvaluation.choices,
        blank=True, null=True
    )

    status = models.CharField(
        max_length=10,
        choices=MovieStatus.choices,
        default=MovieStatus.DRAFT,
    )

    origin = models.CharField(
        max_length=10,
        choices=Origin.choices,
        default=Origin.ADMIN,
        help_text="Source de la donnée (saisie admin ou import TMDb).",
    )
    tmdb_id = models.PositiveIntegerField(blank=True, null=True, unique=True)

    class Meta:
        ordering = ["-release_date", "title"]  # récents d'abord

    def __str__(self):
        return self.title


# Notations ---

class MovieRating(models.Model):
    """
    Note attribuée par un spectateur à un film.
    Unique par (user, movie).
    """
    spectator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="movie_ratings"
    )
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="ratings"
    )
    score = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])

    class Meta:
        unique_together = ("spectator", "movie")


class AuthorRating(models.Model):
    """
    Note attribuée par un spectateur à un auteur.
    Unique par (user, author).
    """
    spectator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="author_ratings"
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="ratings"
    )
    score = models.PositiveSmallIntegerField()

    class Meta:
        unique_together = ("spectator", "author")


# Favoris ---

class FavoriteMovie(models.Model):
    """
    Films favoris pour spectateur.
    Unique par (user, film).
    """
    spectator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorite_movies"
    )
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="favorited_by"
    )

    class Meta:
        unique_together = ("spectator", "movie")


class FavoriteAuthor(models.Model):
    """
    Auteurs en favoris pour spectateur.
    Unique par (user, author).
    """
    spectator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorite_authors"
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="favorited_by"
    )

    class Meta:
        unique_together = ("spectator", "author")

from django.contrib import admin
from django.db.models import Count
from .models import (
    Movie, Author, MovieRating, AuthorRating,
    FavoriteMovie, FavoriteAuthor,
    MovieStatus, MovieEvaluation, Origin
)

# Inlines ---

class MovieRatingInline(admin.TabularInline):
    """
    Inline des note des spectateurs sur un film.
    """
    model = MovieRating
    extra = 0

class AuthorRatingInline(admin.TabularInline):
    """
    Inline des note des spectateurs sur un auteur.
    """
    model = AuthorRating
    extra = 0

class MovieAuthorsInline(admin.TabularInline):
    """
    Inline des films liés à l'auteur.
    """
    model = Movie.authors.through
    extra = 0
    verbose_name = "Movie"
    verbose_name_plural = "Movies"

# Filtres ---

class HasMoviesFilter(admin.SimpleListFilter):
    """
    Filtrer les auteurs selon qu'ils aient au moins un film.
    """
    title = "a au moins un film"
    parameter_name = "has_movies"

    def lookups(self, request, model_admin):
        return (("yes", "Oui"), ("no", "Non"))

    def queryset(self, request, queryset):
        
        qs = queryset.annotate(_movies_count=Count("movies"))
        val = self.value()
        if val == "yes":
            return qs.filter(_movies_count__gt=0)
        if val == "no":
            return qs.filter(_movies_count=0)
        return queryset

#  Class ---

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "release_date", "evaluation", "status", "origin")
    list_filter = (
        ("release_date", admin.DateFieldListFilter),
        "evaluation", "status", "origin",
    )
    search_fields = ("title", "description")
    filter_horizontal = ("authors",)
    inlines = [MovieRatingInline]
    ordering = ("-release_date", "title")

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "birth_date", "movie_count", "origin")
    list_filter = ("origin", HasMoviesFilter)
    search_fields = ("name", "email")
    inlines = [AuthorRatingInline, MovieAuthorsInline]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(_movie_count=Count("movies"))

    @admin.display(ordering="_movie_count", description="Nb films")
    def movie_count(self, obj):
        return obj._movie_count
    
@admin.register(MovieRating)
class MovieRatingAdmin(admin.ModelAdmin):
    list_display = ("spectator", "movie", "score")
    list_filter = ("score",)
    search_fields = ("spectator__username", "movie__title")

@admin.register(AuthorRating)
class AuthorRatingAdmin(admin.ModelAdmin):
    list_display = ("spectator", "author", "score")
    list_filter = ("score",)
    search_fields = ("spectator__username", "author__name")

@admin.register(FavoriteMovie)
class FavoriteMovieAdmin(admin.ModelAdmin):
    list_display = ("spectator", "movie")
    search_fields = ("spectator__username", "movie__title")

@admin.register(FavoriteAuthor)
class FavoriteAuthorAdmin(admin.ModelAdmin):
    list_display = ("spectator", "author")
    search_fields = ("spectator__username", "author__name")

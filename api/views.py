from django.db.models import Count
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from movies.models import (
    Movie, Author,
    FavoriteMovie, FavoriteAuthor,
    MovieRating, AuthorRating
)
from .serializers import (
    MovieSerializer, MovieMiniSerializer,
    AuthorMiniSerializer, AuthorDetailSerializer
)

class MovieViewSet(viewsets.ModelViewSet):
    """
    /api/movies/
    /api/movies/{id}/
    Lecture publique, écriture sous JWT.
    Filtres: ?year=2024
    """
    queryset = Movie.objects.all().prefetch_related("authors")
    serializer_class = MovieSerializer

    def get_permissions(self):
        #api/movies/
        if self.action == "list":
            # La liste est publique
            if self.request.query_params.get("year"):
                return [permissions.IsAuthenticated()]
            return [permissions.AllowAny()]
        if self.action == "retrieve":
            #/api/movies/<id>
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()
        year = self.request.query_params.get("year")
        if year:
            qs = qs.filter(release_date__year=year)
        return qs


class AuthorViewSet(viewsets.ModelViewSet):
    """
    /api/authors/
    /api/authors/{id}/
    - Détail: renvoie aussi la liste de ses films.
    - Suppression refusée si l'auteur a ≥ 1 film.
    Filtres: ?origin=TMDB ; Search: ?search=nom ; Tri: ?ordering=name
    """
    queryset = Author.objects.all()

    # AuthorViewSet
    def get_permissions(self):
        if self.action == "list":
            # api/author/
            return [permissions.AllowAny()]
        if self.action == "retrieve":
            # api/author/<id>
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]

    def get_serializer_class(self):
        return AuthorDetailSerializer if self.action == "retrieve" else AuthorMiniSerializer

    def destroy(self, request, *args, **kwargs):
        """
        Bloque la suppression si l'auteur a au moins 1 film.
        """
        author = self.get_object()
        if author.movies.exists():
            return Response(
                {"detail": "Impossible de supprimer un auteur ayant des films."},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)


class MeViewSet(viewsets.ViewSet):
    """
    Ensemble d'actions "mon compte" (JWT requis):
    - GET    /api/me/favorites/movies/          → mes films favoris
    - POST   /api/me/favorites/movies/{id}/     → ajouter un favori
    - DELETE /api/me/favorites/movies/{id}/     → retirer un favori
    - GET    /api/me/favorites/authors/         → mes auteurs favoris
    - POST   /api/me/favorites/authors/{id}/    → ajouter un favori auteur
    - DELETE /api/me/favorites/authors/{id}/    → retirer un favori auteur
    - POST   /api/me/ratings/movies/{id}/       → noter un film (score)
    - POST   /api/me/ratings/authors/{id}/      → noter un auteur (score)
    """
    permission_classes = [permissions.IsAuthenticated]

    # Films Favoris ---
    @action(detail=False, methods=["get"], url_path="favorites/movies")
    def list_favorite_movies(self, request):
        """
        Lister les films favoris du spectateur
        """
        movies = Movie.objects.filter(favorited_by__spectator=request.user)
        return Response(MovieMiniSerializer(movies, many=True).data)

    @action(detail=False, methods=["post", "delete"], url_path=r"favorites/movies/(?P<movie_id>\d+)")
    def favorite_movie(self, request, movie_id=None):
        """
        Ajouter ou Supprimer un film favori au spectateur
        """
        if request.method.lower() == "post":
            FavoriteMovie.objects.get_or_create(spectator=request.user, movie_id=movie_id)
            return Response(status=status.HTTP_204_NO_CONTENT)
        deleted, _ = FavoriteMovie.objects.filter(spectator=request.user, movie_id=movie_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT if deleted else status.HTTP_404_NOT_FOUND)

    # Autheurs Favoris ---
    @action(detail=False, methods=["get"], url_path="favorites/authors")
    def list_favorite_authors(self, request):
        """
        Lister les autheurs favoris du spectateur
        """
        authors = Author.objects.filter(favorited_by__spectator=request.user)
        return Response(AuthorMiniSerializer(authors, many=True).data)

    @action(detail=False, methods=["post", "delete"], url_path=r"favorites/authors/(?P<author_id>\d+)")
    def favorite_author(self, request, author_id=None):
        """
        Ajouter ou Supprimer un autheur favori au spectateur
        """
        if request.method.lower() == "post":
            FavoriteAuthor.objects.get_or_create(spectator=request.user, author_id=author_id)
            return Response(status=status.HTTP_201_CREATED)
        deleted, _ = FavoriteAuthor.objects.filter(spectator=request.user, author_id=author_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT if deleted else status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=["delete"], url_path=r"favorites/authors/(?P<author_id>\d+)")
    def remove_favorite_author(self, request, author_id=None):
        """
        Supprimer un autheur favori au spectateur
        """
        FavoriteAuthor.objects.filter(spectator=request.user, author_id=author_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    # Notation ---
    @action(detail=False, methods=["post"], url_path=r"ratings/movies/(?P<movie_id>\d+)")
    def rate_movie(self, request, movie_id=None):
        """
        Ajoute ou modifie la note donnée à un film par le spectateur
        """
        try:
            score = int(request.data.get("score"))
        except (TypeError, ValueError):
            return Response({"detail": "score doit être un entier."}, status=400)

        if not (1 <= score <= 10):
            return Response({"detail": "score doit être entre 1 et 10."}, status=400)

        obj, _ = MovieRating.objects.update_or_create(
            spectator=request.user, movie_id=movie_id, defaults={"score": score}
        )
        return Response({"movie": obj.movie_id, "score": obj.score})

    @action(detail=False, methods=["post"], url_path=r"ratings/authors/(?P<author_id>\d+)")
    def rate_author(self, request, author_id=None):
        """
        Ajoute ou modifie la note donnée à un autheur par le spectateur
        """
        try:
            score = int(request.data.get("score"))
        except (TypeError, ValueError):
            return Response({"detail": "score doit être un entier."}, status=400)

        if not (1 <= score <= 10):
            return Response({"detail": "score doit être entre 1 et 10."}, status=400)

        obj, _ = AuthorRating.objects.update_or_create(
            spectator=request.user, author_id=author_id, defaults={"score": score}
        )
        return Response({"author": obj.author_id, "score": obj.score})

from rest_framework import serializers
from movies.models import Author, Movie

class AuthorMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "name", "email", "birth_date", "origin"]

class MovieMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ["id", "title", "release_date", "evaluation", "status", "origin"]

class MovieSerializer(serializers.ModelSerializer):
    authors = AuthorMiniSerializer(many=True, read_only=True)
    class Meta:
        model = Movie
        fields = ["id", "title", "description", "release_date",
                  "authors", "evaluation", "status", "origin"]

class AuthorDetailSerializer(serializers.ModelSerializer):
    movies = MovieMiniSerializer(many=True, read_only=True)
    class Meta:
        model = Author
        fields = ["id", "name", "email", "birth_date", "origin", "movies"]

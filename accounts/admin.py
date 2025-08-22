from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Spectator
from movies.models import FavoriteMovie, FavoriteAuthor

# Inlines ---

class FavoriteMovieInline(admin.TabularInline):
    """Films favoris pour un spectateur"""
    model = FavoriteMovie
    extra = 0
    autocomplete_fields = ("movie",)

class FavoriteAuthorInline(admin.TabularInline):
    """Autheur favoris pour un spectateur"""
    model = FavoriteAuthor
    extra = 0
    autocomplete_fields = ("author",)

#  Class ---

@admin.register(Spectator)
class SpectatorAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Profile", {"fields": ("bio", "avatar")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets

    list_display = ("username", "email", "is_staff", "is_active")
    search_fields = ("username", "email")

    inlines = [FavoriteMovieInline, FavoriteAuthorInline]

from django.contrib.auth.models import AbstractUser
from django.db import models

class Spectator(AbstractUser):
    """
    Modèle utilisateur Spectateur.
    """
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    class Meta:
        verbose_name = "Spectator"
        verbose_name_plural = "Spectators"
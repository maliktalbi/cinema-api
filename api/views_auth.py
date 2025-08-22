from rest_framework import generics, serializers, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.models import Spectator

# Inscription (POST /api/auth/register/) ---

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = Spectator
        fields = ["username", "email", "password"]

    def create(self, validated_data):
        pwd = validated_data.pop("password")
        user = Spectator(**validated_data)
        user.set_password(pwd)
        user.save()
        return user

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

# WhoAmI (GET /api/auth/whoami/) ---

class WhoAmIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        u = request.user  # Spectator authentifié par JWT
        return Response({
            "id": u.id,
            "username": u.username,
            "email": u.email,
        })

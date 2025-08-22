from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenBlacklistView
from .views_auth import RegisterView, WhoAmIView
from .views import MovieViewSet, AuthorViewSet, MeViewSet

router = DefaultRouter()
router.register(r"movies",  MovieViewSet,  basename="movie")
router.register(r"authors", AuthorViewSet, basename="author")
router.register(r"me",      MeViewSet,     basename="me")

urlpatterns = [
    #views_auth
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/logout/", TokenBlacklistView.as_view(), name="token_blacklist"),
    path("auth/whoami/", WhoAmIView.as_view(), name="whoami"),

    #views API REST
    path("", include(router.urls)),
]
# Cinema API (Django + PostgreSQL + Docker)

Ce projet est une API REST pour gérer des films et auteurs, basée sur **Django Rest Framework**.
Les données peuvent être importées depuis **TMDb** (The Movie Database).
L'authentification est gérée via **JWT (JSON Web Tokens)**.

## Prérequis

* Docker et Docker compose
* Cloner le repo :
```bash
git clone https://github.com/maliktalbi/cinema-api.git
cd cinema
```
* Créer un fichier .env à la racine ou renommer le .env.example (exemple ci-dessous) :
```ini
DJANGO_DEBUG=1
DJANGO_SECRET_KEY=changeme
TMDB_API_KEY=changeme
```

## Lancer le Projet

```bash
docker compose up --build
```
* L’API est disponible sur : http://127.0.0.1:8000/
* L’admin Django est accessible sur : http://127.0.0.1:8000/admin/

Pour créer un superuser dans le conteneur :
```bash
docker compose exec web python manage.py createsuperuser
```

## Authentification JWT

* Obtenir un token :
```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/ \
     -H "Content-Type: application/json" \
     -d '{"username": "monuser", "password": "monpass"}'
```
Réponse :
```bash
{
  "refresh": "<refresh_token>",
  "access": "<access_token>"
}
```
* Tester le token :
```bash
curl -H "Authorization: Bearer <access_token>" \
     http://127.0.0.1:8000/api/auth/whoami/

```

## Endpoints disponibles

### Public
* GET /api/movies/ → Liste des films
* GET /api/authors/ → Liste des auteurs

### Protégé (JWT requis)
* GET /api/movies/?year=YYYY → Liste des films d’une année
* GET /api/movies/{id}/ → Détails d’un film
* GET /api/authors/{id}/ → Détails d’un auteur
* POST /api/movies/ → Créer un film
* PUT /api/movies/{id}/ → Modifier un film
* DELETE /api/movies/{id}/ → Supprimer un film

### Endpoints liés à l’utilisateur connecté
* GET /api/auth/whoami/ → Infos sur le user courant
* POST /api/me/favorites/movies/{id}/ → Ajouter un film aux favoris
* POST /api/me/ratings/movies/{id}/ → Noter un film (body: { "score": <int> })

## Importer depuis TMDb

Des commandes Django permettent d’enrichir la base avec des données **TMDb** :

* Importer un film par son ID TMDb :
```bash
docker compose exec web python manage.py import_tmdb_movie --movie-id <tmdb_id>
```
Exemple :
```bash
docker compose exec web python manage.py import_tmdb_movie --movie-id 27205
# => importe "Inception"
```

* Importer un auteur (acteur/réalisateur) par son ID TMDb :
```bash
docker compose exec web python manage.py import_tmdb_author --person-id <tmdb_id>
```
Exemple :
```bash
docker compose exec web python manage.py import_tmdb_author --person-id 525
# => importe Christopher Nolan
```
FROM python:3.12-slim

# Systèmes nécessaires (compilation psycopg si besoin)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose port
EXPOSE 8000

# Démarrage: migrations + collectstatic + gunicorn
CMD ["/bin/sh","-c","python manage.py migrate \
  && python manage.py collectstatic --noinput \
  && gunicorn cinema.wsgi:application --bind 0.0.0.0:8000 --workers 3"]

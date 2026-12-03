# Déploiement Docker

1. Copiez `.env.example` vers `.env`.
2. Remplacez `DJANGO_SECRET_KEY` et `POSTGRES_PASSWORD` par des valeurs fortes et privées.
3. Lancez les services :

   ```sh
   docker compose up --build
   ```

Compose attend que PostgreSQL soit prêt, applique les migrations, collecte les fichiers statiques et démarre Gunicorn. L'application est publiée sur `http://localhost:8000/`. Les données PostgreSQL et les téléversements sont conservés dans des volumes Docker.

Créez un superviseur initial dans un autre terminal :

```sh
docker compose exec web python manage.py createsuperuser
```

## Lancement local sans Docker

En développement, SQLite est utilisé par défaut. Appliquez les migrations avant d'ouvrir l'application ou d'essayer de vous connecter :

```powershell
python manage.py migrate
python manage.py runserver
```

Si Django affiche des migrations non appliquées ou une erreur `no such table: app_user`, arrêtez le serveur, exécutez `python manage.py migrate`, puis relancez-le.

Pour générer le site MkDocs localement :

```sh
mkdocs build --strict
```

Le site généré se trouve dans `site/`.

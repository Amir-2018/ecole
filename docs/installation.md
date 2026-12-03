# Installation

## Prérequis

- Python 3.12 ou ultérieur.
- PostgreSQL 15 ou ultérieur si vous n'utilisez pas SQLite.
- Les dépendances de `requirements.txt`.

## Environnement local

Depuis la racine du projet :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py runserver
```

Le projet utilise SQLite par défaut pour le développement local. Pour PostgreSQL, configurez `DB_ENGINE=django.db.backends.postgresql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` et `DB_PORT` dans `.env`. Ne publiez jamais ce fichier.

L'interface web est disponible à `http://127.0.0.1:8000/`. Les routes API sont sous `/api/`. Créez un superviseur initial avec `python manage.py createsuperuser`; ce compte peut attribuer le rôle `admin` depuis `/admin/`.

## Migrations

Les migrations créent les utilisateurs, les écoles et leurs documents. La migration des écoles charge des exemples de départ.

```powershell
python manage.py makemigrations
python manage.py migrate
```

`makemigrations` ne doit créer aucun nouveau fichier après les changements suivis par le projet.

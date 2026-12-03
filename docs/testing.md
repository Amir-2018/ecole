# Tests et validation

Les tests utilisent le runner intégré à Django et une base SQLite de test :

```powershell
python manage.py test app.tests
```

Ils couvrent l'inscription, le hachage des mots de passe, la connexion JWT et la déconnexion, l'upload et la lecture des photos de profil et d'école, les permissions et opérations CRUD des écoles, ainsi que l'upload et le téléchargement authentifié des documents.

Vérifications complémentaires :

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
mkdocs build --strict
```

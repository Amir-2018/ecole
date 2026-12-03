# Fonctionnalités

## Authentification

L'inscription publique crée uniquement des comptes `user`. Les mots de passe sont stockés avec les mécanismes de hachage de Django. Les comptes `admin` sont attribués par un superviseur dans l'interface Django `/admin/`.

| Méthode | Route | Fonction |
| --- | --- | --- |
| `POST` | `/api/register/` | Créer un compte (`username`, `name`, `lastname`, `email`, `password`, `profile_image` facultatif) |
| `POST` | `/api/login/` | Obtenir les jetons `access` et `refresh` |
| `POST` | `/api/logout/` | Révoquer le jeton `refresh` (authentification Bearer requise) |
| `GET` | `/api/profile/` | Consulter le profil (authentification Bearer requise) |

Après connexion, les jetons sont renvoyés avec les champs publics du compte; le mot de passe n'est jamais sérialisé.
La page d'inscription et l'API acceptent une photo de profil JPG, PNG ou WEBP de 5 Mo maximum. Pour envoyer une photo à l'API, utilisez `multipart/form-data`; l'inscription JSON sans photo reste disponible. Les images téléversées sont servies par une route limitée aux dossiers d'images; les documents d'école restent accessibles uniquement via leur route de téléchargement authentifiée.

## Écoles

Une école comprend un nom, une adresse, une ville, les niveaux scolaires, le nombre d'élèves et une photo facultative (JPG, PNG ou WEBP, 5 Mo maximum). Les utilisateurs authentifiés consultent `/schools/` et voient les mêmes fiches en lecture seule. Les administrateurs disposent d'un lien latéral vers `/schools/manage/`, où ils peuvent ajouter, modifier ou supprimer les écoles. Les suppressions utilisent une requête POST protégée par CSRF.

### Organisation du CRUD

Le CRUD suit les couches de l'application : `app/models/school.py` définit les modèles, `app/interfaces/school_interface.py` le contrat d'accès, `app/services/school_service.py` les opérations de données, `app/views/school_view.py` les vues et permissions, et `app/routes/school_routes.py` les URL. Les formulaires restent dans `app/forms.py` et les pages dans `app/templates/app/`.

## Documents

Un administrateur peut ajouter un PDF, PNG ou JPG à une école. La taille maximale est de 10 Mo. Les téléchargements passent par une vue authentifiée; les documents sont stockés sous `MEDIA_ROOT` et leurs métadonnées en base.

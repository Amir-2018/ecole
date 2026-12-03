# Fonctionnalités

## Authentification

L'inscription publique crée uniquement des comptes `user`. Les mots de passe sont stockés avec les mécanismes de hachage de Django. Les comptes `admin` sont attribués par un superviseur dans l'interface Django `/admin/`.

| Méthode | Route | Fonction |
| --- | --- | --- |
| `POST` | `/api/register/` | Créer un compte (`username`, `name`, `lastname`, `email`, `password`) |
| `POST` | `/api/login/` | Obtenir les jetons `access` et `refresh` |
| `POST` | `/api/logout/` | Révoquer le jeton `refresh` (authentification Bearer requise) |
| `GET` | `/api/profile/` | Consulter le profil (authentification Bearer requise) |

Après connexion, les jetons sont renvoyés avec les champs publics du compte; le mot de passe n'est jamais sérialisé.

## Écoles

Une école comprend un nom, une adresse, une ville, les niveaux scolaires et le nombre d'élèves. Les utilisateurs authentifiés peuvent consulter `/schools/`; le rôle `admin` donne accès aux pages d'ajout, de modification et de suppression. Les suppressions utilisent une requête POST protégée par CSRF.

## Documents

Un administrateur peut ajouter un PDF, PNG ou JPG à une école. La taille maximale est de 10 Mo. Les téléchargements passent par une vue authentifiée; les documents sont stockés sous `MEDIA_ROOT` et leurs métadonnées en base.

# Portail des écoles

Application Django permettant de créer des comptes, d'authentifier les utilisateurs et de consulter ou gérer des écoles. Les administrateurs peuvent effectuer le CRUD des écoles et téléverser des documents associés.

## Fonctionnalités

- Inscription, connexion et déconnexion par API avec JWT.
- Connexion web avec session Django.
- Rôles `user` et `admin`; les opérations de gestion sont réservées aux administrateurs.
- Liste des écoles, CRUD et documents téléversés (PDF, PNG ou JPG, 10 Mo maximum).
- PostgreSQL en déploiement Docker et SQLite par défaut en développement local.
- Tests Django pour l'authentification, les permissions, le CRUD et les documents.

Voir [Installation](installation.md), [Fonctionnalités](features.md), [Tests](testing.md) et [Docker](deployment.md).

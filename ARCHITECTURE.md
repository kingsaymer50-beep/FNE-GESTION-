# Architecture et décisions

## Composants

- API REST : FastAPI.
- Persistance : SQLAlchemy 2 + PostgreSQL.
- Authentification : mot de passe haché et jeton JWT Bearer.
- Interface : page statique de présentation, non connectée à l'API dans cette version.

## Rôles

- `superadmin` : compte principal initialisé une seule fois ; peut créer les comptes `admin`.
- `admin` : accès aux outils d'administration existants.
- `candidate` : profil et candidatures.
- `company` : profil d'entreprise et offres.

## Principes métier à conserver

1. L'entreprise doit être vérifiée avant publication de ses offres.
2. Une offre créée par une entreprise est en attente de validation.
3. Le candidat garde le contrôle de son profil et de ses candidatures.
4. Les questionnaires d'orientation sont explicables, facultatifs lorsque possible et non éliminatoires.
5. Les CV, photos et coordonnées ne sont jamais exposés publiquement par défaut.
6. Toute action sensible d'un administrateur devra être auditée.

## Évolution de la base

Le prototype initialise actuellement les tables avec `Base.metadata.create_all`. Pour un environnement durable, remplacer ce mécanisme par des migrations Alembic avant les premières données de production.

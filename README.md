# FNE Gestion — plateforme emploi & recrutement

Socle logiciel open source de développement pour une plateforme mettant en relation candidats, entreprises et équipes d'accompagnement. Les parcours s'inspirent des usages courants des plateformes d'emploi et des réseaux professionnels (profils, CV, offres, candidatures, suivi et mise en relation), sans reprendre leurs marques, leurs contenus ou leur interface.

> **Statut : prototype technique / MVP en développement.** Ce dépôt n'est pas un service officiel du Fonds National de l'Emploi et ne doit pas être présenté comme tel sans autorisation écrite. Il n'est pas prêt pour un déploiement public ni pour recevoir de vrais CV ou documents d'identité.

## Fonctionnalités présentes dans ce socle

- API FastAPI et base PostgreSQL (SQLite possible en développement).
- Inscription et connexion par e-mail/mot de passe avec jetons JWT.
- Création initiale du Super Administrateur via `POST /auth/bootstrap` : la route refuse la création si un Super Administrateur existe déjà.
- Rôles `superadmin`, `admin`, `candidate`, `company`.
- Profils candidat et entreprise.
- Création d'offres, consultation des offres validées et candidature.
- Endpoints d'administration pour les statistiques, utilisateurs, candidats, entreprises et décisions sur les offres.
- Première page de présentation responsive dans `frontend/`.

## Architecture

```text
backend/app/       API FastAPI, modèles SQLAlchemy, schémas et sécurité
frontend/          page de présentation statique
 docs/              cahier fonctionnel et feuille de route
.github/workflows/ vérification CI GitHub Actions
```

## Prérequis

- Docker Desktop / Docker Engine avec le plugin Compose (recommandé), ou Python 3.12+ et PostgreSQL.
- Git.

## Démarrage avec Docker

1. Cloner le dépôt :
   ```bash
   git clone <URL_DU_DEPOT>
   cd fne-gestion
   ```
2. Créer le fichier local d'environnement :
   ```bash
   cp .env.example .env
   ```
3. Générer un secret JWT robuste et le placer dans `.env` :
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
4. Modifier les mots de passe PostgreSQL dans `.env` et `docker-compose.yml` pour qu'ils correspondent. Ne jamais publier ces valeurs.
5. Démarrer :
   ```bash
   docker compose up --build
   ```
6. Vérifier `http://localhost:8000/health` et consulter `http://localhost:8000/docs`.

La page de présentation est disponible en ouvrant `frontend/index.html`. Elle est pour l'instant statique et n'est pas encore reliée à l'API.

## Créer le premier Super Administrateur

La route `POST /auth/bootstrap` est publique uniquement pour permettre l'initialisation. Elle crée le premier compte de rôle `superadmin` et refuse les créations suivantes. Exemple :

```bash
curl -X POST http://localhost:8000/auth/bootstrap \\
  -H 'Content-Type: application/json' \\
  -d '{"full_name":"Votre nom","email":"admin@example.com","phone":"+237...","password":"Une phrase secrète longue et unique"}'
```

Utilisez ensuite `POST /auth/login` pour obtenir un jeton Bearer. Ne mettez jamais vos vrais identifiants dans un fichier du dépôt ou dans une capture d'écran.

## Endpoints principaux

| Méthode | Route | Accès |
|---|---|---|
| GET | `/health` | Public |
| POST | `/auth/bootstrap` | Initialisation unique |
| POST | `/auth/register` | Public (candidat/entreprise) |
| POST | `/auth/login` | Public |
| GET | `/me` | Connecté |
| PUT | `/candidate/profile` | Candidat |
| PUT | `/company/profile` | Entreprise |
| GET / POST | `/jobs` | Public lecture / entreprise création |
| POST | `/jobs/{id}/apply` | Candidat |
| GET | `/admin/overview` | Admin FNE |
| GET | `/admin/users`, `/admin/candidates`, `/admin/companies` | Admin FNE |
| POST | `/admin/jobs/{id}/decision` | Admin FNE |
| POST | `/admin/admins` | Super Administrateur |

## Dépôt GitHub

```bash
git init
git add .
git commit -m "Initialise FNE Gestion"
git branch -M main
git remote add origin https://github.com/VOTRE_COMPTE/fne-gestion.git
git push -u origin main
```

Vérifiez avant `git push` que `.env`, bases de données, CV, photos et clés privées ne sont pas suivis par Git (`git status`).

## Limites connues et travaux indispensables

Ce dépôt est une base de travail, pas une application achevée. Il reste notamment à développer et tester :

- dépôt sécurisé de CV et photo d'identité (stockage privé, contrôle MIME réel, taille, antivirus, accès signé et journalisé) ;
- messagerie, notifications, recherche multicritère et matching explicable ;
- workflow complet de vérification des entreprises et des pièces justificatives ;
- gestion des candidatures côté recruteur et suivi d'accompagnement FNE ;
- questionnaires d'orientation conçus avec des professionnels, consentement explicite et résultats non éliminatoires ;
- migrations Alembic, tests d'intégration, limitation des tentatives de connexion, vérification e-mail/téléphone, récupération de compte et audit ;
- interface web/mobile connectée à l'API, tests d'accessibilité et application Android ;
- conformité aux lois applicables sur les données personnelles et règles locales de recrutement.

Les réponses de personnalité ne doivent pas être utilisées pour diagnostiquer une personne ni rejeter automatiquement une candidature. Les données personnelles et documents d'identité doivent être accessibles uniquement aux personnes autorisées et conservés pendant une durée justifiée.

## Licence

Aucune licence n'est encore attribuée. Le mainteneur doit choisir et ajouter une licence avant d'autoriser la réutilisation du code.

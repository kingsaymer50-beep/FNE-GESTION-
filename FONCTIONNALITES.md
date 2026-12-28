# Cahier fonctionnel

## 1. Demandeur d'emploi
- Inscription, vérification email/téléphone et consentement de confidentialité.
- Profil : identité, coordonnées, ville, mobilité, disponibilité, formation, expériences, compétences, langues, métiers visés.
- CV PDF, photo d'identité 4x4 et pièces justificatives stockés dans un espace privé.
- Questionnaire d'orientation : préférences de travail, motivations, autonomie, collaboration, gestion du stress, environnement souhaité. Résultats explicables, modifiables et jamais utilisés comme filtre automatique.
- Tableau de bord : complétude, offres recommandées, candidatures, rendez-vous, formations, notifications.
- Candidature en un clic, lettre/message facultatif, suivi des étapes et retour recruteur.
- Profil public contrôlé par le candidat; coordonnées privées par défaut.

## 2. Entreprise
- Compte organisation avec raison sociale, nom commercial, secteur, numéro d'immatriculation, adresse, site, contacts autorisés, description, effectif et justificatifs.
- Vérification administrative par le FNE avant badge « entreprise vérifiée ».
- Offre : intitulé, missions, compétences, diplôme/expérience, lieu, type de contrat, salaire ou fourchette, horaires, date limite, nombre de postes et pièces éventuelles.
- Gestion des candidatures : reçue, présélection, entretien, retenue, non retenue; motifs et messages respectueux.
- Recherche de talents selon critères professionnels pertinents, avec visibilité et consentement du candidat.

## 3. Administration FNE
- Premier lancement : création unique du Super Administrateur par formulaire bootstrap; aucun compte ou mot de passe préinstallé.
- Le Super Administrateur crée des administrateurs secondaires et attribue des permissions (validation entreprise, validation offre, accompagnement candidat, statistiques).
- Vérification des candidats et entreprises, modération des offres, gestion des signalements, suspension motivée, journal d'audit.
- Vue consolidée : demandeurs, entreprises, offres, candidatures, placements, formations et délais de traitement.
- Outil de mise en relation : critères explicables (compétences, localisation, disponibilité, expérience), revue humaine et consentement avant partage des coordonnées.
- Gestion des conseillers, rendez-vous, ateliers, formations et suivi post-placement.

## 4. Inspiration produit
- LinkedIn : profil professionnel, réseau, recommandations de compétences, alertes emploi, pages entreprises, messagerie et contenu carrière.
- Camerjob : approche locale du marché camerounais, offres structurées, recherche par métier/ville/secteur et candidature.
- Différenciation FNE : accompagnement humain, orientation, contrôle des entreprises, formation, suivi de l'insertion et données territoriales.

## 5. Sécurité et gouvernance
- RBAC strict; MFA obligatoire pour les administrateurs en production.
- Hashage moderne des mots de passe, limitation des tentatives, révocation de sessions.
- CV/photos en stockage privé, liens temporaires, contrôle MIME réel et antivirus.
- Chiffrement en transit et au repos, sauvegardes chiffrées, tests de restauration.
- Journal d'audit non modifiable par les comptes ordinaires.
- Consentement explicite, minimisation des données, durée de conservation et droit de rectification/suppression selon le cadre légal applicable.
- Ne pas traiter les réponses de personnalité comme un diagnostic psychologique ni une décision automatisée de recrutement.

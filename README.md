# Cap Stage, prototype V1

> **⚠️ À lire absolument avant tout : le fichier `docs/cahier-des-charges.pdf`.**
> Il décrit les objectifs, les personas, les user stories, les décisions d'architecture (ADR),
> le schéma de base de données, les routes de l'API et les maquettes. Ce dépôt n'en est que l'implémentation V1.

Cap Stage recense les offres de stage et d'alternance et permet de les filtrer précisément,
puis de suivre ses candidatures.

## Ce que fait la V1

- Liste paginée des offres, sans compte, avec filtres (contrat, durée, rémunération, fraîcheur, mot-clé, zone et rayon), tri par date ou distance, et suggestion d'élargissement du rayon.
- Détail d'une offre et lien vers l'annonce d'origine.
- Suivi des offres (enregistrée, postulée, entretien à venir, acceptée, refusée) avec notes.
- Import des offres avec rejet des offres inexploitables, détection des doublons et gestion des expirations.
- Interface en français, adaptée aux petits écrans.

**Hors V1** (voir le cahier des charges) : alertes, vraie authentification, CV, candidature automatique, fonctions IA.
L'authentification est **simulée** : le compte de Léa est toujours connecté.
Les données sont **factices**.

## Prérequis

- Python 3.11 ou plus
- Node.js 20 ou plus

## Lancer l'application

Ouvre deux terminaux à la racine du projet.

**Terminal 1, le backend**

    cd backend
    python -m venv .venv
    source .venv/bin/activate        # Windows : .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    uvicorn app.main:app --reload

**Terminal 2, le frontend**

    cd frontend
    npm install
    npm run dev

Ouvre ensuite http://localhost:5173.

| Adresse | Contenu |
|---|---|
| http://localhost:5173 | l'application |
| http://localhost:8000/docs | documentation de l'API, import manuel |

Les installations (`pip install`, `npm install`) ne sont à refaire que si les dépendances changent.
Pour relancer plus tard, il suffit d'activer l'environnement virtuel et de relancer les deux serveurs.

Sous Windows, si PowerShell refuse d'activer l'environnement, lance d'abord
`Set-ExecutionPolicy -Scope Process RemoteSigned`.

## Tests

    cd backend
    pytest

Ils utilisent une base SQLite temporaire et couvrent les règles critiques : offres expirées, doublons,
offres incomplètes, offres rejetées, filtre de rayon, rémunération minimale et import échoué.

## Configuration

Les variables sont décrites dans `.env.example`. Le fichier n'est **pas lu automatiquement** :
exporte les variables dans le terminal si tu veux changer leur valeur.

| Variable | Rôle | Valeur par défaut |
|---|---|---|
| `DATABASE_URL` | chaîne de connexion à la base | `sqlite:///./capstage.db` |
| `APP_ENV` | les routes d'administration de l'import ne fonctionnent qu'avec `development` | `development` |

## Organisation du projet

    backend/    API, import des offres, recherche, tests
    frontend/   application Vue.js
    data/       schema.sql, seed.sql, fake_offers.json, generate.py
    docs/       documents utiles au projet

### Backend (`backend/app`)

Chaque couche ne parle qu'à la suivante :
route → controller → service → repository.

    routes/        URL et paramètres des requêtes
    controllers/   mise en forme des réponses
    services/      règles métier (suivi, import, doublons)
    repositories/  accès à la base
    entities/      reflet des tables de la base
    search/        interface OfferSearch et implémentation LikeSearch
    adapters/      conversion d'une source d'offres vers le format interne
    core/errors/   codes.py (liste des codes), exceptions.py (erreurs de l'application),
                   handlers.py (réception de toutes les erreurs)
    dependencies.py   assemblage des couches
    database.py       connexion et initialisation de la base

L'API renvoie uniquement des données et des **codes d'erreur** stables
(`{"error": {"code", "params", "details", "request_id"}}`). Les textes sont gérés par le frontend.

### Frontend (`frontend/src`)

Vue 3, TypeScript, Bootstrap et vue-i18n.

    router/       routes de l'application
    views/        les pages (liste, détail, suivis)
    components/   éléments réutilisables (navigation, filtres, carte d'offre…)
    services/     appels à l'API (http, authentification, offres, suivis)
    utils/        types, construction des filtres, gestion d'erreur
    assets/css/   global.css et un fichier CSS par page
    locales/      fr.json : tous les textes affichés

Aucun texte n'est écrit en dur dans les composants.

## Données

- **`data/schema.sql`** crée les tables.
- **`data/seed.sql`** insère les fausses données (compte de Léa, offres, deux suivis). Il n'est joué que si la base est vide.
- **`data/fake_offers.json`** imite la réponse d'une API d'offres. Il est lu par `FakeDataAdapter`, au démarrage puis toutes les 6 heures, ce qui teste tout le traitement des données.

Les deux derniers fichiers contiennent les mêmes offres et sont produits ensemble par `data/generate.py`.

Pour régénérer des données récentes (les dates sont figées à la génération), depuis la racine du projet,
avec l'environnement virtuel du backend activé :

    python data/generate.py

Puis arrête le backend, supprime `backend/capstage.db` et relance-le.

**Après un changement de schéma, supprime aussi `backend/capstage.db`** : il n'y a pas d'outil de migration en V1
et toute la base (y compris tes suivis) est recréée.

## Évolutions prévues

Détaillées dans le cahier des charges : alertes et notifications (les tables existent déjà),
authentification JWT, import de CV et candidature automatique, fonctions IA, sources France Travail
et La Bonne Alternance, passage à PostgreSQL et à Meilisearch, anglais.
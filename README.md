# Cap Stage, prototype V1

Backend (Python 3.11+) :

    cd backend
    python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Frontend (Node 20+), dans un second terminal :

    cd frontend
    npm install
    npm run dev          # http://localhost:5173

Tests : `cd backend && pytest`
Données factices à rafraîchir : `python data/generate.py`
API et import manuel : http://localhost:8000/docs
Les variables de `.env.example` sont à exporter dans le terminal (le fichier n'est pas lu automatiquement).

## Organisation du backend

    routes/        URL et paramètres
    controllers/   mise en forme des réponses
    services/      règles métier
    repositories/  accès à la base
    entities/      reflet des tables
    core/errors/   handlers.py (réception) et exceptions.py (erreurs de l'application)
    search/, adapters/, dependencies.py (assemblage)

Base : `data/schema.sql` (tables) et `data/seed.sql` (fausses données), joués au démarrage.
Après un changement de schéma, supprimer `backend/capstage.db`.

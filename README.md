# Geo API Dashboard (v2)

Monorepo pour une API géospatiale (FastAPI) + dashboard (Next.js).

> Objectif: analyser des indices (NDVI/NDWI/NDBI/EVI, etc.) sur des rasters (GeoTIFF), et exposer des endpoints utilisables par un dashboard interactif.

## Prérequis

- Node.js (recommandé: 20+)
- Python (recommandé: 3.11)

## Frontend (Next.js)

Depuis la racine du projet (recommandé — évite les erreurs de "mauvais dossier"):

```powershell
npm run frontend:install
npm run frontend:dev
```

- App: http://localhost:3000

## Backend (FastAPI)

Voir les instructions détaillées dans `backend/README.md`.

Démarrage rapide (une fois l'env Python prêt) depuis la racine:

```powershell
npm run backend:install
npm run backend:dev
```

Vérification rapide (API déjà lancée):

```powershell
npm run backend:health
```

Alternative (manuel):

```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

- Docs: http://127.0.0.1:8000/docs

## Scripts racine

- `npm run backend:install`: installe les dépendances Python du backend (dans l'env actif)
- `npm run backend:dev`: démarre l'API FastAPI (reload, port 8000)
- `npm run backend:health`: ping `GET /health` (attend `http://127.0.0.1:8000`)
- `npm run frontend:install`: installe les dépendances du frontend
- `npm run frontend:dev`: démarre le serveur Next.js
- `npm run frontend:build`: build production
- `npm run frontend:lint`: lint

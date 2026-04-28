# Backend — Geo Indices API (FastAPI)

## Démarrage rapide

### 1) Créer un env Python

Sur Windows, `rasterio` s'installe souvent plus facilement avec conda:

```powershell
conda create -n geoapi python=3.11 -y
conda activate geoapi
conda install -c conda-forge rasterio numpy -y
pip install -r requirements.txt
```

Alternative (pip uniquement) — peut échouer selon votre setup GDAL:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2) Lancer l'API

```powershell
uvicorn app.main:app --reload --port 8000
```

Puis ouvrir:
- http://127.0.0.1:8000/docs

## Endpoint principal

- `POST /api/v1/indices/stats` (multipart/form-data)
  - `file`: GeoTIFF multi-bandes
  - `index`: `ndvi|ndwi|ndbi|evi`
  - `band_map_json`: JSON (indices de bandes 1-based)
    - ex NDVI Landsat: `{ "red": 4, "nir": 5 }` (à adapter)
  - `aoi_geojson` (optionnel): Polygon/MultiPolygon/FeatureCollection (dans le même CRS que le raster)
  - `include_preview`: bool (default `true`)

## CORS

Pour autoriser le frontend:

```powershell
$env:CORS_ALLOW_ORIGINS = "http://localhost:3000"
uvicorn app.main:app --reload --port 8000
```

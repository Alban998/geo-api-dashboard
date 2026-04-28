from __future__ import annotations

import json
import tempfile

import numpy as np
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.models import BandMap, ErrorResponse, IndexName, IndicesStatsResponse, Stats
from app.services.indices import MissingBandError, compute_index
from app.services.preview import to_png_base64
from app.services.raster import AOIError, RasterioNotAvailable, build_aoi_mask, read_bands
from app.services.stats import describe

router = APIRouter(prefix="/indices", tags=["indices"])


@router.post(
    "/stats",
    response_model=IndicesStatsResponse,
    responses={
        400: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def indices_stats(
    file: UploadFile = File(...),
    index: IndexName = Form(...),
    band_map_json: str = Form(..., description='JSON string, e.g. {"red":4,"nir":5,"green":3}'),
    aoi_geojson: str | None = Form(None, description="Optional AOI GeoJSON (Polygon/MultiPolygon/FeatureCollection)"),
    include_preview: bool = Form(True),
    preview_max_size: int = Form(512, ge=64, le=2048),
) -> IndicesStatsResponse:
    try:
        band_map = BandMap.model_validate(json.loads(band_map_json))
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Invalid band_map_json: {e}")

    # Determine which bands we need to read for the chosen index
    needed: dict[str, int] = {}
    if index == IndexName.ndvi:
        if band_map.red is None or band_map.nir is None:
            raise HTTPException(status_code=400, detail="NDVI requires band_map.red and band_map.nir")
        needed = {"red": band_map.red, "nir": band_map.nir}
    elif index == IndexName.ndwi:
        if band_map.green is None or band_map.nir is None:
            raise HTTPException(status_code=400, detail="NDWI requires band_map.green and band_map.nir")
        needed = {"green": band_map.green, "nir": band_map.nir}
    elif index == IndexName.ndbi:
        if band_map.swir is None or band_map.nir is None:
            raise HTTPException(status_code=400, detail="NDBI requires band_map.swir and band_map.nir")
        needed = {"swir": band_map.swir, "nir": band_map.nir}
    elif index == IndexName.evi:
        if band_map.red is None or band_map.nir is None or band_map.blue is None:
            raise HTTPException(status_code=400, detail="EVI requires band_map.red, band_map.nir and band_map.blue")
        needed = {"red": band_map.red, "nir": band_map.nir, "blue": band_map.blue}

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty upload")

    suffix = ".tif" if file.filename and file.filename.lower().endswith((".tif", ".tiff")) else ".tif"
    with tempfile.NamedTemporaryFile(delete=True, suffix=suffix) as tmp:
        tmp.write(content)
        tmp.flush()

        try:
            bands, valid_mask, info = read_bands(tmp.name, needed, out_max_size=preview_max_size if include_preview else None)
        except RasterioNotAvailable as e:
            raise HTTPException(status_code=500, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Raster read error: {e}")

        try:
            idx = compute_index(index, bands=bands, band_map=band_map)
        except MissingBandError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Index compute error: {e}")

        # Apply dataset mask
        if valid_mask is not None:
            idx = np.where(valid_mask, idx, np.nan)

        # Apply AOI mask if provided
        if aoi_geojson:
            try:
                keep = build_aoi_mask(aoi_geojson, raster_info=info)
            except AOIError as e:
                raise HTTPException(status_code=422, detail=str(e))
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"AOI error: {e}")
            idx = np.where(keep, idx, np.nan)

        stats_dict = describe(idx)
        preview = to_png_base64(idx) if include_preview else None

        return IndicesStatsResponse(
            index=index,
            stats=Stats(**stats_dict),
            preview_png_base64=preview,
            raster={
                "width": info.width,
                "height": info.height,
                "crs": info.crs,
            },
        )

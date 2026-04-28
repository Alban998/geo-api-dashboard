from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import numpy as np

try:
    import rasterio
    from rasterio.features import geometry_mask
except Exception:  # pragma: no cover
    rasterio = None  # type: ignore[assignment]
    geometry_mask = None  # type: ignore[assignment]


@dataclass(frozen=True)
class RasterInfo:
    width: int
    height: int
    crs: str | None
    # Keep RasterIO's Affine transform object (needed by rasterio.features.geometry_mask)
    transform: Any | None


class RasterioNotAvailable(RuntimeError):
    pass


class AOIError(ValueError):
    pass


def _require_rasterio() -> None:
    if rasterio is None:
        raise RasterioNotAvailable(
            "rasterio is not available. Install it (recommended via conda-forge on Windows)"
        )


def read_bands(
    path: str,
    band_numbers: dict[str, int],
    *,
    out_max_size: int | None = None,
) -> tuple[dict[str, np.ndarray], np.ndarray | None, RasterInfo]:
    """Read selected 1-based band numbers.

    Returns: (bands_dict, valid_mask or None, raster_info)
    """
    _require_rasterio()

    with rasterio.open(path) as ds:  # type: ignore[attr-defined]
        if out_max_size and out_max_size > 0:
            scale = min(out_max_size / ds.width, out_max_size / ds.height, 1.0)
            out_h = max(1, int(ds.height * scale))
            out_w = max(1, int(ds.width * scale))
            read_kwargs: dict[str, Any] = {"out_shape": (out_h, out_w), "resampling": rasterio.enums.Resampling.bilinear}
        else:
            read_kwargs = {}

        bands: dict[str, np.ndarray] = {}
        for name, band_index in band_numbers.items():
            bands[name] = ds.read(band_index, masked=False, **read_kwargs)

        valid_mask = None
        # If the dataset exposes a mask, use it
        try:
            m = ds.dataset_mask(**read_kwargs)
            valid_mask = m != 0
        except Exception:
            valid_mask = None

        info = RasterInfo(
            width=int(bands[next(iter(bands))].shape[1]),
            height=int(bands[next(iter(bands))].shape[0]),
            crs=str(ds.crs) if ds.crs else None,
            transform=ds.transform if ds.transform else None,
        )

    return bands, valid_mask, info


def build_aoi_mask(aoi_geojson_text: str, *, raster_info: RasterInfo) -> np.ndarray:
    """Return boolean mask where True means 'keep pixel'.

    Note: This assumes the AOI coordinates are already in the raster CRS.
    """
    _require_rasterio()
    if geometry_mask is None:
        raise RasterioNotAvailable("rasterio.features.geometry_mask not available")

    try:
        aoi = json.loads(aoi_geojson_text)
    except Exception as e:
        raise AOIError(f"Invalid AOI GeoJSON: {e}") from e

    shapes: list[dict[str, Any]] = []
    if isinstance(aoi, dict) and aoi.get("type") == "FeatureCollection":
        for feat in aoi.get("features", []) or []:
            if isinstance(feat, dict) and isinstance(feat.get("geometry"), dict):
                shapes.append(feat["geometry"])
    elif isinstance(aoi, dict) and aoi.get("type") in {"Polygon", "MultiPolygon"}:
        shapes = [aoi]
    else:
        raise AOIError("AOI GeoJSON must be a Polygon/MultiPolygon or a FeatureCollection of polygons")

    if not shapes:
        raise AOIError("AOI GeoJSON contains no polygon geometry")

    # geometry_mask returns True for pixels OUTSIDE shapes when invert=False
    outside = geometry_mask(
        shapes,
        out_shape=(raster_info.height, raster_info.width),
        transform=raster_info.transform if raster_info.transform is not None else None,
        invert=False,
        all_touched=False,
    )
    keep = ~outside
    return keep

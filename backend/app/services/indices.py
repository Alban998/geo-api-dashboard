from __future__ import annotations

import numpy as np

from app.models import BandMap, IndexName


class MissingBandError(ValueError):
    pass


def _require(band_map: BandMap, *names: str) -> list[int]:
    missing = [name for name in names if getattr(band_map, name) is None]
    if missing:
        raise MissingBandError(f"Missing required band(s): {', '.join(missing)}")
    return [int(getattr(band_map, name)) for name in names]  # type: ignore[arg-type]


def compute_index(index: IndexName, bands: dict[str, np.ndarray], band_map: BandMap) -> np.ndarray:
    """Return float32 array with NaNs for invalid pixels."""
    if index == IndexName.ndvi:
        _require(band_map, "nir", "red")
        nir = bands["nir"].astype(np.float32)
        red = bands["red"].astype(np.float32)
        denom = nir + red
        out = np.divide(nir - red, denom, out=np.full_like(nir, np.nan, dtype=np.float32), where=denom != 0)
        return out

    if index == IndexName.ndwi:
        # McFeeters NDWI: (G - NIR) / (G + NIR)
        _require(band_map, "green", "nir")
        green = bands["green"].astype(np.float32)
        nir = bands["nir"].astype(np.float32)
        denom = green + nir
        out = np.divide(green - nir, denom, out=np.full_like(green, np.nan, dtype=np.float32), where=denom != 0)
        return out

    if index == IndexName.ndbi:
        _require(band_map, "swir", "nir")
        swir = bands["swir"].astype(np.float32)
        nir = bands["nir"].astype(np.float32)
        denom = swir + nir
        out = np.divide(swir - nir, denom, out=np.full_like(swir, np.nan, dtype=np.float32), where=denom != 0)
        return out

    if index == IndexName.evi:
        # EVI: 2.5 * (NIR - RED) / (NIR + 6*RED - 7.5*BLUE + 1)
        _require(band_map, "nir", "red", "blue")
        nir = bands["nir"].astype(np.float32)
        red = bands["red"].astype(np.float32)
        blue = bands["blue"].astype(np.float32)
        denom = nir + 6.0 * red - 7.5 * blue + 1.0
        out = np.divide(
            2.5 * (nir - red),
            denom,
            out=np.full_like(nir, np.nan, dtype=np.float32),
            where=denom != 0,
        )
        return out

    raise ValueError(f"Unsupported index: {index}")

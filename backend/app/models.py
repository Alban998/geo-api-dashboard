from __future__ import annotations

from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class IndexName(str, Enum):
    ndvi = "ndvi"
    ndwi = "ndwi"
    ndbi = "ndbi"
    evi = "evi"


class BandMap(BaseModel):
    # 1-based band indices as used by RasterIO
    red: int | None = Field(default=None, ge=1)
    green: int | None = Field(default=None, ge=1)
    blue: int | None = Field(default=None, ge=1)
    nir: int | None = Field(default=None, ge=1)
    swir: int | None = Field(default=None, ge=1)


class Stats(BaseModel):
    count_valid: int
    min: float
    max: float
    mean: float
    std: float
    p10: float
    p50: float
    p90: float


class IndicesStatsResponse(BaseModel):
    index: IndexName
    stats: Stats
    preview_png_base64: str | None = None
    raster: dict[str, Any] = Field(
        description="Lightweight raster metadata; CRS/transform may be omitted depending on the dataset"
    )


class ErrorResponse(BaseModel):
    detail: str
    error_code: Literal[
        "invalid_request",
        "unsupported_index",
        "missing_band",
        "raster_read_error",
        "aoi_error",
        "internal_error",
    ] = "invalid_request"

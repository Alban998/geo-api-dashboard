from __future__ import annotations

import base64
import io

import numpy as np
from PIL import Image


def to_png_base64(values: np.ndarray, *, vmin: float = -1.0, vmax: float = 1.0) -> str:
    """Create a simple transparent grayscale preview for an index raster."""
    arr = values.astype(np.float32)
    finite = np.isfinite(arr)

    scaled = np.zeros(arr.shape, dtype=np.uint8)
    if np.any(finite):
        clipped = np.clip(arr, vmin, vmax)
        norm = (clipped - vmin) / (vmax - vmin)
        scaled = (norm * 255.0).astype(np.uint8)

    alpha = np.where(finite, 255, 0).astype(np.uint8)

    rgba = np.stack([scaled, scaled, scaled, alpha], axis=-1)
    img = Image.fromarray(rgba, mode="RGBA")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")

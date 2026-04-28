from __future__ import annotations

import numpy as np


def describe(values: np.ndarray) -> dict[str, float | int]:
    v = values[np.isfinite(values)]
    if v.size == 0:
        return {
            "count_valid": 0,
            "min": float("nan"),
            "max": float("nan"),
            "mean": float("nan"),
            "std": float("nan"),
            "p10": float("nan"),
            "p50": float("nan"),
            "p90": float("nan"),
        }

    return {
        "count_valid": int(v.size),
        "min": float(np.nanmin(v)),
        "max": float(np.nanmax(v)),
        "mean": float(np.nanmean(v)),
        "std": float(np.nanstd(v)),
        "p10": float(np.nanpercentile(v, 10)),
        "p50": float(np.nanpercentile(v, 50)),
        "p90": float(np.nanpercentile(v, 90)),
    }

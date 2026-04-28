export type IndexName = "ndvi" | "ndwi" | "ndbi" | "evi";

export type IndicesStatsResponse = {
  index: IndexName;
  stats: {
    count_valid: number;
    min: number;
    max: number;
    mean: number;
    std: number;
    p10: number;
    p50: number;
    p90: number;
  };
  preview_png_base64?: string | null;
  raster?: {
    width?: number;
    height?: number;
    crs?: string | null;
    [k: string]: unknown;
  };
};

export type GeoApiError = {
  detail: string;
};

function getApiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_BASE_URL?.trim() || "http://127.0.0.1:8000";
}

export async function computeIndicesStats(params: {
  file: File;
  index: IndexName;
  bandMapJson: string;
  aoiGeojson?: string;
  includePreview: boolean;
  previewMaxSize: number;
}): Promise<IndicesStatsResponse> {
  const baseUrl = getApiBaseUrl();
  const url = `${baseUrl.replace(/\/$/, "")}/api/v1/indices/stats`;

  const form = new FormData();
  form.append("file", params.file);
  form.append("index", params.index);
  form.append("band_map_json", params.bandMapJson);
  form.append("include_preview", String(params.includePreview));
  form.append("preview_max_size", String(params.previewMaxSize));

  const aoi = params.aoiGeojson?.trim();
  if (aoi) form.append("aoi_geojson", aoi);

  const res = await fetch(url, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    let message = `HTTP ${res.status}`;
    try {
      const data = (await res.json()) as Partial<GeoApiError>;
      if (typeof data.detail === "string" && data.detail.trim()) message = data.detail;
    } catch {
      // ignore
    }
    throw new Error(message);
  }

  return (await res.json()) as IndicesStatsResponse;
}

"use client";

import dynamic from "next/dynamic";
import { useMemo, useState } from "react";
import { computeIndicesStats, type IndexName, type IndicesStatsResponse } from "@/lib/geoApi";

const MapPanel = dynamic(() => import("@/components/MapPanel"), { ssr: false });

const DEFAULT_BAND_MAPS: Record<IndexName, string> = {
  ndvi: JSON.stringify({ red: 4, nir: 5 }, null, 2),
  ndwi: JSON.stringify({ green: 3, nir: 5 }, null, 2),
  ndbi: JSON.stringify({ swir: 6, nir: 5 }, null, 2),
  evi: JSON.stringify({ blue: 2, red: 4, nir: 5 }, null, 2),
};

function StatRow({ label, value }: { label: string; value: number | string }) {
  return (
    <div className="flex items-center justify-between gap-3 py-1">
      <div className="text-sm text-foreground/70">{label}</div>
      <div className="text-sm font-medium tabular-nums">{value}</div>
    </div>
  );
}

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [index, setIndex] = useState<IndexName>("ndvi");
  const [bandMapJson, setBandMapJson] = useState<string>(DEFAULT_BAND_MAPS.ndvi);
  const [aoiGeojson, setAoiGeojson] = useState<string>("");
  const [includePreview, setIncludePreview] = useState(true);
  const [previewMaxSize, setPreviewMaxSize] = useState(512);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<IndicesStatsResponse | null>(null);

  const previewUrl = useMemo(() => {
    const b64 = result?.preview_png_base64;
    if (!b64) return null;
    return `data:image/png;base64,${b64}`;
  }, [result]);

  async function onSubmit() {
    setError(null);
    setResult(null);
    if (!file) {
      setError("Choisis un fichier GeoTIFF (.tif/.tiff). ");
      return;
    }
    const bandText = bandMapJson.trim();
    if (!bandText) {
      setError("Le champ band_map_json est requis (JSON). ");
      return;
    }

    setLoading(true);
    try {
      const data = await computeIndicesStats({
        file,
        index,
        bandMapJson: bandText,
        aoiGeojson,
        includePreview,
        previewMaxSize,
      });
      setResult(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Erreur inconnue");
    } finally {
      setLoading(false);
    }
  }

  function onIndexChange(next: IndexName) {
    setIndex(next);
    setBandMapJson(DEFAULT_BAND_MAPS[next]);
    setResult(null);
    setError(null);
  }

  return (
    <div className="flex flex-1 flex-col bg-background text-foreground">
      <header className="border-b border-foreground/10">
        <div className="mx-auto w-full max-w-6xl px-4 py-4">
          <div className="flex items-center justify-between gap-4">
            <div>
              <div className="text-base font-semibold tracking-tight">Geo Dashboard</div>
              <div className="text-sm text-foreground/70">
                Carte + upload GeoTIFF + indices + preview + statistiques
              </div>
            </div>
            <div className="text-xs text-foreground/60">
              API: {process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000"}
            </div>
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-4">
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <section className="h-[520px] lg:h-[680px]">
            <MapPanel aoiGeojsonText={aoiGeojson} />
            <div className="mt-2 text-xs text-foreground/60">
              Astuce: colle un AOI GeoJSON (Polygon/MultiPolygon/FeatureCollection) pour l’afficher.
            </div>
          </section>

          <section className="rounded-lg border border-foreground/10 p-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="text-sm font-semibold">Analyse</div>
                <div className="text-xs text-foreground/60">Envoie un GeoTIFF au backend FastAPI</div>
              </div>
              <button
                type="button"
                onClick={onSubmit}
                disabled={loading}
                className="inline-flex h-9 items-center justify-center rounded-md border border-foreground/15 px-3 text-sm font-medium hover:bg-foreground/5 disabled:opacity-50"
              >
                {loading ? "Calcul..." : "Calculer"}
              </button>
            </div>

            <div className="mt-4 grid grid-cols-1 gap-3">
              <label className="grid gap-1">
                <span className="text-xs font-medium text-foreground/70">GeoTIFF</span>
                <input
                  type="file"
                  accept=".tif,.tiff"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                  className="block w-full rounded-md border border-foreground/15 bg-background px-3 py-2 text-sm"
                />
                {file ? <span className="text-xs text-foreground/60">{file.name}</span> : null}
              </label>

              <label className="grid gap-1">
                <span className="text-xs font-medium text-foreground/70">Indice</span>
                <select
                  value={index}
                  onChange={(e) => onIndexChange(e.target.value as IndexName)}
                  className="block w-full rounded-md border border-foreground/15 bg-background px-3 py-2 text-sm"
                >
                  <option value="ndvi">NDVI</option>
                  <option value="ndwi">NDWI</option>
                  <option value="ndbi">NDBI</option>
                  <option value="evi">EVI</option>
                </select>
              </label>

              <label className="grid gap-1">
                <span className="text-xs font-medium text-foreground/70">band_map_json</span>
                <textarea
                  value={bandMapJson}
                  onChange={(e) => setBandMapJson(e.target.value)}
                  rows={6}
                  spellCheck={false}
                  className="block w-full rounded-md border border-foreground/15 bg-background px-3 py-2 font-mono text-xs"
                />
                <span className="text-xs text-foreground/60">Indices de bandes 1-based (RasterIO)</span>
              </label>

              <label className="grid gap-1">
                <span className="text-xs font-medium text-foreground/70">AOI GeoJSON (optionnel)</span>
                <textarea
                  value={aoiGeojson}
                  onChange={(e) => setAoiGeojson(e.target.value)}
                  rows={5}
                  spellCheck={false}
                  className="block w-full rounded-md border border-foreground/15 bg-background px-3 py-2 font-mono text-xs"
                  placeholder='{"type":"Polygon","coordinates":[...]}'
                />
              </label>

              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={includePreview}
                    onChange={(e) => setIncludePreview(e.target.checked)}
                    className="h-4 w-4"
                  />
                  <span className="text-sm">Inclure preview</span>
                </label>

                <label className="grid gap-1">
                  <span className="text-xs font-medium text-foreground/70">Preview max size</span>
                  <input
                    type="number"
                    min={64}
                    max={2048}
                    value={previewMaxSize}
                    onChange={(e) => setPreviewMaxSize(Number(e.target.value))}
                    className="block w-full rounded-md border border-foreground/15 bg-background px-3 py-2 text-sm"
                  />
                </label>
              </div>
            </div>

            {error ? (
              <div className="mt-4 rounded-md border border-foreground/15 bg-foreground/5 px-3 py-2 text-sm">
                <div className="font-medium">Erreur</div>
                <div className="mt-1 text-foreground/80">{error}</div>
              </div>
            ) : null}

            {result ? (
              <div className="mt-4 grid grid-cols-1 gap-4">
                <div className="rounded-lg border border-foreground/10 p-3">
                  <div className="text-sm font-semibold">Statistiques</div>
                  <div className="mt-2">
                    <StatRow label="Pixels valides" value={result.stats.count_valid} />
                    <StatRow label="Min" value={result.stats.min.toFixed(4)} />
                    <StatRow label="Max" value={result.stats.max.toFixed(4)} />
                    <StatRow label="Moyenne" value={result.stats.mean.toFixed(4)} />
                    <StatRow label="Écart-type" value={result.stats.std.toFixed(4)} />
                    <StatRow label="P10" value={result.stats.p10.toFixed(4)} />
                    <StatRow label="P50" value={result.stats.p50.toFixed(4)} />
                    <StatRow label="P90" value={result.stats.p90.toFixed(4)} />
                  </div>
                </div>

                {previewUrl ? (
                  <div className="rounded-lg border border-foreground/10 p-3">
                    <div className="text-sm font-semibold">Preview</div>
                    <div className="mt-2 overflow-hidden rounded-md border border-foreground/10">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img src={previewUrl} alt="Index preview" className="h-auto w-full" />
                    </div>
                    <div className="mt-2 text-xs text-foreground/60">
                      Rendu grayscale (vmin=-1, vmax=1). Pixels invalides transparents.
                    </div>
                  </div>
                ) : null}
              </div>
            ) : null}
          </section>
        </div>
      </main>
    </div>
  );
}

"use client";

import { useMemo } from "react";
import { MapContainer, TileLayer, GeoJSON } from "react-leaflet";

type Props = {
  aoiGeojsonText?: string;
};

function parseGeoJson(text: string | undefined): GeoJSON.GeoJsonObject | null {
  if (!text) return null;
  const trimmed = text.trim();
  if (!trimmed) return null;
  try {
    return JSON.parse(trimmed) as GeoJSON.GeoJsonObject;
  } catch {
    return null;
  }
}

export default function MapPanel({ aoiGeojsonText }: Props) {
  const geojson = useMemo(() => parseGeoJson(aoiGeojsonText), [aoiGeojsonText]);

  return (
    <div className="h-full w-full rounded-lg border border-foreground/10 overflow-hidden">
      <MapContainer
        center={[0, 0]}
        zoom={2}
        scrollWheelZoom
        className="h-full w-full"
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {geojson ? <GeoJSON data={geojson} /> : null}
      </MapContainer>
    </div>
  );
}

import React from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

const severityColor = (score) => {
  if (score >= 8) return '#ef4444';
  if (score >= 6) return '#f97316';
  if (score >= 4) return '#eab308';
  return '#22c55e';
};

export default function DisasterMap({ zones = [] }) {
  const center = zones.length > 0
    ? [zones.reduce((s, z) => s + z.latitude, 0) / zones.length,
       zones.reduce((s, z) => s + z.longitude, 0) / zones.length]
    : [20.5937, 78.9629]; // India center default

  return (
    <div className="map-container">
      <MapContainer center={center} zoom={5} scrollWheelZoom={true} style={{ height: '100%', width: '100%' }}>
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution='&copy; OpenStreetMap'
        />
        {zones.map((zone) => (
          <CircleMarker
            key={zone.zone_id}
            center={[zone.latitude, zone.longitude]}
            radius={Math.max(8, zone.severity_score * 3)}
            fillColor={severityColor(zone.severity_score)}
            color={severityColor(zone.severity_score)}
            fillOpacity={0.5}
            weight={2}
          >
            <Popup>
              <div className="map-popup-title">{zone.zone_name}</div>
              <div className="map-popup-row">
                <span className="map-popup-label">Disaster:</span>
                <span className="map-popup-value">{zone.disaster_type || zone.evacuation_urgency || 'N/A'}</span>
              </div>
              <div className="map-popup-row">
                <span className="map-popup-label">Severity:</span>
                <span className="map-popup-value" style={{ color: severityColor(zone.severity_score) }}>
                  {zone.severity_score}/10
                </span>
              </div>
              <div className="map-popup-row">
                <span className="map-popup-label">Affected:</span>
                <span className="map-popup-value">{(zone.affected_population || 0).toLocaleString()}</span>
              </div>
              <div className="map-popup-row">
                <span className="map-popup-label">Status:</span>
                <span className="map-popup-value">{zone.status || 'active'}</span>
              </div>
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
    </div>
  );
}

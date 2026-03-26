import React, { useState } from 'react';
import useStore from '../store/useStore';
import { runSimulation } from '../services/api';
import DisasterMap from '../components/DisasterMap';
import { RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, ResponsiveContainer, Tooltip } from 'recharts';

const presets = {
  flood_coastal: {
    disaster_type: 'flood', magnitude: 7.5, duration_hours: 72, affected_radius_km: 80, num_zones: 6,
    epicenter: { latitude: 19.076, longitude: 72.877, region_name: 'Mumbai Coastal Flood' },
  },
  earthquake_urban: {
    disaster_type: 'earthquake', magnitude: 8.1, duration_hours: 48, affected_radius_km: 120, num_zones: 8,
    epicenter: { latitude: 28.613, longitude: 77.209, region_name: 'Delhi NCR Earthquake' },
  },
  cyclone_coastal: {
    disaster_type: 'cyclone', magnitude: 6.8, duration_hours: 60, affected_radius_km: 100, num_zones: 7,
    epicenter: { latitude: 13.082, longitude: 80.270, region_name: 'Tamil Nadu Cyclone' },
  },
  wildfire_forest: {
    disaster_type: 'wildfire', magnitude: 5.5, duration_hours: 96, affected_radius_km: 60, num_zones: 5,
    epicenter: { latitude: 30.066, longitude: 79.019, region_name: 'Uttarakhand Wildfire' },
  },
};

export default function Simulation() {
  const { simulationResult, simulationLoading, setSimulationResult, setSimulationLoading } = useStore();
  const [config, setConfig] = useState({
    disaster_type: 'flood',
    magnitude: 7.0,
    duration_hours: 48,
    affected_radius_km: 50,
    num_zones: 5,
    lat: 19.076,
    lon: 72.877,
    region: 'Mumbai Coastal',
  });

  const handlePreset = (key) => {
    const p = presets[key];
    setConfig({
      disaster_type: p.disaster_type,
      magnitude: p.magnitude,
      duration_hours: p.duration_hours,
      affected_radius_km: p.affected_radius_km,
      num_zones: p.num_zones,
      lat: p.epicenter.latitude,
      lon: p.epicenter.longitude,
      region: p.epicenter.region_name,
    });
  };

  const handleRun = async () => {
    setSimulationLoading(true);
    try {
      const result = await runSimulation({
        disaster_type: config.disaster_type,
        magnitude: config.magnitude,
        duration_hours: config.duration_hours,
        affected_radius_km: config.affected_radius_km,
        num_zones: config.num_zones,
        epicenter: {
          latitude: parseFloat(config.lat),
          longitude: parseFloat(config.lon),
          region_name: config.region,
        },
      });
      setSimulationResult(result);
    } catch (err) {
      console.error('Simulation error:', err);
      setSimulationLoading(false);
    }
  };

  const s = simulationResult;

  const radarData = s ? s.zones.map(z => ({
    zone: z.zone_name.split(' ').slice(0, 2).join(' '),
    severity: z.severity_score * 10,
    coverage: z.coverage_score,
    damage: z.damage_percentage,
  })) : [];

  return (
    <div className="page-container">
      <div className="grid-2" style={{ marginBottom: 'var(--space-lg)' }}>
        {/* Configuration */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">⚙️ Simulation Parameters</div>
          </div>

          <div style={{ marginBottom: 16 }}>
            <label className="form-label">Quick Presets</label>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
              <button className="btn btn-outline btn-sm" onClick={() => handlePreset('flood_coastal')}>🌊 Coastal Flood</button>
              <button className="btn btn-outline btn-sm" onClick={() => handlePreset('earthquake_urban')}>🔴 Urban Earthquake</button>
              <button className="btn btn-outline btn-sm" onClick={() => handlePreset('cyclone_coastal')}>🌀 Cyclone</button>
              <button className="btn btn-outline btn-sm" onClick={() => handlePreset('wildfire_forest')}>🔥 Wildfire</button>
            </div>
          </div>

          <div className="sim-form">
            <div className="form-group">
              <label className="form-label">Disaster Type</label>
              <select className="form-select" value={config.disaster_type}
                onChange={(e) => setConfig(p => ({ ...p, disaster_type: e.target.value }))}>
                {['flood', 'earthquake', 'cyclone', 'wildfire', 'tsunami', 'landslide'].map(t => (
                  <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Magnitude: {config.magnitude}</label>
              <input className="form-range" type="range" min="1" max="10" step="0.1" value={config.magnitude}
                onChange={(e) => setConfig(p => ({ ...p, magnitude: parseFloat(e.target.value) }))} />
              <div className="range-labels"><span>1.0</span><span>10.0</span></div>
            </div>

            <div className="form-group">
              <label className="form-label">Duration (hours)</label>
              <input className="form-input" type="number" value={config.duration_hours}
                onChange={(e) => setConfig(p => ({ ...p, duration_hours: parseInt(e.target.value) || 1 }))} />
            </div>

            <div className="form-group">
              <label className="form-label">Affected Radius (km)</label>
              <input className="form-input" type="number" value={config.affected_radius_km}
                onChange={(e) => setConfig(p => ({ ...p, affected_radius_km: parseFloat(e.target.value) || 1 }))} />
            </div>

            <div className="form-group">
              <label className="form-label">Number of Zones</label>
              <input className="form-input" type="number" min="1" max="20" value={config.num_zones}
                onChange={(e) => setConfig(p => ({ ...p, num_zones: parseInt(e.target.value) || 1 }))} />
            </div>

            <div className="form-group">
              <label className="form-label">Region Name</label>
              <input className="form-input" value={config.region}
                onChange={(e) => setConfig(p => ({ ...p, region: e.target.value }))} />
            </div>

            <div className="form-group">
              <label className="form-label">Latitude</label>
              <input className="form-input" type="number" step="0.001" value={config.lat}
                onChange={(e) => setConfig(p => ({ ...p, lat: e.target.value }))} />
            </div>

            <div className="form-group">
              <label className="form-label">Longitude</label>
              <input className="form-input" type="number" step="0.001" value={config.lon}
                onChange={(e) => setConfig(p => ({ ...p, lon: e.target.value }))} />
            </div>

            <div className="form-group full">
              <button className="btn btn-accent btn-lg" style={{ width: '100%' }} onClick={handleRun} disabled={simulationLoading}>
                {simulationLoading ? <><span className="loading-spinner"></span> Running Simulation...</> : '🌊 Run Disaster Simulation'}
              </button>
            </div>
          </div>
        </div>

        {/* Right panel */}
        <div>
          {s ? (
            <div className="card" style={{ marginBottom: 'var(--space-lg)' }}>
              <div className="card-header">
                <div className="card-title">🗺️ Simulated Disaster Zones</div>
              </div>
              <DisasterMap zones={s.zones} />
            </div>
          ) : (
            <div className="card" style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 16 }}>
              <div style={{ fontSize: '3rem', opacity: 0.3 }}>🌊</div>
              <p style={{ color: 'var(--text-muted)', textAlign: 'center', maxWidth: 300 }}>
                Configure parameters and run a disaster simulation to see results
              </p>
            </div>
          )}

          {s && (
            <div className="stats-grid" style={{ gridTemplateColumns: '1fr 1fr' }}>
              <div className="stat-card" style={{ '--stat-color': '#ef4444' }}>
                <span className="stat-label">Total Affected</span>
                <div className="stat-value">{(s.total_affected / 1000).toFixed(0)}K</div>
              </div>
              <div className="stat-card" style={{ '--stat-color': '#6366f1' }}>
                <span className="stat-label">Optimization</span>
                <div className="stat-value">{s.optimization_score.toFixed(0)}%</div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Simulation Results */}
      {s && (
        <>
          {/* Zone Details */}
          <div className="grid-2-1" style={{ marginBottom: 'var(--space-lg)' }}>
            <div className="card">
              <div className="card-header">
                <div className="card-title">📊 Zone Analysis</div>
              </div>
              <div style={{ overflowX: 'auto' }}>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Zone</th>
                      <th>Severity</th>
                      <th>Population</th>
                      <th>Damage</th>
                      <th>Urgency</th>
                      <th>Coverage</th>
                    </tr>
                  </thead>
                  <tbody>
                    {s.zones.map((z) => (
                      <tr key={z.zone_id}>
                        <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{z.zone_name}</td>
                        <td>
                          <span className={`severity-badge severity-${z.severity_score >= 7 ? 'critical' : z.severity_score >= 5 ? 'high' : 'moderate'}`}>
                            {z.severity_score.toFixed(1)}
                          </span>
                        </td>
                        <td style={{ fontFamily: 'JetBrains Mono' }}>{z.affected_population.toLocaleString()}</td>
                        <td style={{ fontFamily: 'JetBrains Mono', color: z.damage_percentage > 60 ? '#ef4444' : '#f59e0b' }}>
                          {z.damage_percentage.toFixed(0)}%
                        </td>
                        <td>
                          <span className={`severity-badge severity-${z.evacuation_urgency}`}>{z.evacuation_urgency}</span>
                        </td>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                            <div className="progress-bar" style={{ flex: 1, height: 5 }}>
                              <div className={`progress-fill ${z.coverage_score < 50 ? 'danger' : 'success'}`}
                                style={{ width: `${Math.min(100, z.coverage_score)}%` }}></div>
                            </div>
                            <span style={{ fontFamily: 'JetBrains Mono', fontSize: '0.75rem' }}>{z.coverage_score.toFixed(0)}%</span>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Radar Chart */}
            <div className="card">
              <div className="card-header">
                <div className="card-title">🎯 Zone Comparison</div>
              </div>
              <ResponsiveContainer width="100%" height={350}>
                <RadarChart data={radarData}>
                  <PolarGrid stroke="rgba(148,163,184,0.1)" />
                  <PolarAngleAxis dataKey="zone" tick={{ fontSize: 10, fill: '#94a3b8' }} />
                  <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 9, fill: '#64748b' }} />
                  <Radar name="Severity" dataKey="severity" stroke="#ef4444" fill="#ef4444" fillOpacity={0.2} />
                  <Radar name="Coverage" dataKey="coverage" stroke="#22c55e" fill="#22c55e" fillOpacity={0.2} />
                  <Radar name="Damage" dataKey="damage" stroke="#f59e0b" fill="#f59e0b" fillOpacity={0.2} />
                  <Tooltip contentStyle={{ background: 'var(--surface-card)', border: '1px solid var(--surface-border)', borderRadius: 10 }} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Timeline & Evacuation */}
          <div className="grid-2" style={{ marginBottom: 'var(--space-lg)' }}>
            <div className="card">
              <div className="card-header">
                <div className="card-title">⏳ Event Timeline</div>
              </div>
              <div className="timeline">
                {s.timeline.map((evt, i) => (
                  <div key={i} className={`timeline-item ${evt.severity}`}>
                    <div className="timeline-time">T+{evt.time_offset_hours}h</div>
                    <div className="timeline-title">{evt.event}</div>
                    <div className="timeline-desc">{evt.description}</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div className="card-title">🛤️ Evacuation Routes</div>
              </div>
              {s.evacuation_routes.map((route, i) => (
                <div key={i} style={{
                  padding: 'var(--space-md)', marginBottom: 8,
                  background: 'var(--gray-800)', borderRadius: 'var(--radius-md)',
                  border: '1px solid var(--surface-border)',
                }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                    <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>{route.from_zone} → {route.to_safe_point}</span>
                    <span className={`severity-badge severity-${route.route_status === 'clear' ? 'low' : route.route_status === 'congested' ? 'critical' : 'moderate'}`}>
                      {route.route_status}
                    </span>
                  </div>
                  <div style={{ display: 'flex', gap: 'var(--space-lg)', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                    <span>📏 {route.distance_km}km</span>
                    <span>⏱️ {route.estimated_time_minutes}min</span>
                    <span>🚗 {route.recommended_transport}</span>
                    <span>👥 {route.capacity_people.toLocaleString()}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* AI Summary */}
          <div className="ai-explanation">
            <div className="ai-explanation-header">🤖 Simulation Summary</div>
            <div className="ai-explanation-text">{s.ai_summary}</div>
          </div>
        </>
      )}
    </div>
  );
}

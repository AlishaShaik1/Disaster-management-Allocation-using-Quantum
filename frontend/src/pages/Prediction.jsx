import React, { useState } from 'react';
import useStore from '../store/useStore';
import { predictDisaster } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const DISASTER_COLORS = {
  flood: '#3b82f6', earthquake: '#f59e0b', cyclone: '#8b5cf6',
  wildfire: '#ef4444', tsunami: '#06b6d4', landslide: '#84cc16',
  drought: '#d97706',
};

const DISASTER_ICONS = {
  flood: '🌊', earthquake: '🔴', cyclone: '🌀',
  wildfire: '🔥', tsunami: '🌊', landslide: '⛰️',
  drought: '🏜️',
};

export default function Prediction() {
  const { predictionResult, predictionLoading, setPredictionResult, setPredictionLoading } = useStore();
  const [form, setForm] = useState({
    region_name: 'Mumbai Coastal',
    latitude: 19.076,
    longitude: 72.877,
    population: 150000,
    area_km2: 250,
    temperature: 32,
    humidity: 85,
    wind_speed: 45,
    precipitation: 120,
    pressure: 1005,
    elevation: 10,
    proximity_to_water: 2,
    vegetation_index: 0.4,
    seismic_activity: 2.1,
    depth: 10,
    historical_events: 8,
  });

  const update = (key, val) => setForm(p => ({ ...p, [key]: val }));

  const handlePasteParse = (e) => {
    const text = e.target.value;
    const lines = text.split('\n');
    const newForm = { ...form };
    
    lines.forEach(line => {
      const parts = line.split(':');
      if (parts.length === 2) {
        const key = parts[0].trim().toLowerCase();
        // Remove non-numeric characters except dots and minus
        const valStr = parts[1].replace(/[^0-9.-]/g, '');
        const val = parseFloat(valStr);
        
        if (!isNaN(val)) {
          if (key.includes('temp')) newForm.temperature = val;
          else if (key.includes('humid')) newForm.humidity = val;
          else if (key.includes('wind')) newForm.wind_speed = val;
          else if (key.includes('precip')) newForm.precipitation = val;
          else if (key.includes('pressure')) newForm.pressure = val;
          else if (key.includes('elev')) newForm.elevation = val;
          else if (key.includes('water')) newForm.proximity_to_water = val;
          else if (key.includes('seismic') || key.includes('mag')) newForm.seismic_activity = val;
          else if (key.includes('depth')) newForm.depth = val;
          else if (key.includes('ndvi') || key.includes('vegetation')) newForm.vegetation_index = val;
        }
      }
    });
    setForm(newForm);
  };

  const handlePredict = async () => {
    setPredictionLoading(true);
    try {
      const result = await predictDisaster({
        location: {
          latitude: parseFloat(form.latitude),
          longitude: parseFloat(form.longitude),
          region_name: form.region_name,
          population: parseInt(form.population),
          area_km2: parseFloat(form.area_km2),
        },
        weather_data: {
          temperature: parseFloat(form.temperature),
          humidity: parseFloat(form.humidity),
          wind_speed: parseFloat(form.wind_speed),
          precipitation: parseFloat(form.precipitation),
          pressure: parseFloat(form.pressure),
        },
        elevation: parseFloat(form.elevation),
        proximity_to_water: parseFloat(form.proximity_to_water),
        vegetation_index: parseFloat(form.vegetation_index),
        seismic_activity: parseFloat(form.seismic_activity),
        depth: parseFloat(form.depth),
        historical_events: parseInt(form.historical_events),
      });
      setPredictionResult(result);
    } catch (err) {
      console.error('Prediction error:', err);
      setPredictionLoading(false);
    }
  };

  const r = predictionResult;

  const chartData = r ? r.predictions.map(p => ({
    name: p.disaster_type.charAt(0).toUpperCase() + p.disaster_type.slice(1),
    probability: Math.round(p.probability * 100),
    fill: DISASTER_COLORS[p.disaster_type] || '#6366f1',
  })) : [];

  return (
    <div className="page-container">
      <div className="grid-1-2">
        {/* Input Form */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">🔮 Prediction Parameters</div>
          </div>

          <div className="form-group" style={{ marginBottom: 'var(--space-md)', background: 'rgba(59, 130, 246, 0.05)', padding: '10px', borderRadius: '8px', border: '1px dashed rgba(59, 130, 246, 0.3)' }}>
            <label className="form-label" style={{ color: 'var(--primary-400)' }}>📋 Quick Paste Data (From ChatGPT)</label>
            <textarea 
              className="form-input" 
              placeholder="Paste text like:&#10;Temp (°C): 44&#10;Humidity (%): 15..."
              onChange={handlePasteParse}
              style={{ minHeight: '80px', fontSize: '0.8rem', fontFamily: 'JetBrains Mono', resize: 'vertical' }}
            />
            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '4px' }}>
              Paste formatted data here to automatically fill the fields below.
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Region Name</label>
            <input className="form-input" value={form.region_name} onChange={(e) => update('region_name', e.target.value)} />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
            <div className="form-group">
              <label className="form-label">Latitude</label>
              <input className="form-input" type="number" step="0.001" value={form.latitude} onChange={(e) => update('latitude', e.target.value)} />
            </div>
            <div className="form-group">
              <label className="form-label">Longitude</label>
              <input className="form-input" type="number" step="0.001" value={form.longitude} onChange={(e) => update('longitude', e.target.value)} />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
            <div className="form-group">
              <label className="form-label">Population</label>
              <input className="form-input" type="number" value={form.population} onChange={(e) => update('population', e.target.value)} />
            </div>
            <div className="form-group">
              <label className="form-label">Area (km²)</label>
              <input className="form-input" type="number" value={form.area_km2} onChange={(e) => update('area_km2', e.target.value)} />
            </div>
          </div>

          <div className="sidebar-section-label" style={{ padding: '12px 0 8px' }}>Weather Data</div>
          
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
            {[
              { key: 'temperature', label: 'Temp (°C)', icon: '🌡️' },
              { key: 'humidity', label: 'Humidity (%)', icon: '💧' },
              { key: 'wind_speed', label: 'Wind (km/h)', icon: '💨' },
              { key: 'precipitation', label: 'Precip (mm)', icon: '🌧️' },
              { key: 'pressure', label: 'Pressure (hPa)', icon: '📊' },
              { key: 'elevation', label: 'Elevation (m)', icon: '⛰️' },
              { key: 'proximity_to_water', label: 'Water Dist (km)', icon: '🌊' },
              { key: 'seismic_activity', label: 'Seismic (mag)', icon: '📡' },
              { key: 'depth', label: 'Eq Depth (km)', icon: '🌍' },
            ].map(({ key, label, icon }) => (
              <div key={key} className="form-group" style={{ marginBottom: 6 }}>
                <label className="form-label" style={{ fontSize: '0.7rem' }}>{icon} {label}</label>
                <input className="form-input" type="number" step="0.1" value={form[key]}
                  onChange={(e) => update(key, e.target.value)} style={{ padding: '8px 10px' }} />
              </div>
            ))}
          </div>

          <div className="form-group">
            <label className="form-label">Vegetation Index (NDVI): {form.vegetation_index}</label>
            <input className="form-range" type="range" min="0" max="1" step="0.05" value={form.vegetation_index}
              onChange={(e) => update('vegetation_index', e.target.value)} />
          </div>

          <div className="form-group">
            <label className="form-label">Historical Events</label>
            <input className="form-input" type="number" min="0" value={form.historical_events}
              onChange={(e) => update('historical_events', e.target.value)} />
          </div>

          <button className="btn btn-primary btn-lg" style={{ width: '100%' }} onClick={handlePredict} disabled={predictionLoading}>
            {predictionLoading ? <><span className="loading-spinner"></span> Analyzing...</> : '🔮 Run Multi-Hazard Prediction'}
          </button>
        </div>

        {/* Results */}
        <div>
          {r ? (
            <>
              {/* Overall Risk */}
              <div className="stat-card" style={{
                '--stat-color': r.overall_risk_score > 60 ? '#ef4444' : '#f59e0b',
                marginBottom: 'var(--space-lg)',
                textAlign: 'center',
              }}>
                <span className="stat-label">Overall Risk Score</span>
                <div className="stat-value" style={{
                  fontSize: '3rem',
                  color: r.overall_risk_score > 60 ? '#ef4444' : r.overall_risk_score > 40 ? '#f59e0b' : '#22c55e',
                }}>
                  {r.overall_risk_score.toFixed(1)}
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: 4 }}>out of 100</div>
              </div>

              {/* Chart */}
              <div className="card" style={{ marginBottom: 'var(--space-lg)' }}>
                <div className="card-header">
                  <div className="card-title">📊 Disaster Probability Analysis</div>
                </div>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={chartData} margin={{ left: 10 }}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                    <YAxis domain={[0, 100]} unit="%" />
                    <Tooltip formatter={(v) => `${v}%`} contentStyle={{ background: 'var(--surface-card)', border: '1px solid var(--surface-border)', borderRadius: 10 }} />
                    <Bar dataKey="probability" radius={[6, 6, 0, 0]} barSize={40}>
                      {chartData.map((entry, i) => (
                        <Cell key={i} fill={entry.fill} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
              
              {/* Primary Threat Highlight */}
              {r.predictions.length > 0 && (
                <div className="card" style={{ 
                  marginBottom: 'var(--space-lg)', 
                  border: '2px solid #ef4444',
                  background: 'rgba(239, 68, 68, 0.05)',
                  position: 'relative',
                  overflow: 'hidden'
                }}>
                  <div style={{ 
                    position: 'absolute', top: 0, right: 0, 
                    background: '#ef4444', color: 'white', 
                    padding: '4px 12px', fontSize: '0.7rem', 
                    fontWeight: 800, borderBottomLeftRadius: 8,
                    letterSpacing: '1px'
                  }}>
                    🚨 PRIMARY THREAT
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 16, padding: '8px 0' }}>
                    <div style={{ fontSize: '3rem' }}>{DISASTER_ICONS[r.predictions[0].disaster_type]}</div>
                    <div>
                      <h3 style={{ margin: 0, textTransform: 'uppercase', letterSpacing: '1px' }}>
                        {r.predictions[0].disaster_type} Detected
                      </h3>
                      <p style={{ margin: '4px 0 0', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                        This is the highest priority risk based on current conditions.
                      </p>
                    </div>
                  </div>
                </div>
              )}

              {/* Prediction Cards */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--space-md)', marginBottom: 'var(--space-lg)' }}>
                {r.predictions.map((pred, idx) => (
                  <div key={pred.disaster_type} className="card" style={{
                    borderLeft: `3px solid ${DISASTER_COLORS[pred.disaster_type]}`,
                    opacity: idx === 0 ? 1 : 0.8,
                    transform: idx === 0 ? 'scale(1.02)' : 'scale(1)',
                    transition: 'all 0.3s ease',
                    boxShadow: idx === 0 ? '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)' : 'none'
                  }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                      <span style={{ fontWeight: 700, fontSize: '0.9rem' }}>
                        {DISASTER_ICONS[pred.disaster_type]} {pred.disaster_type.charAt(0).toUpperCase() + pred.disaster_type.slice(1)}
                      </span>
                      <span className={`severity-badge severity-${pred.severity_level}`}>{pred.severity_level}</span>
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8, fontSize: '0.8rem' }}>
                      <div>
                        <div style={{ color: 'var(--text-muted)', fontSize: '0.7rem' }}>Probability</div>
                        <div style={{ fontWeight: 700, fontFamily: 'JetBrains Mono', color: DISASTER_COLORS[pred.disaster_type] }}>
                          {(pred.probability * 100).toFixed(1)}%
                        </div>
                      </div>
                      <div>
                        <div style={{ color: 'var(--text-muted)', fontSize: '0.7rem' }}>Severity</div>
                        <div style={{ fontWeight: 700, fontFamily: 'JetBrains Mono' }}>{pred.severity_score}/10</div>
                      </div>
                      <div>
                        <div style={{ color: 'var(--text-muted)', fontSize: '0.7rem' }}>Affected Area</div>
                        <div style={{ fontFamily: 'JetBrains Mono' }}>{pred.affected_area_km2} km²</div>
                      </div>
                      <div>
                        <div style={{ color: 'var(--text-muted)', fontSize: '0.7rem' }}>Population</div>
                        <div style={{ fontFamily: 'JetBrains Mono' }}>{pred.affected_population.toLocaleString()}</div>
                      </div>
                    </div>
                    <div style={{ marginTop: 8, fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                      Confidence: {(pred.confidence * 100).toFixed(0)}% · Risk factors: {pred.risk_factors.length}
                    </div>
                    <div className="progress-bar" style={{ marginTop: 8, height: 4 }}>
                      <div className="progress-fill" style={{
                        width: `${pred.probability * 100}%`,
                        background: DISASTER_COLORS[pred.disaster_type],
                      }}></div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Recommendation */}
              <div className="card" style={{ marginBottom: 'var(--space-lg)', borderLeft: '3px solid var(--warning-500)' }}>
                <div className="card-title" style={{ marginBottom: 8 }}>📢 Recommendation</div>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', lineHeight: 1.7 }}>{r.recommendation}</p>
              </div>

              {/* AI Explanation */}
              <div className="ai-explanation">
                <div className="ai-explanation-header">🤖 AI Multi-Hazard Analysis</div>
                <div className="ai-explanation-text">{r.ai_explanation}</div>
              </div>
            </>
          ) : (
            <div className="card" style={{ height: 400, display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 16 }}>
              <div style={{ fontSize: '3.5rem', opacity: 0.2 }}>🔮</div>
              <p style={{ color: 'var(--text-muted)', textAlign: 'center', maxWidth: 300 }}>
                Enter location and weather data, then run prediction to see multi-hazard risk analysis
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

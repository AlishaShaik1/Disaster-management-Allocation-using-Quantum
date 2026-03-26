import React, { useEffect } from 'react';
import useStore from '../store/useStore';
import { getDashboardOverview } from '../services/api';
import DisasterMap from '../components/DisasterMap';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const severityBadge = (level) => {
  const cls = `severity-badge severity-${level}`;
  return <span className={cls}>{level}</span>;
};

const disasterBadge = (type) => {
  const icons = { flood: '🌊', earthquake: '🔴', cyclone: '🌀', wildfire: '🔥', tsunami: '🌊', landslide: '⛰️' };
  const cls = `disaster-badge disaster-${type}`;
  return <span className={cls}>{icons[type] || '⚠️'} {type}</span>;
};

export default function Dashboard() {
  const { dashboardData, dashboardLoading, setDashboardData, setDashboardLoading } = useStore();
  const [error, setError] = React.useState(null);

  const load = React.useCallback(async () => {
    setDashboardLoading(true);
    setError(null);
    try {
      const data = await getDashboardOverview();
      setDashboardData(data);
    } catch (err) {
      console.error('Dashboard load error:', err);
      setError('Backend unreachable. Make sure the server is running on port 8000.');
      setDashboardLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, []);

  if (error) {
    return (
      <div className="loading-overlay" style={{ flexDirection: 'column', gap: 16 }}>
        <div style={{ fontSize: '3rem' }}>⚠️</div>
        <span style={{ color: '#ef4444', fontWeight: 600 }}>Connection Error</span>
        <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem', textAlign: 'center', maxWidth: 400 }}>{error}</span>
        <button className="btn btn-primary" onClick={load} style={{ marginTop: 8 }}>🔄 Retry</button>
      </div>
    );
  }

  if (dashboardLoading || !dashboardData) {
    return (
      <div className="loading-overlay">
        <div className="loading-spinner lg"></div>
        <span>Loading disaster intelligence data...</span>
      </div>
    );
  }

  const d = dashboardData;
  const resourceData = Object.entries(d.resource_utilization).map(([key, val]) => ({
    name: key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
    utilization: Math.round(val * 100),
    fill: val > 0.8 ? '#ef4444' : val > 0.6 ? '#f59e0b' : '#22c55e',
  }));

  return (
    <div className="page-container">
      {/* Stats */}
      <div className="stats-grid">
        <div className="stat-card" style={{ '--stat-color': '#ef4444' }}>
          <div className="stat-card-top">
            <span className="stat-label">Active Disasters</span>
            <div className="stat-icon" style={{ background: 'rgba(239, 68, 68, 0.15)' }}>🚨</div>
          </div>
          <div className="stat-value">{d.active_disasters}</div>
          <div className="stat-change negative">⬆ 2 in last 24h</div>
        </div>

        <div className="stat-card" style={{ '--stat-color': '#f59e0b' }}>
          <div className="stat-card-top">
            <span className="stat-label">Affected Population</span>
            <div className="stat-icon" style={{ background: 'rgba(245, 158, 11, 0.15)' }}>👥</div>
          </div>
          <div className="stat-value">{(d.total_affected_population / 1000).toFixed(0)}K</div>
          <div className="stat-change negative">Across all zones</div>
        </div>

        <div className="stat-card" style={{ '--stat-color': '#6366f1' }}>
          <div className="stat-card-top">
            <span className="stat-label">Resources Deployed</span>
            <div className="stat-icon" style={{ background: 'rgba(99, 102, 241, 0.15)' }}>🚀</div>
          </div>
          <div className="stat-value">{d.resources_deployed}</div>
          <div className="stat-change positive">↑ 12% vs baseline</div>
        </div>

        <div className="stat-card" style={{ '--stat-color': '#06b6d4' }}>
          <div className="stat-card-top">
            <span className="stat-label">Optimization Score</span>
            <div className="stat-icon" style={{ background: 'rgba(6, 182, 212, 0.15)' }}>⚛️</div>
          </div>
          <div className="stat-value">{d.optimization_score}%</div>
          <div className="stat-change positive">↑ QAOA optimized</div>
        </div>

        <div className="stat-card" style={{ '--stat-color': '#22c55e' }}>
          <div className="stat-card-top">
            <span className="stat-label">Response Efficiency</span>
            <div className="stat-icon" style={{ background: 'rgba(34, 197, 94, 0.15)' }}>✅</div>
          </div>
          <div className="stat-value">{d.response_efficiency}%</div>
          <div className="stat-change positive">↑ 5.3% this week</div>
        </div>
      </div>

      {/* Map + Zones */}
      <div className="grid-2-1" style={{ marginBottom: 'var(--space-lg)' }}>
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">🗺️ Disaster Intelligence Map</div>
              <div className="card-subtitle">Real-time affected zones & severity markers</div>
            </div>
          </div>
          <DisasterMap zones={d.zones} />
        </div>

        <div className="card">
          <div className="card-header">
            <div className="card-title">📊 Resource Utilization</div>
          </div>
          <ResponsiveContainer width="100%" height={380}>
            <BarChart data={resourceData} layout="vertical" margin={{ left: 20 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" domain={[0, 100]} unit="%" />
              <YAxis type="category" dataKey="name" width={100} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v) => `${v}%`} />
              <Bar dataKey="utilization" radius={[0, 6, 6, 0]} barSize={16}>
                {resourceData.map((entry, i) => (
                  <Cell key={i} fill={entry.fill} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Active Zones Table */}
      <div className="card" style={{ marginBottom: 'var(--space-lg)' }}>
        <div className="card-header">
          <div className="card-title">🏗️ Active Disaster Zones</div>
          <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{d.zones.length} zones monitored</span>
        </div>
        <div style={{ overflowX: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Zone</th>
                <th>Type</th>
                <th>Severity</th>
                <th>Population</th>
                <th>Resources</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {d.zones.map((zone) => (
                <tr key={zone.zone_id}>
                  <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>
                    {zone.zone_name}
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                      {zone.latitude.toFixed(2)}°N, {zone.longitude.toFixed(2)}°E
                    </div>
                  </td>
                  <td>{disasterBadge(zone.disaster_type)}</td>
                  <td>{severityBadge(zone.severity_level)}</td>
                  <td style={{ fontFamily: 'JetBrains Mono', fontWeight: 600 }}>
                    {zone.affected_population.toLocaleString()}
                  </td>
                  <td>
                    <span style={{ fontFamily: 'JetBrains Mono', fontWeight: 600, color: 'var(--accent-400)' }}>
                      {zone.resources_deployed} units
                    </span>
                  </td>
                  <td>
                    <span className={`severity-badge ${zone.status === 'active' ? 'severity-critical' : zone.status === 'warning' ? 'severity-moderate' : 'severity-low'}`}>
                      {zone.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Recent Predictions */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">🔮 Recent AI Predictions</div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: 'var(--space-md)' }}>
          {d.recent_predictions.map((pred) => (
            <div key={pred.id} style={{
              padding: 'var(--space-md)',
              background: 'var(--gray-800)',
              borderRadius: 'var(--radius-md)',
              border: '1px solid var(--surface-border)',
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                <span style={{ fontWeight: 600 }}>{pred.region}</span>
                {disasterBadge(pred.disaster_type)}
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: 6 }}>
                <span style={{ color: 'var(--text-muted)' }}>Probability</span>
                <span style={{ fontFamily: 'JetBrains Mono', fontWeight: 700, color: pred.probability > 0.7 ? '#ef4444' : '#f59e0b' }}>
                  {(pred.probability * 100).toFixed(1)}%
                </span>
              </div>
              <div className="progress-bar">
                <div className={`progress-fill ${pred.probability > 0.7 ? 'danger' : ''}`} style={{ width: `${pred.probability * 100}%` }}></div>
              </div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: 6 }}>
                Severity: {pred.severity}/10
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

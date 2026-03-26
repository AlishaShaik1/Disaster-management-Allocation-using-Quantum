import React, { useEffect } from 'react';
import useStore from '../store/useStore';
import { getAnalyticsData } from '../services/api';
import {
  LineChart, Line, AreaChart, Area, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  Cell, PieChart, Pie, Legend,
} from 'recharts';

const COLORS = ['#3b82f6', '#f59e0b', '#8b5cf6', '#ef4444', '#06b6d4', '#84cc16'];

export default function Analytics() {
  const { analyticsData, analyticsLoading, setAnalyticsData, setAnalyticsLoading } = useStore();
  const [error, setError] = React.useState(null);

  const load = React.useCallback(async () => {
    setAnalyticsLoading(true);
    setError(null);
    try {
      const data = await getAnalyticsData();
      setAnalyticsData(data);
    } catch (err) {
      console.error('Analytics load error:', err);
      setError('Backend unreachable. Make sure the server is running on port 8000.');
      setAnalyticsLoading(false);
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

  if (analyticsLoading || !analyticsData) {
    return (
      <div className="loading-overlay">
        <div className="loading-spinner lg"></div>
        <span>Loading analytics data...</span>
      </div>
    );
  }

  const a = analyticsData;
  const m = a.efficiency_metrics;

  return (
    <div className="page-container">
      {/* KPI Cards */}
      <div className="stats-grid">
        {[
          { label: 'Avg Response Time', value: `${m.avg_response_time_min}m`, color: '#6366f1', icon: '⏱️' },
          { label: 'Resource Utilization', value: `${m.resource_utilization_pct}%`, color: '#06b6d4', icon: '📦' },
          { label: 'Prediction Accuracy', value: `${m.prediction_accuracy_pct}%`, color: '#22c55e', icon: '🎯' },
          { label: 'Coverage Rate', value: `${m.coverage_pct}%`, color: '#f59e0b', icon: '🗺️' },
          { label: 'Quantum Advantage', value: `${m.quantum_optimization_improvement_pct}%`, color: '#8b5cf6', icon: '⚛️' },
          { label: 'Lives Assisted', value: `${(m.lives_assisted / 1000).toFixed(0)}K`, color: '#ef4444', icon: '❤️' },
        ].map((s, i) => (
          <div key={i} className="stat-card" style={{ '--stat-color': s.color }}>
            <div className="stat-card-top">
              <span className="stat-label">{s.label}</span>
              <div className="stat-icon" style={{ background: `${s.color}22` }}>{s.icon}</div>
            </div>
            <div className="stat-value">{s.value}</div>
          </div>
        ))}
      </div>

      {/* Charts Row 1 */}
      <div className="grid-2" style={{ marginBottom: 'var(--space-lg)' }}>
        {/* Response Times */}
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">⏱️ Response Times (30 Days)</div>
              <div className="card-subtitle">Average response time vs target</div>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={a.response_times}>
              <defs>
                <linearGradient id="responseGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#6366f1" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#6366f1" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} tickFormatter={(v) => v.slice(5)} />
              <YAxis unit="m" />
              <Tooltip contentStyle={{ background: 'var(--surface-card)', border: '1px solid var(--surface-border)', borderRadius: 10 }} />
              <Area type="monotone" dataKey="avg_response_minutes" stroke="#6366f1" fill="url(#responseGrad)" strokeWidth={2} />
              <Line type="monotone" dataKey="target_minutes" stroke="#ef4444" strokeDasharray="5 5" dot={false} strokeWidth={1.5} />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Coverage History */}
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">🗺️ Coverage History (30 Days)</div>
              <div className="card-subtitle">Resource coverage percentage vs target</div>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={a.coverage_history}>
              <defs>
                <linearGradient id="coverageGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#22c55e" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#22c55e" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} tickFormatter={(v) => v.slice(5)} />
              <YAxis domain={[50, 100]} unit="%" />
              <Tooltip contentStyle={{ background: 'var(--surface-card)', border: '1px solid var(--surface-border)', borderRadius: 10 }} />
              <Area type="monotone" dataKey="coverage_percent" stroke="#22c55e" fill="url(#coverageGrad)" strokeWidth={2} />
              <Line type="monotone" dataKey="target_percent" stroke="#f59e0b" strokeDasharray="5 5" dot={false} strokeWidth={1.5} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid-2" style={{ marginBottom: 'var(--space-lg)' }}>
        {/* Resource Usage */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">📦 Resource Utilization</div>
          </div>
          <div style={{ overflowX: 'auto' }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Resource</th>
                  <th>Used / Total</th>
                  <th>Utilization</th>
                  <th>Efficiency</th>
                </tr>
              </thead>
              <tbody>
                {a.resource_usage.map((r, i) => (
                  <tr key={i}>
                    <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{r.resource}</td>
                    <td style={{ fontFamily: 'JetBrains Mono' }}>
                      <span style={{ color: 'var(--accent-400)' }}>{r.used}</span>
                      <span style={{ color: 'var(--text-muted)' }}> / {r.total}</span>
                    </td>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                        <div className="progress-bar" style={{ flex: 1, height: 6 }}>
                          <div className={`progress-fill ${r.used / r.total > 0.85 ? 'danger' : 'success'}`}
                            style={{ width: `${(r.used / r.total) * 100}%` }}></div>
                        </div>
                        <span style={{ fontFamily: 'JetBrains Mono', fontSize: '0.75rem' }}>
                          {((r.used / r.total) * 100).toFixed(0)}%
                        </span>
                      </div>
                    </td>
                    <td style={{ fontFamily: 'JetBrains Mono', fontWeight: 600, color: r.efficiency > 90 ? '#22c55e' : '#f59e0b' }}>
                      {r.efficiency}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Disaster Frequency */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">📊 Disaster Frequency by Type</div>
          </div>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie data={a.disaster_frequency} dataKey="count" nameKey="type" cx="50%" cy="50%"
                innerRadius={60} outerRadius={100} stroke="var(--surface-card)" strokeWidth={3} paddingAngle={3}>
                {a.disaster_frequency.map((entry, i) => (
                  <Cell key={i} fill={entry.color || COLORS[i]} />
                ))}
              </Pie>
              <Tooltip contentStyle={{ background: 'var(--surface-card)', border: '1px solid var(--surface-border)', borderRadius: 10 }} />
              <Legend wrapperStyle={{ fontSize: '0.75rem' }} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Prediction Accuracy */}
      <div className="card">
        <div className="card-header">
          <div>
            <div className="card-title">🎯 Prediction Accuracy Over Time</div>
            <div className="card-subtitle">Model accuracy improvement across versions</div>
          </div>
        </div>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={a.prediction_accuracy} margin={{ left: 10 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" tick={{ fontSize: 10 }} tickFormatter={(v) => v.slice(2)} />
            <YAxis domain={[60, 100]} unit="%" />
            <Tooltip
              contentStyle={{ background: 'var(--surface-card)', border: '1px solid var(--surface-border)', borderRadius: 10 }}
              formatter={(v, name) => [`${v}%`, name === 'accuracy' ? 'Accuracy' : name]}
              labelFormatter={(label) => `Month: ${label}`}
            />
            <Line type="monotone" dataKey="accuracy" stroke="#8b5cf6" strokeWidth={2.5} dot={{ fill: '#8b5cf6', r: 4 }}
              activeDot={{ r: 6, fill: '#a78bfa' }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

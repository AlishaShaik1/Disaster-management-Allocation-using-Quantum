import React, { useState } from 'react';
import useStore from '../store/useStore';
import { allocateResources } from '../services/api';
import DisasterMap from '../components/DisasterMap';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

const COLORS = ['#6366f1', '#06b6d4', '#22c55e', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];

const defaultZones = [
  { zone_id: "z1", zone_name: "Mumbai Coastal", latitude: 19.076, longitude: 72.877, severity_score: 8.2, affected_population: 150000, accessibility_score: 0.6,
    demand: { food_packets: 7500, water_liters: 45000, medical_teams: 8, rescue_teams: 7, ambulances: 5, temporary_shelters: 150, blankets: 4500, first_aid_kits: 1500 }},
  { zone_id: "z2", zone_name: "Chennai Delta", latitude: 13.082, longitude: 80.270, severity_score: 6.5, affected_population: 89000, accessibility_score: 0.7,
    demand: { food_packets: 4500, water_liters: 26700, medical_teams: 5, rescue_teams: 4, ambulances: 3, temporary_shelters: 89, blankets: 2670, first_aid_kits: 890 }},
  { zone_id: "z3", zone_name: "Gujarat Kutch", latitude: 23.215, longitude: 69.666, severity_score: 7.8, affected_population: 200000, accessibility_score: 0.4,
    demand: { food_packets: 10000, water_liters: 60000, medical_teams: 10, rescue_teams: 8, ambulances: 6, temporary_shelters: 200, blankets: 6000, first_aid_kits: 2000 }},
  { zone_id: "z4", zone_name: "Kerala Backwaters", latitude: 9.931, longitude: 76.267, severity_score: 5.9, affected_population: 78000, accessibility_score: 0.5,
    demand: { food_packets: 3900, water_liters: 23400, medical_teams: 4, rescue_teams: 4, ambulances: 3, temporary_shelters: 78, blankets: 2340, first_aid_kits: 780 }},
  { zone_id: "z5", zone_name: "Assam Brahmaputra", latitude: 26.200, longitude: 92.937, severity_score: 7.1, affected_population: 125000, accessibility_score: 0.3,
    demand: { food_packets: 6250, water_liters: 37500, medical_teams: 7, rescue_teams: 6, ambulances: 4, temporary_shelters: 125, blankets: 3750, first_aid_kits: 1250 }},
];

export default function Allocation() {
  const { allocationResult, allocationLoading, setAllocationResult, setAllocationLoading } = useStore();
  const [method, setMethod] = useState('hybrid');
  const [ibmApiKey, setIbmApiKey] = useState('');
  const [ibmCrn, setIbmCrn] = useState('');
  const [resources, setResources] = useState({
    rescue_teams: 15, medical_teams: 12, helicopters: 8,
    food_trucks: 40, ambulances: 20, boats: 15, drones: 25,
  });

  const handleOptimize = async () => {
    setAllocationLoading(true);
    try {
      const result = await allocateResources({
        available_resources: resources,
        zones: defaultZones,
        optimization_method: method,
        max_iterations: 100,
        priority_weight: 0.7,
        ibm_api_key: (method === 'qaoa' || method === 'hybrid') ? ibmApiKey : undefined,
        ibm_crn: (method === 'qaoa' || method === 'hybrid') ? ibmCrn : undefined,
      });
      setAllocationResult(result);
    } catch (err) {
      console.error('Optimization error:', err);
      setAllocationLoading(false);
    }
  };

  const r = allocationResult;

  const pieData = r ? r.allocations.map((a) => ({
    name: a.zone_name,
    value: a.rescue_teams + a.medical_teams + a.helicopters + a.food_trucks + a.ambulances + a.boats + a.drones,
  })) : [];

  return (
    <div className="page-container">
      <div className="grid-2" style={{ marginBottom: 'var(--space-lg)' }}>
        {/* Configuration Panel */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">⚙️ Optimization Configuration</div>
          </div>

          <div className="form-group">
            <label className="form-label">Optimization Method</label>
            <select className="form-select" value={method} onChange={(e) => setMethod(e.target.value)}>
              <option value="qaoa">QAOA (Quantum)</option>
              <option value="classical">Classical (Greedy)</option>
              <option value="hybrid">Hybrid (Best of Both)</option>
            </select>
          </div>

          {(method === 'qaoa' || method === 'hybrid') && (
            <div style={{ background: 'var(--gray-800)', padding: 12, borderRadius: 8, marginBottom: 16, border: '1px solid var(--surface-border)' }}>
              <div style={{ fontSize: '0.8rem', fontWeight: 600, color: '#06b6d4', marginBottom: 8 }}>⚛️ IBM Quantum Integration</div>
              <div className="form-group" style={{ marginBottom: 8 }}>
                <label className="form-label" style={{ fontSize: '0.7rem' }}>IBM Quantum API Key</label>
                <input
                  className="form-input"
                  type="password"
                  placeholder="Enter API Key"
                  value={ibmApiKey}
                  onChange={(e) => setIbmApiKey(e.target.value)}
                  style={{ padding: '6px 10px', fontSize: '0.8rem' }}
                />
              </div>
              <div className="form-group" style={{ marginBottom: 8 }}>
                <label className="form-label" style={{ fontSize: '0.7rem' }}>IBM Cloud CRN</label>
                <input
                  className="form-input"
                  type="text"
                  placeholder="Enter Instance CRN"
                  value={ibmCrn}
                  onChange={(e) => setIbmCrn(e.target.value)}
                  style={{ padding: '6px 10px', fontSize: '0.8rem' }}
                />
              </div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                Leave blank to run quantum simulation locally via Qiskit Aer. Provide real credentials to run on IBM Quantum hardware.
              </div>
            </div>
          )}

          <div style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 12 }}>
            Available Resources
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
            {Object.entries(resources).map(([key, val]) => (
              <div key={key} className="form-group" style={{ marginBottom: 8 }}>
                <label className="form-label" style={{ fontSize: '0.7rem' }}>
                  {key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                </label>
                <input
                  className="form-input"
                  type="number"
                  min={0}
                  value={val}
                  onChange={(e) => setResources(prev => ({ ...prev, [key]: parseInt(e.target.value) || 0 }))}
                  style={{ padding: '8px 10px' }}
                />
              </div>
            ))}
          </div>

          <button className="btn btn-primary btn-lg" style={{ width: '100%', marginTop: 12 }} onClick={handleOptimize} disabled={allocationLoading}>
            {allocationLoading ? <><span className="loading-spinner"></span> Optimizing...</> : '⚛️ Run Quantum Optimization'}
          </button>
        </div>

        {/* Target Zones */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">🎯 Target Disaster Zones</div>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{defaultZones.length} zones</span>
          </div>
          <DisasterMap zones={defaultZones} />
        </div>
      </div>

      {/* Results */}
      {r && (
        <>
          {/* Score Cards */}
          <div className="stats-grid" style={{ marginBottom: 'var(--space-lg)' }}>
            <div className="stat-card" style={{ '--stat-color': '#6366f1' }}>
              <span className="stat-label">Optimization Score</span>
              <div className="stat-value">{r.optimization_score}%</div>
            </div>
            <div className="stat-card" style={{ '--stat-color': '#06b6d4' }}>
              <span className="stat-label">Total Coverage</span>
              <div className="stat-value">{r.total_coverage}%</div>
            </div>
            <div className="stat-card" style={{ '--stat-color': '#22c55e' }}>
              <span className="stat-label">Method Used</span>
              <div className="stat-value" style={{ fontSize: '1.2rem' }}>{r.optimization_method.toUpperCase()}</div>
            </div>
            <div className="stat-card" style={{ '--stat-color': '#f59e0b' }}>
              <span className="stat-label">Quantum Advantage</span>
              <div className="stat-value">{r.quantum_advantage != null ? `${r.quantum_advantage}%` : 'N/A'}</div>
            </div>
          </div>

          <div className="grid-2-1" style={{ marginBottom: 'var(--space-lg)' }}>
            {/* Allocation Table */}
            <div className="card">
              <div className="card-header">
                <div className="card-title">📋 Optimal Allocation Plan</div>
              </div>
              <div style={{ overflowX: 'auto' }}>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Zone</th>
                      <th>Priority</th>
                      <th>Rescue</th>
                      <th>Medical</th>
                      <th>Heli</th>
                      <th>Food</th>
                      <th>Coverage</th>
                      <th>ETA</th>
                    </tr>
                  </thead>
                  <tbody>
                    {r.allocations.map((a) => (
                      <tr key={a.zone_id}>
                        <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{a.zone_name}</td>
                        <td>
                          <span style={{
                            display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
                            width: 28, height: 28, borderRadius: '50%',
                            background: a.priority_rank <= 2 ? 'rgba(239, 68, 68, 0.2)' : 'rgba(99, 102, 241, 0.15)',
                            color: a.priority_rank <= 2 ? '#f87171' : 'var(--primary-300)',
                            fontWeight: 700, fontSize: '0.8rem', fontFamily: 'JetBrains Mono',
                          }}>#{a.priority_rank}</span>
                        </td>
                        <td style={{ fontFamily: 'JetBrains Mono', fontWeight: 600 }}>{a.rescue_teams}</td>
                        <td style={{ fontFamily: 'JetBrains Mono', fontWeight: 600 }}>{a.medical_teams}</td>
                        <td style={{ fontFamily: 'JetBrains Mono', fontWeight: 600 }}>{a.helicopters}</td>
                        <td style={{ fontFamily: 'JetBrains Mono', fontWeight: 600 }}>{a.food_trucks}</td>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                            <div className="progress-bar" style={{ flex: 1, height: 6 }}>
                              <div className={`progress-fill ${a.coverage_score < 50 ? 'danger' : 'success'}`}
                                style={{ width: `${Math.min(100, a.coverage_score)}%` }}></div>
                            </div>
                            <span style={{ fontFamily: 'JetBrains Mono', fontSize: '0.75rem', fontWeight: 600 }}>
                              {a.coverage_score.toFixed(0)}%
                            </span>
                          </div>
                        </td>
                        <td style={{ fontFamily: 'JetBrains Mono', color: 'var(--accent-400)' }}>
                          {a.estimated_response_time_minutes}m
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Pie Chart */}
            <div className="card">
              <div className="card-header">
                <div className="card-title">📊 Resource Distribution</div>
              </div>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={100}
                    stroke="var(--surface-card)" strokeWidth={3}>
                    {pieData.map((_, i) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ background: 'var(--surface-card)', border: '1px solid var(--surface-border)', borderRadius: 10 }} />
                  <Legend wrapperStyle={{ fontSize: '0.75rem' }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* AI Explanation */}
          <div className="ai-explanation" style={{ marginBottom: 'var(--space-lg)' }}>
            <div className="ai-explanation-header">🤖 AI Decision Intelligence</div>
            <div className="ai-explanation-text">{r.ai_explanation}</div>
          </div>

          {/* Deployment Plan */}
          <div className="card">
            <div className="card-header">
              <div className="card-title">🚀 Deployment Plan</div>
            </div>
            {r.deployment_plan.map((step, i) => (
              <div key={i} className="deployment-step">
                <div className="deployment-step-number">{i + 1}</div>
                <div>{step}</div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

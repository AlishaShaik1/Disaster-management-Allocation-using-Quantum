/**
 * API service for communicating with the FastAPI backend
 */
import axios from 'axios';

const API_BASE = '';  // Requests go through Vite proxy to FastAPI backend

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000,
});

// ─── Disaster Detection ──────────────────────────────────────────────
export const predictDisaster = async (data) => {
  const res = await api.post('/api/disaster/predict', data);
  return res.data;
};

// ─── Demand Forecasting ──────────────────────────────────────────────
export const forecastDemand = async (data) => {
  const res = await api.post('/api/demand/forecast', data);
  return res.data;
};

// ─── Resource Allocation ─────────────────────────────────────────────
export const allocateResources = async (data) => {
  const res = await api.post('/api/resources/allocate', data);
  return res.data;
};

// ─── Simulation ──────────────────────────────────────────────────────
export const runSimulation = async (config) => {
  const res = await api.post('/api/simulation/run', config);
  return res.data;
};

// ─── Dashboard ───────────────────────────────────────────────────────
export const getDashboardOverview = async () => {
  const res = await api.get('/api/dashboard/overview');
  return res.data;
};

// ─── Analytics ───────────────────────────────────────────────────────
export const getAnalyticsData = async () => {
  const res = await api.get('/api/analytics/data');
  return res.data;
};

export default api;

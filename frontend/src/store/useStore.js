/**
 * Zustand store for global state management
 */
import { create } from 'zustand';

const useStore = create((set) => ({
  // Dashboard data
  dashboardData: null,
  dashboardLoading: false,
  setDashboardData: (data) => set({ dashboardData: data, dashboardLoading: false }),
  setDashboardLoading: (loading) => set({ dashboardLoading: loading }),

  // Analytics data
  analyticsData: null,
  analyticsLoading: false,
  setAnalyticsData: (data) => set({ analyticsData: data, analyticsLoading: false }),
  setAnalyticsLoading: (loading) => set({ analyticsLoading: loading }),

  // Simulation
  simulationResult: null,
  simulationLoading: false,
  setSimulationResult: (result) => set({ simulationResult: result, simulationLoading: false }),
  setSimulationLoading: (loading) => set({ simulationLoading: loading }),

  // Resource allocation
  allocationResult: null,
  allocationLoading: false,
  setAllocationResult: (result) => set({ allocationResult: result, allocationLoading: false }),
  setAllocationLoading: (loading) => set({ allocationLoading: loading }),

  // Prediction
  predictionResult: null,
  predictionLoading: false,
  setPredictionResult: (result) => set({ predictionResult: result, predictionLoading: false }),
  setPredictionLoading: (loading) => set({ predictionLoading: loading }),

  // Active page
  activePage: 'dashboard',
  setActivePage: (page) => set({ activePage: page }),
}));

export default useStore;

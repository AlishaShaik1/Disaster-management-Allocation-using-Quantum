import React from 'react';
import { useLocation } from 'react-router-dom';

const pageTitles = {
  '/': { title: 'Disaster Intelligence Dashboard', subtitle: 'Real-time monitoring & AI predictions' },
  '/allocation': { title: 'Resource Allocation', subtitle: 'Quantum-optimized resource distribution' },
  '/simulation': { title: 'Disaster Simulation', subtitle: 'Scenario modeling & response planning' },
  '/prediction': { title: 'Disaster Prediction', subtitle: 'AI-powered hazard analysis' },
  '/analytics': { title: 'Analytics & Metrics', subtitle: 'Performance tracking & insights' },
};

export default function Header() {
  const location = useLocation();
  const page = pageTitles[location.pathname] || pageTitles['/'];

  return (
    <header className="header">
      <div className="header-left">
        <div>
          <div className="header-title">{page.title}</div>
          <div className="header-subtitle">{page.subtitle}</div>
        </div>
      </div>
      <div className="header-right">
        <div className="header-badge badge-quantum">
          <span>⚛️</span> QAOA Engine
        </div>
        <div className="header-badge badge-live">
          <span style={{ display: 'inline-block', width: 8, height: 8, borderRadius: '50%', background: '#ef4444', animation: 'pulse-dot 2s infinite' }}></span>
          LIVE
        </div>
      </div>
    </header>
  );
}

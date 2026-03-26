import React from 'react';
import { NavLink } from 'react-router-dom';

const navItems = [
  { section: 'Operations', items: [
    { path: '/', label: 'Dashboard', icon: '📊' },
    { path: '/allocation', label: 'Resource Allocation', icon: '🎯' },
    { path: '/simulation', label: 'Disaster Simulation', icon: '🌊' },
  ]},
  { section: 'Intelligence', items: [
    { path: '/prediction', label: 'Disaster Prediction', icon: '🔮' },
    { path: '/analytics', label: 'Analytics', icon: '📈' },
  ]},
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <div className="sidebar-logo-icon">⚛️</div>
        <div className="sidebar-logo-text">
          <h1>Quantum Disaster AI</h1>
          <span>Resource Allocation</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        {navItems.map((section) => (
          <React.Fragment key={section.section}>
            <div className="sidebar-section-label">{section.section}</div>
            {section.items.map((item) => (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.path === '/'}
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              >
                <span className="nav-link-icon">{item.icon}</span>
                <span>{item.label}</span>
              </NavLink>
            ))}
          </React.Fragment>
        ))}
      </nav>

      <div className="sidebar-status">
        <div className="status-indicator">
          <span className="status-dot"></span>
          <span>Quantum Engine Online</span>
        </div>
      </div>
    </aside>
  );
}

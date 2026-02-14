import React, { useState, useEffect } from 'react';
import { Outlet, NavLink } from 'react-router-dom';
import './Layout.css';

const navItems = [
  { to: '/', label: 'Dashboard', icon: '◉' },
  { to: '/patients', label: 'Patients', icon: '◎' },
  { to: '/predictions', label: 'Predictions', icon: '◇' },
  { to: '/data', label: 'Data & Model', icon: '▣' },
];

export default function Layout() {
  const [theme, setTheme] = useState(() => localStorage.getItem('theme') || 'dark');
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [offline, setOffline] = useState(() => !navigator.onLine);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme === 'light' ? 'light' : '');
  }, [theme]);

  useEffect(() => {
    const onOnline = () => setOffline(false);
    const onOffline = () => setOffline(true);
    window.addEventListener('online', onOnline);
    window.addEventListener('offline', onOffline);
    return () => {
      window.removeEventListener('online', onOnline);
      window.removeEventListener('offline', onOffline);
    };
  }, []);

  const toggleTheme = () => {
    const next = theme === 'dark' ? 'light' : 'dark';
    setTheme(next);
    document.documentElement.setAttribute('data-theme', next === 'light' ? 'light' : '');
    localStorage.setItem('theme', next);
  };

  return (
    <div className="layout">
      <a href="#main" className="skip-link">Skip to main content</a>
      <aside className={`sidebar ${sidebarCollapsed ? 'sidebar--collapsed' : ''}`} aria-label="Primary navigation">
        <div className="sidebar__brand">
          <span className="sidebar__logo">◈</span>
          {!sidebarCollapsed && <span className="sidebar__title">Health Monitor</span>}
        </div>
        <nav className="sidebar__nav">
          {navItems.map(({ to, label, icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `sidebar__link ${isActive ? 'sidebar__link--active' : ''}`
              }
            >
              <span className="sidebar__icon">{icon}</span>
              {!sidebarCollapsed && <span>{label}</span>}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar__footer">
          <button
            type="button"
            className="sidebar__toggle"
            onClick={() => setSidebarCollapsed((c) => !c)}
            aria-label={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {sidebarCollapsed ? '→' : '←'}
          </button>
          <button
            type="button"
            className="sidebar__theme"
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`}
          >
            {theme === 'dark' ? '☀' : '☾'}
          </button>
        </div>
      </aside>
      {offline && (
        <div className="offline-banner" role="status" aria-live="polite">
          You&apos;re offline. Some features may be unavailable.
        </div>
      )}
      <main className="main" id="main" tabIndex={-1}>
        <Outlet />
      </main>
    </div>
  );
}

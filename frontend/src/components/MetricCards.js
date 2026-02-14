import React from 'react';
import './MetricCards.css';

export default function MetricCards({ metrics }) {
  if (!metrics?.length) return null;
  return (
    <div className="metric-cards">
      {metrics.slice(0, 6).map((m, i) => (
        <div key={i} className="metric-card">
          <span className="metric-card__label">{m.name}</span>
          <span className="metric-card__value">
            {typeof m.value === 'number' ? m.value.toFixed(2) : m.value}
            {m.unit && <span className="metric-card__unit"> {m.unit}</span>}
          </span>
        </div>
      ))}
    </div>
  );
}

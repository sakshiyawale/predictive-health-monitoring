import React from 'react';
import './Skeleton.css';

export function SkeletonLine({ width = '100%', height = 16 }) {
  return (
    <div
      className="skeleton skeleton-line"
      style={{ width, height }}
      aria-hidden
    />
  );
}

export function SkeletonCard() {
  return (
    <div className="skeleton-card">
      <div className="skeleton skeleton skeleton-card__title" />
      <div className="skeleton skeleton-card__line" />
      <div className="skeleton skeleton-card__line" style={{ width: '70%' }} />
    </div>
  );
}

export function SkeletonTable({ rows = 5 }) {
  return (
    <div className="skeleton-table">
      <div className="skeleton-table__header">
        <div className="skeleton skeleton-table__cell" />
        <div className="skeleton skeleton-table__cell" />
        <div className="skeleton skeleton-table__cell" />
      </div>
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="skeleton-table__row">
          <div className="skeleton skeleton-table__cell" />
          <div className="skeleton skeleton-table__cell" />
          <div className="skeleton skeleton-table__cell" />
        </div>
      ))}
    </div>
  );
}

export default function Skeleton({ variant = 'line', ...props }) {
  if (variant === 'card') return <SkeletonCard />;
  if (variant === 'table') return <SkeletonTable {...props} />;
  return <SkeletonLine {...props} />;
}

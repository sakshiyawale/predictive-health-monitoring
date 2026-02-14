import React from 'react';
import './ErrorState.css';

export default function ErrorState({ message, onRetry }) {
  return (
    <div className="error-state">
      <div className="error-state__icon" aria-hidden>⚠</div>
      <p className="error-state__message">{message}</p>
      {onRetry && (
        <button type="button" className="btn btn-secondary" onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  );
}

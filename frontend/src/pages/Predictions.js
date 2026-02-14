import React from 'react';
import PredictionCard from '../components/PredictionCard';
import { getPrediction } from '../services/api';
import './Predictions.css';

export default function Predictions() {
  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">Predictions</h1>
        <p className="page-subtitle">
          Enter past heart rate (or other metric) values; the LSTM model predicts the next steps.
        </p>
      </div>
      <div className="predictions-layout">
        <div className="predictions-card">
          <PredictionCard onPredict={getPrediction} />
        </div>
        <div className="card predictions-help">
          <h3>How it works</h3>
          <ul>
            <li>Enter 6–24 past readings (comma or space separated).</li>
            <li>The model returns the next 6 predicted values.</li>
            <li>Train the model from <strong>Data & Model</strong> if predictions are not yet available.</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

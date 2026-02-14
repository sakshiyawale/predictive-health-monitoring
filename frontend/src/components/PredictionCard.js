import React, { useState } from 'react';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import './PredictionCard.css';

export default function PredictionCard({ onPredict }) {
  const [sequence, setSequence] = useState('72,71,73,74,72,70,71,73,72,74,73,72');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const arr = sequence.split(/[\s,]+/).map((s) => parseFloat(s.trim())).filter((n) => !isNaN(n));
    if (arr.length < 6) {
      setResult({ error: 'Provide at least 6 numeric values (comma or space separated).' });
      return;
    }
    setLoading(true);
    setResult(null);
    try {
      const res = await onPredict(arr, 'heart_rate', 6);
      setResult(res);
    } catch (err) {
      setResult({ error: err.message });
    } finally {
      setLoading(false);
    }
  };

  const chartData = result?.predicted_values
    ? result.predicted_values.map((v, i) => ({ step: i + 1, predicted: v }))
    : [];

  return (
    <div className="card prediction-card">
      <h2>LSTM prediction</h2>
      <p className="prediction-card__desc">
        Enter past heart rate values (e.g. last 12–24 readings). Model predicts next 6 steps.
      </p>
      <form onSubmit={handleSubmit} className="prediction-card__form">
        <input
          type="text"
          className="prediction-card__input"
          value={sequence}
          onChange={(e) => setSequence(e.target.value)}
          placeholder="72, 71, 73, 74, ..."
          aria-label="Past heart rate values"
        />
        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? 'Predicting…' : 'Predict'}
        </button>
      </form>
      {result?.error && <p className="prediction-card__error">{result.error}</p>}
      {result?.predicted_values?.length > 0 && (
        <div>
          <h3 className="prediction-card__chart-title">Next 6 predicted values</h3>
          <div className="prediction-card__chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData} margin={{ top: 8, right: 8, left: 8, bottom: 8 }}>
                <XAxis dataKey="step" tick={{ fill: 'var(--muted)' }} />
                <YAxis tick={{ fill: 'var(--muted)' }} />
                <Tooltip
                  contentStyle={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 8 }}
                />
                <Legend />
                <Line type="monotone" dataKey="predicted" stroke="var(--accent)" strokeWidth={2} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
}

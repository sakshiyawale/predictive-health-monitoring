import React, { useState, useEffect } from 'react';
import { getHealth, getMlStatus, loadData, triggerTrain } from '../services/api';
import ErrorState from '../components/ErrorState';
import './Data.css';

export default function Data() {
  const [health, setHealth] = useState(null);
  const [mlStatus, setMlStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [loadResult, setLoadResult] = useState(null);
  const [trainResult, setTrainResult] = useState(null);
  const [loadingData, setLoadingData] = useState(false);
  const [training, setTraining] = useState(false);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [h, m] = await Promise.all([getHealth(), getMlStatus()]);
        if (!cancelled) {
          setHealth(h);
          setMlStatus(m);
        }
      } catch (e) {
        if (!cancelled) setError(e.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => { cancelled = true; };
  }, []);

  const handleLoadData = async () => {
    try {
      setLoadingData(true);
      setLoadResult(null);
      const res = await loadData(2000);
      setLoadResult(res);
    } catch (e) {
      setLoadResult({ error: e.message });
    } finally {
      setLoadingData(false);
    }
  };

  const handleTrain = async () => {
    try {
      setTraining(true);
      setTrainResult(null);
      await triggerTrain();
      setTrainResult({ status: 'started' });
      setTimeout(() => getMlStatus().then(setMlStatus), 1000);
    } catch (e) {
      setTrainResult({ error: e.message });
    } finally {
      setTraining(false);
    }
  };

  if (loading) {
    return (
      <div className="page">
        <div className="page-header"><h1 className="page-title">Data & Model</h1></div>
        <div className="skeleton skeleton-line" style={{ height: 200, width: '100%' }} />
      </div>
    );
  }

  if (error) {
    return (
      <div className="page">
        <div className="page-header"><h1 className="page-title">Data & Model</h1></div>
        <ErrorState message={error} onRetry={() => window.location.reload()} />
      </div>
    );
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">Data & Model</h1>
        <p className="page-subtitle">Load clinical data and train the LSTM prediction model</p>
      </div>

      <div className="data-grid grid grid-2">
        <div className="card">
          <h2>System status</h2>
          <dl className="status-list">
            <dt>MongoDB</dt>
            <dd>
              <span className={`status-dot status-dot--${health?.mongodb === 'up' ? 'ok' : 'down'}`} />
              {health?.mongodb === 'up' ? 'Connected' : 'Disconnected'}
            </dd>
            <dt>LSTM model</dt>
            <dd>
              <span className={`status-dot status-dot--${mlStatus?.model_loaded ? 'ok' : 'down'}`} />
              {mlStatus?.model_loaded ? 'Loaded' : 'Not loaded'}
            </dd>
          </dl>
        </div>

        <div className="card">
          <h2>Load data</h2>
          <p className="data-card__desc">
            Import VitalDB clinical_data.csv into MongoDB. Run from project root: <code>python3 scripts/download_data.py</code> first.
          </p>
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleLoadData}
            disabled={loadingData || health?.mongodb !== 'up'}
          >
            {loadingData ? 'Loading…' : 'Load clinical data (2000 rows)'}
          </button>
          {loadResult && (
            <p className={`data-result ${loadResult.error ? 'data-result--error' : 'data-result--ok'}`}>
              {loadResult.error ? loadResult.error : `Loaded ${loadResult.loaded} patients.`}
            </p>
          )}
        </div>

        <div className="card">
          <h2>Train LSTM</h2>
          <p className="data-card__desc">
            Train the LSTM model on time-series data (ts_heart_rate.csv or synthetic). Training runs in the background.
          </p>
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleTrain}
            disabled={training}
          >
            {training ? 'Starting…' : 'Start training'}
          </button>
          {trainResult && (
            <p className={`data-result ${trainResult.error ? 'data-result--error' : 'data-result--ok'}`}>
              {trainResult.error ? trainResult.error : 'Training started in background.'}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

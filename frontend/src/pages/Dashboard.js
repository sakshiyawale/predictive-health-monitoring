import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getMetricsSummary, getMlStatus, triggerTrain, getAlertCounts, getPrediction } from '../services/api';
import MetricCards from '../components/MetricCards';
import PredictionCard from '../components/PredictionCard';
import MetricsChart from '../components/MetricsChart';
import { SkeletonCard } from '../components/Skeleton';
import ErrorState from '../components/ErrorState';
import './Dashboard.css';

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [mlStatus, setMlStatus] = useState(null);
  const [alertCounts, setAlertCounts] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [training, setTraining] = useState(false);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [s, m, a] = await Promise.all([
          getMetricsSummary(),
          getMlStatus(),
          getAlertCounts().catch(() => ({ bmi_high: 0, bmi_low: 0, age_high: 0 })),
        ]);
        if (!cancelled) {
          setSummary(s);
          setMlStatus(m);
          setAlertCounts(a);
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

  const handleTrain = async () => {
    try {
      setTraining(true);
      await triggerTrain();
      setTimeout(() => getMlStatus().then(setMlStatus), 800);
    } catch (e) {
      setError(e.message);
    } finally {
      setTraining(false);
    }
  };

  if (loading) {
    return (
      <div className="page">
        <div className="page-header">
          <h1 className="page-title">Dashboard</h1>
          <p className="page-subtitle">Overview of health metrics and predictions</p>
        </div>
        <div className="dashboard-skeletons">
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="page">
        <div className="page-header">
          <h1 className="page-title">Dashboard</h1>
        </div>
        <ErrorState message={error} onRetry={() => { setError(null); setLoading(true); window.location.reload(); }} />
      </div>
    );
  }

  const totalAlerts = alertCounts
    ? (alertCounts.bmi_high || 0) + (alertCounts.bmi_low || 0) + (alertCounts.age_high || 0)
    : 0;

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">Dashboard</h1>
        <p className="page-subtitle">Overview of health metrics and LSTM predictions</p>
      </div>

      <div className="dashboard-stats grid grid-4">
        <div className="stat-card">
          <span className="stat-card__label">Patients</span>
          <span className="stat-card__value">{summary?.total_patients ?? 0}</span>
        </div>
        <div className="stat-card stat-card--accent">
          <span className="stat-card__label">LSTM model</span>
          <span className="stat-card__value">{mlStatus?.model_loaded ? 'Loaded' : 'Not loaded'}</span>
        </div>
        <div className="stat-card stat-card--alert">
          <span className="stat-card__label">Alerts</span>
          <span className="stat-card__value">{totalAlerts}</span>
          {totalAlerts > 0 && (
            <Link to="/patients?alerts=1" className="stat-card__link">View</Link>
          )}
        </div>
        <div className="stat-card">
          <span className="stat-card__label">MongoDB</span>
          <span className="stat-card__value">Connected</span>
        </div>
      </div>

      <div className="card dashboard-overview">
        <h2>Overview</h2>
        <p className="dashboard-overview__text">
          Total patients in DB: <strong>{summary?.total_patients ?? 0}</strong>
          {mlStatus?.model_loaded && (
            <span className="dashboard-overview__badge dashboard-overview__badge--success">LSTM loaded</span>
          )}
        </p>
        {mlStatus && !mlStatus.model_loaded && (
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleTrain}
            disabled={training}
          >
            {training ? 'Training…' : 'Train LSTM model'}
          </button>
        )}
      </div>

      {summary?.metrics?.length > 0 && (
        <>
          <MetricCards metrics={summary.metrics} />
          <div className="card">
            <h2>Metric averages</h2>
            <MetricsChart metrics={summary.metrics} />
          </div>
        </>
      )}

      <PredictionCard onPredict={getPrediction} />
    </div>
  );
}

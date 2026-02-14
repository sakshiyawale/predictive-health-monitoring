import React, { useState, useEffect, useRef } from 'react';
import { useParams, Link } from 'react-router-dom';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import {
  getPatientById,
  getPatientVitals,
  getPredictionForPatient,
  getPatientAlerts,
} from '../services/api';
import ErrorState from '../components/ErrorState';
import { SkeletonTable } from '../components/Skeleton';
import './PatientDetail.css';

export default function PatientDetail() {
  const { id } = useParams();
  const [patient, setPatient] = useState(null);
  const [vitals, setVitals] = useState([]);
  const [prediction, setPrediction] = useState(null);
  const [alerts, setAlerts] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const p = await getPatientById(id);
        if (cancelled) return;
        setPatient(p);
        const [v, pred, a] = await Promise.all([
          getPatientVitals(id, 'heart_rate', 100).catch(() => ({ values: [] })),
          getPredictionForPatient(id, 'heart_rate', 6).catch(() => null),
          getPatientAlerts(id).catch(() => null),
        ]);
        if (cancelled) return;
        setVitals(Array.isArray(v?.values) ? v.values : []);
        setPrediction(pred);
        setAlerts(a?.alerts ?? []);
      } catch (e) {
        if (!cancelled) setError(e.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => { cancelled = true; };
  }, [id]);

  if (loading) {
    return (
      <div className="page">
        <div className="page-header"><h1 className="page-title">Patient</h1></div>
        <SkeletonTable rows={6} />
      </div>
    );
  }

  if (error || !patient) {
    return (
      <div className="page">
        <div className="page-header"><h1 className="page-title">Patient</h1></div>
        <ErrorState
          message={error || 'Patient not found'}
          onRetry={() => window.location.reload()}
        />
      </div>
    );
  }

  const vitalsChartData = vitals.map((v, i) => ({ index: i + 1, value: v }));
  const predChartData = prediction?.predicted_values?.map((v, i) => ({ step: i + 1, predicted: v })) ?? [];

  return (
    <div className="page patient-detail-page">
      <div className="page-header page-header--row">
        <div>
          <Link to="/patients" className="patient-detail__back">← Patients</Link>
          <h1 className="page-title">Patient {patient.case_id ?? patient.id}</h1>
          <p className="page-subtitle">Demographics, vitals, prediction & alerts</p>
        </div>
      </div>

      <section className="card patient-detail__section">
        <h2>Demographics</h2>
        <dl className="detail-list detail-list--grid">
          <dt>Case ID</dt><dd>{patient.case_id ?? '—'}</dd>
          <dt>Age</dt><dd>{patient.age != null ? patient.age : '—'}</dd>
          <dt>Sex</dt><dd>{patient.sex ?? '—'}</dd>
          <dt>BMI</dt><dd>{patient.bmi != null ? patient.bmi.toFixed(2) : '—'}</dd>
          <dt>Height (cm)</dt><dd>{patient.height != null ? patient.height : '—'}</dd>
          <dt>Weight (kg)</dt><dd>{patient.weight != null ? patient.weight : '—'}</dd>
          <dt>Hb</dt><dd>{patient.preop_hb != null ? patient.preop_hb.toFixed(2) : '—'}</dd>
          <dt>SpO₂</dt><dd>{patient.preop_sao2 != null ? patient.preop_sao2.toFixed(2) : '—'}</dd>
          <dt>Glucose</dt><dd>{patient.preop_gluc != null ? patient.preop_gluc.toFixed(2) : '—'}</dd>
        </dl>
      </section>

      <section className="card patient-detail__section">
        <h2>Heart rate (vitals)</h2>
        {vitals.length === 0 ? (
          <p className="muted">No stored vitals for this patient. Use POST /patients/:id/vitals to add readings.</p>
        ) : (
          <div className="patient-detail__chart">
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={vitalsChartData} margin={{ top: 8, right: 8, left: 8, bottom: 8 }}>
                <XAxis dataKey="index" tick={{ fill: 'var(--muted)' }} />
                <YAxis tick={{ fill: 'var(--muted)' }} />
                <Tooltip contentStyle={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 8 }} />
                <Line type="monotone" dataKey="value" stroke="var(--accent)" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </section>

      <section className="card patient-detail__section">
        <h2>Prediction</h2>
        {prediction ? (
          <>
            {prediction.explanation && (
              <p className="patient-detail__explanation">
                {prediction.explanation.message} (Trend: {prediction.explanation.trend})
              </p>
            )}
            {predChartData.length > 0 && (
              <div className="patient-detail__chart">
                <ResponsiveContainer width="100%" height={200}>
                  <LineChart data={predChartData} margin={{ top: 8, right: 8, left: 8, bottom: 8 }}>
                    <XAxis dataKey="step" tick={{ fill: 'var(--muted)' }} />
                    <YAxis tick={{ fill: 'var(--muted)' }} />
                    <Tooltip contentStyle={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 8 }} />
                    <Line type="monotone" dataKey="predicted" stroke="var(--accent)" strokeWidth={2} dot={{ r: 4 }} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </>
        ) : (
          <p className="muted">Prediction unavailable (no vitals or model not trained).</p>
        )}
      </section>

      <section className="card patient-detail__section">
        <h2>Alerts</h2>
        {alerts && alerts.length > 0 ? (
          <ul className="patient-detail__alerts">
            {alerts.map((a) => (
              <li key={a.type} className="alert-badge alert-badge--warning">{a.type}</li>
            ))}
          </ul>
        ) : (
          <p className="muted">No threshold alerts for this patient.</p>
        )}
      </section>

      <section className="card patient-detail__section">
        <h2>Notes</h2>
        <p className="muted">Placeholder: clinical notes and orders (not implemented).</p>
      </section>
    </div>
  );
}

import React, { useState, useEffect, useRef } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import { getPatients, getAlerts, getPatientsExportUrl } from '../services/api';
import { SkeletonTable } from '../components/Skeleton';
import EmptyState from '../components/EmptyState';
import ErrorState from '../components/ErrorState';
import './Patients.css';

export default function Patients() {
  const [searchParams] = useSearchParams();
  const showAlerts = searchParams.get('alerts') === '1';
  const [patients, setPatients] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selected, setSelected] = useState(null);
  const modalRef = useRef(null);
  const closeButtonRef = useRef(null);
  const previousFocusRef = useRef(null);

  useEffect(() => {
    if (!selected) return;
    previousFocusRef.current = document.activeElement;
    closeButtonRef.current?.focus();
    const el = modalRef.current;
    if (!el) return;
    const focusables = el.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    const onKeyDown = (e) => {
      if (e.key !== 'Tab') return;
      if (e.shiftKey) {
        if (document.activeElement === first) {
          e.preventDefault();
          last?.focus();
        }
      } else {
        if (document.activeElement === last) {
          e.preventDefault();
          first?.focus();
        }
      }
    };
    el.addEventListener('keydown', onKeyDown);
    return () => {
      el.removeEventListener('keydown', onKeyDown);
      previousFocusRef.current?.focus?.();
    };
  }, [selected]);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        if (showAlerts) {
          const a = await getAlerts(100);
          if (!cancelled) setAlerts(a);
        } else {
          const p = await getPatients(100, 0);
          if (!cancelled) setPatients(p);
        }
      } catch (e) {
        if (!cancelled) setError(e.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => { cancelled = true; };
  }, [showAlerts]);

  if (loading) {
    return (
      <div className="page">
        <div className="page-header">
          <h1 className="page-title">Patients</h1>
          <p className="page-subtitle">{showAlerts ? 'Patients with alerts' : 'All patients'}</p>
        </div>
        <SkeletonTable rows={8} />
      </div>
    );
  }

  if (error) {
    return (
      <div className="page">
        <div className="page-header"><h1 className="page-title">Patients</h1></div>
        <ErrorState message={error} onRetry={() => window.location.reload()} />
      </div>
    );
  }

  const list = showAlerts ? alerts : patients;
  const isEmpty = showAlerts ? !alerts.length : !patients.length;

  return (
    <div className="page">
      <div className="page-header page-header--row">
        <div>
          <h1 className="page-title">Patients</h1>
          <p className="page-subtitle">
            {showAlerts ? 'Patients with threshold alerts' : 'Patient list from database'}
          </p>
        </div>
        <div className="page-header__actions">
          {!showAlerts && (
            <a
              href={getPatientsExportUrl()}
              download="patients.csv"
              className="btn btn-secondary"
            >
              Export CSV
            </a>
          )}
        </div>
      </div>

      {isEmpty ? (
        <EmptyState
          icon="◎"
          title="No patients yet"
          description="Load clinical data from the Data & Model page to populate the database."
        />
      ) : (
        <div className="card patients-card">
          <div className="table-wrap">
            <table className="patients-table">
              <thead>
                <tr>
                  <th>Case ID</th>
                  <th>Age</th>
                  <th>Sex</th>
                  <th>BMI</th>
                  <th>Height</th>
                  <th>Weight</th>
                  <th>Hb</th>
                  <th>SpO₂</th>
                  <th>Glucose</th>
                  {showAlerts && <th>Alerts</th>}
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {list.map((p) => (
                  <tr
                    key={p.patient_id || p.id}
                    className={selected?.id === p.id ? 'selected' : ''}
                    onClick={() => setSelected(selected?.id === p.id ? null : { id: p.patient_id || p.id, ...p })}
                  >
                    <td>{p.case_id ?? '—'}</td>
                    <td>{p.age != null ? p.age : '—'}</td>
                    <td>{p.sex ?? '—'}</td>
                    <td>{p.bmi != null ? p.bmi.toFixed(1) : '—'}</td>
                    <td>{p.height != null ? p.height : '—'}</td>
                    <td>{p.weight != null ? p.weight : '—'}</td>
                    <td>{p.preop_hb != null ? p.preop_hb.toFixed(1) : '—'}</td>
                    <td>{p.preop_sao2 != null ? p.preop_sao2.toFixed(1) : '—'}</td>
                    <td>{p.preop_gluc != null ? p.preop_gluc.toFixed(1) : '—'}</td>
                    {showAlerts && (
                      <td>
                        {p.alerts?.map((a) => (
                          <span key={a.type} className="alert-badge alert-badge--warning">
                            {a.type}
                          </span>
                        ))}
                      </td>
                    )}
                    <td><Link to={`/patients/${p.patient_id || p.id}`} className="link-style">View</Link></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {selected && (
        <div className="modal-backdrop" onClick={() => setSelected(null)}>
          <div className="modal" ref={modalRef} role="dialog" aria-modal="true" aria-labelledby="modal-title" onClick={(e) => e.stopPropagation()}>
            <div className="modal__header">
              <h3 id="modal-title">Patient detail</h3>
              <button ref={closeButtonRef} type="button" className="modal__close" onClick={() => setSelected(null)} aria-label="Close modal">×</button>
            </div>
            <div className="modal__body">
              <p className="patient-detail-note">
                Vitals and labs from clinical data. Continuous heart rate is not in this export; the LSTM model is trained on separate HR time-series.
              </p>
              <dl className="detail-list detail-list--grid">
                <dt>Case ID</dt><dd>{selected.case_id ?? '—'}</dd>
                <dt>Age</dt><dd>{selected.age != null ? selected.age : '—'}</dd>
                <dt>Sex</dt><dd>{selected.sex ?? '—'}</dd>
                <dt>BMI</dt><dd>{selected.bmi != null ? selected.bmi.toFixed(2) : '—'}</dd>
                <dt>Height (cm)</dt><dd>{selected.height != null ? selected.height : '—'}</dd>
                <dt>Weight (kg)</dt><dd>{selected.weight != null ? selected.weight : '—'}</dd>
                <dt>Hemoglobin (g/dL)</dt><dd>{selected.preop_hb != null ? selected.preop_hb.toFixed(2) : '—'}</dd>
                <dt>SpO₂ (%)</dt><dd>{selected.preop_sao2 != null ? selected.preop_sao2.toFixed(2) : '—'}</dd>
                <dt>Glucose</dt><dd>{selected.preop_gluc != null ? selected.preop_gluc.toFixed(2) : '—'}</dd>
                <dt>Platelets</dt><dd>{selected.preop_plt != null ? selected.preop_plt.toFixed(0) : '—'}</dd>
                <dt>Sodium</dt><dd>{selected.preop_na != null ? selected.preop_na.toFixed(1) : '—'}</dd>
                <dt>Potassium</dt><dd>{selected.preop_k != null ? selected.preop_k.toFixed(2) : '—'}</dd>
                <dt>BUN</dt><dd>{selected.preop_bun != null ? selected.preop_bun.toFixed(2) : '—'}</dd>
                <dt>Creatinine</dt><dd>{selected.preop_cr != null ? selected.preop_cr.toFixed(2) : '—'}</dd>
              </dl>
              <p className="modal__actions">
                <Link to={`/patients/${selected.id}`} className="btn btn-primary" onClick={() => setSelected(null)}>View full page</Link>
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

const API_BASE = process.env.REACT_APP_API_URL || '';

async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...options.headers },
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `HTTP ${res.status}`);
  }
  const contentType = res.headers.get('content-type');
  if (contentType && contentType.includes('application/json')) return res.json();
  return res.text();
}

export async function getHealth() {
  return request('/health');
}

export async function getPatients(limit = 50, skip = 0) {
  return request(`/api/v1/patients?limit=${limit}&skip=${skip}`);
}

export async function getPatientById(id) {
  return request(`/api/v1/patients/${id}`);
}

export async function getMetricsSummary() {
  return request('/api/v1/metrics');
}

export async function getPrediction(sequence, metricName = 'heart_rate', horizon = 6) {
  return request('/api/v1/predict', {
    method: 'POST',
    body: JSON.stringify({ sequence, metric_name: metricName, horizon }),
  });
}

export async function getPredictionForPatient(patientId, metricName = 'heart_rate', horizon = 6) {
  return request('/api/v1/predict', {
    method: 'POST',
    body: JSON.stringify({ patient_id: patientId, metric_name: metricName, horizon }),
  });
}

export async function getPatientVitals(patientId, metricName = 'heart_rate', limit = 100) {
  return request(`/api/v1/patients/${patientId}/vitals?metric_name=${encodeURIComponent(metricName)}&limit=${limit}`);
}

export async function postPatientVital(patientId, name, value, dt = null) {
  return request(`/api/v1/patients/${patientId}/vitals`, {
    method: 'POST',
    body: JSON.stringify({ name, value, dt }),
  });
}

export async function getPatientAlerts(patientId) {
  return request(`/api/v1/patients/${patientId}/alerts`);
}

export async function getMlStatus() {
  return request('/api/v1/ml/status');
}

export async function triggerTrain() {
  return request('/api/v1/ml/train', { method: 'POST' });
}

export async function loadData(limit = 2000) {
  return request(`/api/v1/load-data?limit=${limit}`, { method: 'POST' });
}

export async function getAlerts(limit = 50) {
  return request(`/api/v1/alerts?limit=${limit}`);
}

export async function getAlertCounts() {
  return request('/api/v1/alerts/counts');
}

export function getPatientsExportUrl(limit = 10000) {
  return `${API_BASE}/api/v1/patients/export?limit=${limit}`;
}

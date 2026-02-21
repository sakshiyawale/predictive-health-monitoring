import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import Dashboard from './Dashboard';
import * as api from '../services/api';

jest.mock('../services/api');

beforeEach(() => {
  api.getMetricsSummary.mockResolvedValue({ total_patients: 0, metrics: [] });
  api.getMlStatus.mockResolvedValue({ model_loaded: false, checkpoint_exists: false });
  api.getAlertCounts.mockResolvedValue({ bmi_high: 0, bmi_low: 0, age_high: 0 });
});

test('Dashboard shows loading initially', () => {
  render(<Dashboard />);
  expect(screen.getByText(/Dashboard/)).toBeInTheDocument();
});

test('Dashboard shows overview after load', async () => {
  render(<Dashboard />);
  await waitFor(() => {
    expect(screen.getByText(/Total patients in DB/)).toBeInTheDocument();
  });
  expect(screen.getByText(/Total patients in DB/)).toBeInTheDocument();
  expect(screen.getAllByText('0').length).toBeGreaterThan(0);
});

test('Dashboard shows LSTM prediction section', async () => {
  render(<Dashboard />);
  await waitFor(() => {
    expect(screen.getByRole('heading', { name: /LSTM prediction/i })).toBeInTheDocument();
  });
});

test('Dashboard shows error when API fails', async () => {
  api.getMetricsSummary.mockRejectedValue(new Error('Network error'));
  render(<Dashboard />);
  await waitFor(() => {
    expect(screen.getByText(/Network error/)).toBeInTheDocument();
  });
  expect(screen.getByText(/Network error/)).toBeInTheDocument();
});

import React from 'react';
import { render, screen } from '@testing-library/react';
import MetricCards from './MetricCards';

test('MetricCards renders nothing with empty metrics', () => {
  const { container } = render(<MetricCards metrics={[]} />);
  expect(container.firstChild).toBeNull();
});

test('MetricCards renders nothing when metrics is null', () => {
  const { container } = render(<MetricCards />);
  expect(container.firstChild).toBeNull();
});

test('MetricCards renders cards with sample metrics', () => {
  const metrics = [
    { name: 'age_avg', value: 55.2, unit: 'years' },
    { name: 'bmi_avg', value: 24.1, unit: 'kg/m²' },
  ];
  render(<MetricCards metrics={metrics} />);
  expect(screen.getByText('age_avg')).toBeInTheDocument();
  expect(screen.getByText('55.20')).toBeInTheDocument();
  expect(screen.getByText('bmi_avg')).toBeInTheDocument();
  expect(screen.getByText('24.10')).toBeInTheDocument();
});

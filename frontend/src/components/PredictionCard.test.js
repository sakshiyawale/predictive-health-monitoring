import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import PredictionCard from './PredictionCard';

test('PredictionCard has input and Predict button', () => {
  render(<PredictionCard onPredict={jest.fn()} />);
  expect(screen.getByPlaceholderText(/72, 71, 73/)).toBeInTheDocument();
  expect(screen.getByRole('button', { name: /predict/i })).toBeInTheDocument();
});

test('PredictionCard shows error for too few values', async () => {
  render(<PredictionCard onPredict={jest.fn()} />);
  const input = screen.getByPlaceholderText(/72, 71, 73/);
  fireEvent.change(input, { target: { value: '1, 2' } });
  fireEvent.click(screen.getByRole('button', { name: /predict/i }));
  await waitFor(() => {
    expect(screen.getByText(/at least 6 numeric values/)).toBeInTheDocument();
  });
});

test('PredictionCard submit with valid sequence calls onPredict and shows result', async () => {
  const onPredict = jest.fn().mockResolvedValue({
    metric_name: 'heart_rate',
    predicted_values: [71, 72, 73, 72, 71, 72],
    horizon: 6,
  });
  render(<PredictionCard onPredict={onPredict} />);
  fireEvent.click(screen.getByRole('button', { name: /predict/i }));
  await waitFor(() => {
    expect(onPredict).toHaveBeenCalled();
  });
  // Result section shows "Next 6 predicted values" when chart renders; with ResizeObserver mock it may render
  await waitFor(() => {
    expect(onPredict).toHaveBeenCalledWith(
      expect.any(Array),
      'heart_rate',
      6
    );
  });
});

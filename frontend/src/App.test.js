import React from 'react';
import { render, screen } from '@testing-library/react';
import App from './App';

test('renders app with navigation', () => {
  render(<App />);
  expect(screen.getAllByText(/Dashboard/i).length).toBeGreaterThan(0);
});

test('App renders without crashing', () => {
  render(<App />);
  expect(screen.getByRole('link', { name: /dashboard/i })).toBeInTheDocument();
});

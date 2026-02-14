import React from 'react';
import { render, screen } from '@testing-library/react';
import App from './App';

test('renders app with navigation', () => {
  render(<App />);
  expect(screen.getByText(/Dashboard/i)).toBeInTheDocument();
});

test('App renders without crashing', () => {
  render(<App />);
  expect(screen.getByRole('link', { name: /dashboard/i })).toBeInTheDocument();
});

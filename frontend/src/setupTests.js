// jest-dom adds custom matchers for asserting on DOM nodes (e.g. toBeInTheDocument).
import '@testing-library/jest-dom';

// Recharts (ResponsiveContainer) uses ResizeObserver; jsdom does not provide it.
if (typeof global.ResizeObserver === 'undefined') {
  global.ResizeObserver = class ResizeObserver {
    observe() {}
    unobserve() {}
    disconnect() {}
  };
}

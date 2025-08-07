import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';

// Simplified global error handler
window.addEventListener('error', (event) => {
  console.error('Global error:', {
    message: event.message,
    filename: event.filename,
    lineno: event.lineno,
    colno: event.colno,
    error: event.error
  });
});

// Global unhandled promise rejection handler
window.addEventListener('unhandledrejection', (event) => {
  console.error('Unhandled promise rejection:', event.reason);
});

// React error boundary handler
window.addEventListener('react-error-boundary', (event: any) => {
  console.error('React error boundary:', event.detail?.error);
});

const root = ReactDOM.createRoot(
  document.getElementById('root') as HTMLElement
);

root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
); 
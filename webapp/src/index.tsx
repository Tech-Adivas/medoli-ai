import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

// Global error handler with detailed logging
window.addEventListener('error', (event) => {
  console.error('Global error caught:', {
    error: event.error,
    message: event.message,
    filename: event.filename,
    lineno: event.lineno,
    colno: event.colno,
    stack: event.error?.stack,
    target: event.target,
    currentTarget: event.currentTarget
  });
  
  // Log additional details about the error
  if (event.error) {
    console.error('Error details:', {
      name: event.error.name,
      message: event.error.message,
      stack: event.error.stack,
      cause: event.error.cause
    });
  }
  
  // Prevent the error from crashing the app
  event.preventDefault();
});

// Global unhandled promise rejection handler with detailed logging
window.addEventListener('unhandledrejection', (event) => {
  console.error('Unhandled promise rejection:', {
    reason: event.reason,
    promise: event.promise,
    stack: event.reason?.stack
  });
  
  // Log additional details about the rejection
  if (event.reason) {
    console.error('Rejection details:', {
      name: event.reason.name,
      message: event.reason.message,
      stack: event.reason.stack,
      cause: event.reason.cause
    });
  }
  
  // Prevent the rejection from crashing the app
  event.preventDefault();
});

// Additional error boundary for React errors
window.addEventListener('react-error-boundary', (event) => {
  console.error('React error boundary caught:', event);
});

// Catch any other errors
window.addEventListener('error', (event) => {
  console.error('Additional error caught:', event);
}, true);

const root = ReactDOM.createRoot(
  document.getElementById('root') as HTMLElement
);

// Wrap the render in a try-catch
try {
  root.render(
    <React.StrictMode>
      <App />
    </React.StrictMode>
  );
} catch (error) {
  console.error('Error rendering app:', error);
  
  // Fallback render
  root.render(
    <div style={{ padding: '20px', fontFamily: 'Arial, sans-serif' }}>
      <h1>Medora AI</h1>
      <p>An error occurred while loading the application.</p>
      <p>Error: {error instanceof Error ? error.message : 'Unknown error'}</p>
      <button onClick={() => window.location.reload()}>Reload Page</button>
    </div>
  );
} 
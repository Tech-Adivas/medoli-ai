import React, { useState, useEffect } from 'react';
import './SimpleLogin.css';
import { platformDetection } from '../utils/platformDetection';

interface SessionData {
  success: boolean;
  session_token: string;
  user_id: string;
  method: string;
  access_level: string;
}

interface SimpleLoginProps {
  onLogin: (loginData: SessionData) => void;
  language: string;
  onLanguageChange: (newLanguage: string) => void;
  onLogout?: () => void;
  isAuthenticated?: boolean;
}

const SimpleLogin: React.FC<SimpleLoginProps> = ({ 
  onLogin, 
  language, 
  onLanguageChange, 
  onLogout,
  isAuthenticated = false 
}) => {
  const [input, setInput] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [bioLoading, setBioLoading] = useState(false);
  const [faceLoading, setFaceLoading] = useState(false);
  const [voiceLoading, setVoiceLoading] = useState(false);
  const [materialIconsLoaded, setMaterialIconsLoaded] = useState(false);
  const [platformInfo] = useState(() => platformDetection.getPlatformInfo());

  // Check if Material Icons are loaded
  useEffect(() => {
    const checkMaterialIcons = () => {
      const testElement = document.createElement('span');
      testElement.className = 'material-icons';
      testElement.style.position = 'absolute';
      testElement.style.left = '-10000px';
      testElement.textContent = 'home';
      document.body.appendChild(testElement);
      
      const computedStyle = window.getComputedStyle(testElement, ':before');
      const isLoaded = computedStyle.fontFamily.includes('Material Icons') || 
                      testElement.offsetWidth > 0;
      
      document.body.removeChild(testElement);
      setMaterialIconsLoaded(isLoaded);
    };

    // Check after a short delay to allow fonts to load
    const timer = setTimeout(checkMaterialIcons, 1000);
    return () => clearTimeout(timer);
  }, []);

  const handleFormSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const response = await fetch('/api/simple-auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          identifier: input,
          password,
          language
        })
      });
      const data = await response.json();
      if (data.success) {
        onLogin(data);
      } else {
        setError(data.message || 'Login failed.');
      }
    } catch (err) {
      setError('Network or server error.');
    } finally {
      setLoading(false);
    }
  };

  const handleBiometricLogin = async () => {
    // Only allow biometric authentication on mobile platforms
    if (!platformInfo.supportsBiometric) {
      setError('Biometric authentication is only available on mobile devices.');
      return;
    }

    setBioLoading(true);
    setError(null);
    try {
      const response = await fetch('/api/biometric/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ language })
      });
      const data = await response.json();
      if (data.success) {
        onLogin(data);
      } else {
        setError(data.message || 'Biometric authentication failed.');
      }
    } catch (err) {
      setError('Network or server error.');
    } finally {
      setBioLoading(false);
    }
  };

  const handleFaceLogin = async () => {
    // Only allow Face ID authentication on iOS devices
    if (!platformInfo.supportsFaceID) {
      setError('Face ID authentication is only available on iOS devices.');
      return;
    }

    setFaceLoading(true);
    setError(null);
    try {
      const response = await fetch('/api/simple-auth/face', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ face_data: 'demo_face', language })
      });
      const data = await response.json();
      if (data.success) {
        onLogin(data);
      } else {
        setError(data.message || 'Face authentication failed.');
      }
    } catch (err) {
      setError('Network or server error.');
    } finally {
      setFaceLoading(false);
    }
  };

  const handleVoiceLogin = async () => {
    // Only allow voice authentication on mobile platforms
    if (!platformInfo.supportsBiometric) {
      setError('Voice authentication is only available on mobile devices.');
      return;
    }

    setVoiceLoading(true);
    setError(null);
    try {
      const response = await fetch('/api/simple-auth/voice', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ voice_data: 'demo_user', language })
      });
      const data = await response.json();
      if (data.success) {
        onLogin(data);
      } else {
        setError(data.message || 'Voice authentication failed.');
      }
    } catch (err) {
      setError('Network or server error.');
    } finally {
      setVoiceLoading(false);
    }
  };

  const handleLogout = () => {
    if (onLogout) {
      onLogout();
    }
  };

  return (
    <div className="login-container">
      <img src="/logo.png" alt="Medoli Logo" className="login-logo" />
      <h1 className="login-title">Welcome to MedOli!</h1>
      
      {/* Logout button for authenticated users */}
      {isAuthenticated && onLogout && (
        <div className="logout-section">
          <button className="logout-btn" onClick={handleLogout}>
            <span className="logout-icon">🚪</span>
            <span className="logout-text">Switch Account</span>
          </button>
        </div>
      )}
      
      {/* Only show biometric options on mobile platforms */}
      {platformInfo.supportsBiometric && (
        <div className="biometric-row">
          <button 
            className="biometric-btn" 
            aria-label="Fingerprint login" 
            onClick={handleBiometricLogin} 
            disabled={bioLoading || loading}
          >
            {bioLoading ? (
              <span className="material-icons">hourglass_top</span>
            ) : (
              <>
                {materialIconsLoaded ? (
                  <span className="material-icons">fingerprint</span>
                ) : (
                  <span className="fallback-icon">👆</span>
                )}
              </>
            )}
          </button>
          {platformInfo.supportsFaceID && (
            <button 
              className="biometric-btn" 
              aria-label="Face login" 
              onClick={handleFaceLogin} 
              disabled={faceLoading || loading}
            >
              {faceLoading ? (
                <span className="material-icons">hourglass_top</span>
              ) : (
                <>
                  {materialIconsLoaded ? (
                    <span className="material-icons">face</span>
                  ) : (
                    <span className="fallback-icon">👤</span>
                  )}
                </>
              )}
            </button>
          )}
          <button 
            className="biometric-btn" 
            aria-label="Voice login" 
            onClick={handleVoiceLogin} 
            disabled={voiceLoading || loading}
          >
            {voiceLoading ? (
              <span className="material-icons">hourglass_top</span>
            ) : (
              <>
                {materialIconsLoaded ? (
                  <span className="material-icons">graphic_eq</span>
                ) : (
                  <span className="fallback-icon">🎤</span>
                )}
              </>
            )}
          </button>
        </div>
      )}

      {/* Show platform-specific message for web users */}
      {!platformInfo.supportsBiometric && (
        <div className="platform-notice">
          <p>🔒 For enhanced security, biometric authentication is available on our mobile apps</p>
          <div className="mobile-app-links">
            <a href="#" className="app-link">📱 Download iOS App</a>
            <a href="#" className="app-link">🤖 Download Android App</a>
          </div>
        </div>
      )}

      <div className="try-another">Not you? Try another method</div>
      <form onSubmit={handleFormSubmit} style={{ width: '100%' }}>
        <input
          className="login-input"
          type="text"
          placeholder="Mobile number or email"
          value={input}
          onChange={e => setInput(e.target.value)}
          autoComplete="username"
          required
          disabled={loading}
        />
        <input
          className="login-input"
          type="password"
          placeholder="Password / OTP"
          value={password}
          onChange={e => setPassword(e.target.value)}
          autoComplete="current-password"
          required
          disabled={loading}
        />
        {error && <div style={{ color: 'red', marginBottom: 8, width: '100%', textAlign: 'center' }}>{error}</div>}
        <button type="submit" className="login-submit-btn" disabled={loading}>
          {loading ? 'Signing in...' : 'Sign In'}
        </button>
      </form>
      <div className="divider-row">
        <div className="divider" />
        <span className="divider-text">Other ways to sign in</span>
        <div className="divider" />
      </div>
      <div className="alt-row">
        <button className="alt-btn" aria-label="Emergency Access">
          {materialIconsLoaded ? (
            <span className="material-icons">medical_services</span>
          ) : (
            <span className="fallback-icon">🚨</span>
          )}
          <span>Emergency Access</span>
        </button>
        <button className="alt-btn" aria-label="Guest Access">
          {materialIconsLoaded ? (
            <span className="material-icons">person</span>
          ) : (
            <span className="fallback-icon">👤</span>
          )}
          <span>Guest</span>
        </button>
      </div>
    </div>
  );
};

export default SimpleLogin; 
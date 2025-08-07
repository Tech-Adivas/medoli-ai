import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { platformDetection } from '../utils/platformDetection';
import './EnhancedLoginScreen.css';

interface SessionData {
  success: boolean;
  session_token: string;
  user_id: string;
  method: string;
  access_level: string;
}

interface EnhancedLoginScreenProps {
  onLogin: (loginData: SessionData) => void;
  language: string;
  onLanguageChange: (newLanguage: string) => void;
  onLogout?: () => void;
  isAuthenticated?: boolean;
}

const EnhancedLoginScreen: React.FC<EnhancedLoginScreenProps> = ({ 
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
  const [showPassword, setShowPassword] = useState(false);
  const [focusedField, setFocusedField] = useState<string | null>(null);
  const [platformInfo] = useState(() => platformDetection.getPlatformInfo());

  // Animated background particles
  const [particles, setParticles] = useState<Array<{ id: number; x: number; y: number; size: number }>>([]);

  useEffect(() => {
    // Generate animated background particles
    const generateParticles = () => {
      const newParticles = Array.from({ length: 20 }, (_, i) => ({
        id: i,
        x: Math.random() * 100,
        y: Math.random() * 100,
        size: Math.random() * 4 + 1
      }));
      setParticles(newParticles);
    };

    generateParticles();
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
    <div className="enhanced-login-container">
      {/* Animated Background */}
      <div className="animated-background">
        {particles.map((particle) => (
          <motion.div
            key={particle.id}
            className="background-particle"
            style={{
              left: `${particle.x}%`,
              top: `${particle.y}%`,
              width: `${particle.size}px`,
              height: `${particle.size}px`
            }}
            animate={{
              y: [0, -20, 0],
              opacity: [0.3, 0.8, 0.3],
            }}
            transition={{
              duration: 3 + Math.random() * 2,
              repeat: Infinity,
              ease: "easeInOut"
            }}
          />
        ))}
      </div>

      {/* Main Login Card */}
      <motion.div 
        className="login-card"
        initial={{ opacity: 0, y: 50, scale: 0.9 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.6, ease: "easeOut" }}
      >
        {/* Header Section */}
        <motion.div 
          className="login-header"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2, duration: 0.5 }}
        >
          <div className="logo-container">
            <motion.img 
              src="/logo.png" 
              alt="Medoli Logo" 
              className="login-logo"
              whileHover={{ scale: 1.05 }}
              transition={{ duration: 0.2 }}
            />
            <div className="logo-glow"></div>
          </div>
          <h1 className="login-title">Welcome to MedOli</h1>
          <p className="login-subtitle">Your AI-powered healthcare companion</p>
        </motion.div>

        {/* Logout Section */}
        <AnimatePresence>
          {isAuthenticated && onLogout && (
            <motion.div 
              className="logout-section"
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              transition={{ duration: 0.3 }}
            >
              <button className="logout-btn" onClick={handleLogout}>
                <span className="logout-icon">🚪</span>
                <span className="logout-text">Switch Account</span>
              </button>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Biometric Authentication Section */}
        <AnimatePresence>
          {platformInfo.supportsBiometric && (
            <motion.div 
              className="biometric-section"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3, duration: 0.5 }}
            >
              <h3 className="section-title">Quick & Secure Access</h3>
              <div className="biometric-grid">
                <motion.button 
                  className={`biometric-btn ${bioLoading ? 'loading' : ''}`}
                  onClick={handleBiometricLogin}
                  disabled={bioLoading || loading}
                  whileHover={{ scale: 1.05, y: -2 }}
                  whileTap={{ scale: 0.95 }}
                  transition={{ duration: 0.2 }}
                >
                  <div className="btn-icon">
                    {bioLoading ? (
                      <div className="loading-spinner"></div>
                    ) : (
                      <span className="icon">👆</span>
                    )}
                  </div>
                  <span className="btn-text">Fingerprint</span>
                </motion.button>

                {platformInfo.supportsFaceID && (
                  <motion.button 
                    className={`biometric-btn ${faceLoading ? 'loading' : ''}`}
                    onClick={handleFaceLogin}
                    disabled={faceLoading || loading}
                    whileHover={{ scale: 1.05, y: -2 }}
                    whileTap={{ scale: 0.95 }}
                    transition={{ duration: 0.2 }}
                  >
                    <div className="btn-icon">
                      {faceLoading ? (
                        <div className="loading-spinner"></div>
                      ) : (
                        <span className="icon">👤</span>
                      )}
                    </div>
                    <span className="btn-text">Face ID</span>
                  </motion.button>
                )}

                <motion.button 
                  className={`biometric-btn ${voiceLoading ? 'loading' : ''}`}
                  onClick={handleVoiceLogin}
                  disabled={voiceLoading || loading}
                  whileHover={{ scale: 1.05, y: -2 }}
                  whileTap={{ scale: 0.95 }}
                  transition={{ duration: 0.2 }}
                >
                  <div className="btn-icon">
                    {voiceLoading ? (
                      <div className="loading-spinner"></div>
                    ) : (
                      <span className="icon">🎤</span>
                    )}
                  </div>
                  <span className="btn-text">Voice</span>
                </motion.button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Platform Notice for Web Users */}
        <AnimatePresence>
          {!platformInfo.supportsBiometric && (
            <motion.div 
              className="platform-notice"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4, duration: 0.5 }}
            >
              <div className="notice-content">
                <div className="notice-icon">🔒</div>
                <h3>Enhanced Security Available</h3>
                <p>Biometric authentication is available on our mobile apps for enhanced security.</p>
                <div className="app-download-links">
                  <motion.a 
                    href="#" 
                    className="download-link ios"
                    whileHover={{ scale: 1.05, y: -2 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <span className="link-icon">📱</span>
                    <span className="link-text">iOS App</span>
                  </motion.a>
                  <motion.a 
                    href="#" 
                    className="download-link android"
                    whileHover={{ scale: 1.05, y: -2 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <span className="link-icon">🤖</span>
                    <span className="link-text">Android App</span>
                  </motion.a>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Divider */}
        <motion.div 
          className="divider"
          initial={{ opacity: 0, scaleX: 0 }}
          animate={{ opacity: 1, scaleX: 1 }}
          transition={{ delay: 0.5, duration: 0.5 }}
        >
          <span className="divider-text">or continue with</span>
        </motion.div>

        {/* Login Form */}
        <motion.form 
          className="login-form"
          onSubmit={handleFormSubmit}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6, duration: 0.5 }}
        >
          <div className="form-group">
            <div className={`input-container ${focusedField === 'email' ? 'focused' : ''}`}>
              <span className="input-icon">📧</span>
              <input
                type="text"
                placeholder="Email or phone number"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onFocus={() => setFocusedField('email')}
                onBlur={() => setFocusedField(null)}
                className="form-input"
                autoComplete="username"
                required
                disabled={loading}
              />
            </div>
          </div>

          <div className="form-group">
            <div className={`input-container ${focusedField === 'password' ? 'focused' : ''}`}>
              <span className="input-icon">🔒</span>
              <input
                type={showPassword ? 'text' : 'password'}
                placeholder="Password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                onFocus={() => setFocusedField('password')}
                onBlur={() => setFocusedField(null)}
                className="form-input"
                autoComplete="current-password"
                required
                disabled={loading}
              />
              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowPassword(!showPassword)}
                disabled={loading}
              >
                {showPassword ? '🙈' : '👁️'}
              </button>
            </div>
          </div>

          <AnimatePresence>
            {error && (
              <motion.div 
                className="error-message"
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.3 }}
              >
                <span className="error-icon">⚠️</span>
                {error}
              </motion.div>
            )}
          </AnimatePresence>

          <motion.button 
            type="submit" 
            className={`submit-btn ${loading ? 'loading' : ''}`}
            disabled={loading}
            whileHover={{ scale: 1.02, y: -1 }}
            whileTap={{ scale: 0.98 }}
            transition={{ duration: 0.2 }}
          >
            {loading ? (
              <>
                <div className="loading-spinner"></div>
                <span>Signing in...</span>
              </>
            ) : (
              <span>Sign In</span>
            )}
          </motion.button>
        </motion.form>

        {/* Alternative Options */}
        <motion.div 
          className="alternative-options"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7, duration: 0.5 }}
        >
          <div className="options-grid">
            <motion.button 
              className="alt-option emergency"
              whileHover={{ scale: 1.05, y: -2 }}
              whileTap={{ scale: 0.95 }}
              transition={{ duration: 0.2 }}
            >
              <span className="option-icon">🚨</span>
              <span className="option-text">Emergency</span>
            </motion.button>
            <motion.button 
              className="alt-option guest"
              whileHover={{ scale: 1.05, y: -2 }}
              whileTap={{ scale: 0.95 }}
              transition={{ duration: 0.2 }}
            >
              <span className="option-icon">👤</span>
              <span className="option-text">Guest</span>
            </motion.button>
          </div>
        </motion.div>

        {/* Language Selector */}
        <motion.div 
          className="language-selector"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.8, duration: 0.5 }}
        >
          <button 
            className={`lang-btn ${language === 'en' ? 'active' : ''}`}
            onClick={() => onLanguageChange('en')}
          >
            🇺🇸 English
          </button>
          <button 
            className={`lang-btn ${language === 'hi' ? 'active' : ''}`}
            onClick={() => onLanguageChange('hi')}
          >
            🇮🇳 हिंदी
          </button>
        </motion.div>
      </motion.div>
    </div>
  );
};

export default EnhancedLoginScreen; 
import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { platformDetection } from '../utils/platformDetection';
import './EnhancedRegistrationScreen.css';

interface RegistrationData {
  name: string;
  email: string;
  phone: string;
  password: string;
  confirmPassword: string;
  agreeToTerms: boolean;
}

interface EnhancedRegistrationScreenProps {
  onRegister: (registrationData: RegistrationData) => void;
  onSwitchToLogin: () => void;
  language: string;
  onLanguageChange: (newLanguage: string) => void;
}

const EnhancedRegistrationScreen: React.FC<EnhancedRegistrationScreenProps> = ({ 
  onRegister, 
  onSwitchToLogin,
  language, 
  onLanguageChange 
}) => {
  const [formData, setFormData] = useState<RegistrationData>({
    name: '',
    email: '',
    phone: '',
    password: '',
    confirmPassword: '',
    agreeToTerms: false
  });
  const [loading, setLoading] = useState(false);
  const [errors, setErrors] = useState<Partial<RegistrationData>>({});
  const [focusedField, setFocusedField] = useState<string | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [passwordStrength, setPasswordStrength] = useState(0);
  const [platformInfo] = useState(() => platformDetection.getPlatformInfo());

  // Animated background particles
  const [particles, setParticles] = useState<Array<{ id: number; x: number; y: number; size: number }>>([]);

  useEffect(() => {
    // Generate animated background particles
    const generateParticles = () => {
      const newParticles = Array.from({ length: 25 }, (_, i) => ({
        id: i,
        x: Math.random() * 100,
        y: Math.random() * 100,
        size: Math.random() * 4 + 1
      }));
      setParticles(newParticles);
    };

    generateParticles();
  }, []);

  // Password strength checker
  useEffect(() => {
    const calculatePasswordStrength = (password: string) => {
      let strength = 0;
      if (password.length >= 8) strength += 1;
      if (/[a-z]/.test(password)) strength += 1;
      if (/[A-Z]/.test(password)) strength += 1;
      if (/[0-9]/.test(password)) strength += 1;
      if (/[^A-Za-z0-9]/.test(password)) strength += 1;
      setPasswordStrength(strength);
    };

    calculatePasswordStrength(formData.password);
  }, [formData.password]);

  const handleInputChange = (field: keyof RegistrationData, value: string | boolean) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    // Clear error when user starts typing
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: undefined }));
    }
  };

  const validateForm = (): boolean => {
    const newErrors: Partial<RegistrationData> = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Name is required';
    }

    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email address';
    }

    if (!formData.phone.trim()) {
      newErrors.phone = 'Phone number is required';
    } else if (!/^\+?[\d\s\-\(\)]{10,}$/.test(formData.phone)) {
      newErrors.phone = 'Please enter a valid phone number';
    }

    if (!formData.password) {
      newErrors.password = 'Password is required';
    } else if (formData.password.length < 8) {
      newErrors.password = 'Password must be at least 8 characters long';
    } else if (passwordStrength < 3) {
      newErrors.password = 'Password is too weak';
    }

    if (!formData.confirmPassword) {
      newErrors.confirmPassword = 'Please confirm your password';
    } else if (formData.password !== formData.confirmPassword) {
      newErrors.confirmPassword = 'Passwords do not match';
    }

    if (!formData.agreeToTerms) {
      newErrors.agreeToTerms = true;
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setLoading(true);
    try {
      await onRegister(formData);
    } catch (error) {
      console.error('Registration failed:', error);
    } finally {
      setLoading(false);
    }
  };

  const getPasswordStrengthColor = () => {
    if (passwordStrength <= 2) return '#e53e3e';
    if (passwordStrength <= 3) return '#d69e2e';
    if (passwordStrength <= 4) return '#38a169';
    return '#38a169';
  };

  const getPasswordStrengthText = () => {
    if (passwordStrength <= 2) return 'Weak';
    if (passwordStrength <= 3) return 'Fair';
    if (passwordStrength <= 4) return 'Good';
    return 'Strong';
  };

  return (
    <div className="enhanced-registration-container">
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

      {/* Main Registration Card */}
      <motion.div 
        className="registration-card"
        initial={{ opacity: 0, y: 50, scale: 0.9 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.6, ease: "easeOut" }}
      >
        {/* Header Section */}
        <motion.div 
          className="registration-header"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2, duration: 0.5 }}
        >
          <div className="logo-container">
            <motion.img 
              src="/logo.png" 
              alt="Medoli Logo" 
              className="registration-logo"
              whileHover={{ scale: 1.05 }}
              transition={{ duration: 0.2 }}
            />
            <div className="logo-glow"></div>
          </div>
          <h1 className="registration-title">Join MedOli</h1>
          <p className="registration-subtitle">Create your account to get started</p>
        </motion.div>

        {/* Registration Form */}
        <motion.form 
          className="registration-form"
          onSubmit={handleSubmit}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3, duration: 0.5 }}
        >
          {/* Name Field */}
          <div className="form-group">
            <div className={`input-container ${focusedField === 'name' ? 'focused' : ''}`}>
              <span className="input-icon">👤</span>
              <input
                type="text"
                placeholder="Full name"
                value={formData.name}
                onChange={(e) => handleInputChange('name', e.target.value)}
                onFocus={() => setFocusedField('name')}
                onBlur={() => setFocusedField(null)}
                className="form-input"
                autoComplete="name"
                required
                disabled={loading}
              />
            </div>
            {errors.name && (
              <motion.div 
                className="field-error"
                initial={{ opacity: 0, y: -5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
              >
                {errors.name}
              </motion.div>
            )}
          </div>

          {/* Email Field */}
          <div className="form-group">
            <div className={`input-container ${focusedField === 'email' ? 'focused' : ''}`}>
              <span className="input-icon">📧</span>
              <input
                type="email"
                placeholder="Email address"
                value={formData.email}
                onChange={(e) => handleInputChange('email', e.target.value)}
                onFocus={() => setFocusedField('email')}
                onBlur={() => setFocusedField(null)}
                className="form-input"
                autoComplete="email"
                required
                disabled={loading}
              />
            </div>
            {errors.email && (
              <motion.div 
                className="field-error"
                initial={{ opacity: 0, y: -5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
              >
                {errors.email}
              </motion.div>
            )}
          </div>

          {/* Phone Field */}
          <div className="form-group">
            <div className={`input-container ${focusedField === 'phone' ? 'focused' : ''}`}>
              <span className="input-icon">📱</span>
              <input
                type="tel"
                placeholder="Phone number"
                value={formData.phone}
                onChange={(e) => handleInputChange('phone', e.target.value)}
                onFocus={() => setFocusedField('phone')}
                onBlur={() => setFocusedField(null)}
                className="form-input"
                autoComplete="tel"
                required
                disabled={loading}
              />
            </div>
            {errors.phone && (
              <motion.div 
                className="field-error"
                initial={{ opacity: 0, y: -5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
              >
                {errors.phone}
              </motion.div>
            )}
          </div>

          {/* Password Field */}
          <div className="form-group">
            <div className={`input-container ${focusedField === 'password' ? 'focused' : ''}`}>
              <span className="input-icon">🔒</span>
              <input
                type={showPassword ? 'text' : 'password'}
                placeholder="Create password"
                value={formData.password}
                onChange={(e) => handleInputChange('password', e.target.value)}
                onFocus={() => setFocusedField('password')}
                onBlur={() => setFocusedField(null)}
                className="form-input"
                autoComplete="new-password"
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
            
            {/* Password Strength Indicator */}
            {formData.password && (
              <motion.div 
                className="password-strength"
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                transition={{ duration: 0.3 }}
              >
                <div className="strength-bar">
                  <div 
                    className="strength-fill"
                    style={{ 
                      width: `${(passwordStrength / 5) * 100}%`,
                      backgroundColor: getPasswordStrengthColor()
                    }}
                  />
                </div>
                <span className="strength-text" style={{ color: getPasswordStrengthColor() }}>
                  {getPasswordStrengthText()}
                </span>
              </motion.div>
            )}
            
            {errors.password && (
              <motion.div 
                className="field-error"
                initial={{ opacity: 0, y: -5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
              >
                {errors.password}
              </motion.div>
            )}
          </div>

          {/* Confirm Password Field */}
          <div className="form-group">
            <div className={`input-container ${focusedField === 'confirmPassword' ? 'focused' : ''}`}>
              <span className="input-icon">🔐</span>
              <input
                type={showConfirmPassword ? 'text' : 'password'}
                placeholder="Confirm password"
                value={formData.confirmPassword}
                onChange={(e) => handleInputChange('confirmPassword', e.target.value)}
                onFocus={() => setFocusedField('confirmPassword')}
                onBlur={() => setFocusedField(null)}
                className="form-input"
                autoComplete="new-password"
                required
                disabled={loading}
              />
              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                disabled={loading}
              >
                {showConfirmPassword ? '🙈' : '👁️'}
              </button>
            </div>
            {errors.confirmPassword && (
              <motion.div 
                className="field-error"
                initial={{ opacity: 0, y: -5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
              >
                {errors.confirmPassword}
              </motion.div>
            )}
          </div>

          {/* Terms and Conditions */}
          <div className="form-group">
            <div className={`terms-container ${errors.agreeToTerms ? 'error' : ''}`}>
              <label className="terms-label">
                <input
                  type="checkbox"
                  checked={formData.agreeToTerms}
                  onChange={(e) => handleInputChange('agreeToTerms', e.target.checked)}
                  className="terms-checkbox"
                  disabled={loading}
                />
                <span className="checkbox-custom"></span>
                <span className="terms-text">
                  I agree to the{' '}
                  <a href="#" className="terms-link">Terms of Service</a>
                  {' '}and{' '}
                  <a href="#" className="terms-link">Privacy Policy</a>
                </span>
              </label>
            </div>
            {errors.agreeToTerms && (
              <motion.div 
                className="field-error"
                initial={{ opacity: 0, y: -5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
              >
                Please agree to the terms and conditions
              </motion.div>
            )}
          </div>

          {/* Submit Button */}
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
                <span>Creating account...</span>
              </>
            ) : (
              <span>Create Account</span>
            )}
          </motion.button>
        </motion.form>

        {/* Login Link */}
        <motion.div 
          className="login-link-section"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.6, duration: 0.5 }}
        >
          <p className="login-link-text">
            Already have an account?{' '}
            <button 
              className="login-link-btn"
              onClick={onSwitchToLogin}
              disabled={loading}
            >
              Sign in here
            </button>
          </p>
        </motion.div>

        {/* Language Selector */}
        <motion.div 
          className="language-selector"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.7, duration: 0.5 }}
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

export default EnhancedRegistrationScreen; 
import React, { useState, useEffect } from 'react';
import './OTPAuth.css';

interface OTPAuthProps {
  onSuccess: (result: any) => void;
  onFailure: (error: string) => void;
  onCancel: () => void;
  language?: string;
  type: 'sms' | 'email';
}

const OTPAuth: React.FC<OTPAuthProps> = ({
  onSuccess,
  onFailure,
  onCancel,
  language = 'en',
  type
}) => {
  const [contact, setContact] = useState('');
  const [otp, setOtp] = useState('');
  const [isRequesting, setIsRequesting] = useState(false);
  const [isVerifying, setIsVerifying] = useState(false);
  const [otpSent, setOtpSent] = useState(false);
  const [countdown, setCountdown] = useState(0);
  const [errorMessage, setErrorMessage] = useState('');
  const [canResend, setCanResend] = useState(false);

  // Multi-language responses
  const responses = {
    en: {
      title: type === 'sms' ? 'Mobile OTP Login' : 'Email OTP Login',
      subtitle: type === 'sms' ? 'Enter your mobile number' : 'Enter your email address',
      contact_placeholder: type === 'sms' ? 'Enter mobile number' : 'Enter email address',
      otp_placeholder: 'Enter 6-digit OTP',
      request_otp: 'Send OTP',
      verify_otp: 'Verify OTP',
      resend_otp: 'Resend OTP',
      cancel: 'Cancel',
      back: 'Back',
      processing: 'Processing...',
      otp_sent: type === 'sms' ? 'OTP sent to your mobile' : 'OTP sent to your email',
      invalid_contact: type === 'sms' ? 'Please enter a valid mobile number' : 'Please enter a valid email address',
      contact_required: type === 'sms' ? 'Mobile number is required' : 'Email address is required',
      otp_required: 'OTP is required',
      resend_in: 'Resend in',
      seconds: 'seconds',
      try_again: 'Try Again'
    },
    hi: {
      title: type === 'sms' ? 'मोबाइल OTP लॉगिन' : 'ईमेल OTP लॉगिन',
      subtitle: type === 'sms' ? 'अपना मोबाइल नंबर दर्ज करें' : 'अपना ईमेल पता दर्ज करें',
      contact_placeholder: type === 'sms' ? 'मोबाइल नंबर दर्ज करें' : 'ईमेल पता दर्ज करें',
      otp_placeholder: '6 अंकों का OTP दर्ज करें',
      request_otp: 'OTP भेजें',
      verify_otp: 'OTP सत्यापित करें',
      resend_otp: 'OTP पुनः भेजें',
      cancel: 'रद्द करें',
      back: 'वापस',
      processing: 'प्रोसेसिंग...',
      otp_sent: type === 'sms' ? 'आपके मोबाइल पर OTP भेजा गया' : 'आपके ईमेल पर OTP भेजा गया',
      invalid_contact: type === 'sms' ? 'कृपया एक वैध मोबाइल नंबर दर्ज करें' : 'कृपया एक वैध ईमेल पता दर्ज करें',
      contact_required: type === 'sms' ? 'मोबाइल नंबर आवश्यक है' : 'ईमेल पता आवश्यक है',
      otp_required: 'OTP आवश्यक है',
      resend_in: 'पुनः भेजें',
      seconds: 'सेकंड',
      try_again: 'फिर से कोशिश करें'
    }
  };

  const currentResponses = responses[language as keyof typeof responses] || responses.en;

  useEffect(() => {
    let timer: NodeJS.Timeout;
    if (countdown > 0) {
      timer = setTimeout(() => setCountdown(countdown - 1), 1000);
    } else if (countdown === 0 && otpSent) {
      setCanResend(true);
    }
    return () => clearTimeout(timer);
  }, [countdown, otpSent]);

  const validateContact = (value: string): boolean => {
    if (type === 'sms') {
      // Basic mobile validation
      const mobileClean = value.replace(/\D/g, '');
      return mobileClean.length >= 10 && mobileClean.length <= 15;
    } else {
      // Basic email validation
      const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      return emailPattern.test(value);
    }
  };

  const handleRequestOTP = async () => {
    if (!contact.trim()) {
      setErrorMessage(currentResponses.contact_required);
      return;
    }

    if (!validateContact(contact)) {
      setErrorMessage(currentResponses.invalid_contact);
      return;
    }

    setIsRequesting(true);
    setErrorMessage('');

    try {
      const endpoint = type === 'sms' ? '/api/auth/request-otp' : '/api/auth/request-email-otp';
      const payload = type === 'sms' 
        ? { mobile: contact, language }
        : { email: contact, language };

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await response.json();

      if (data.success) {
        setOtpSent(true);
        setCountdown(60); // 60 seconds countdown
        setCanResend(false);
        setErrorMessage('');
      } else {
        setErrorMessage(data.message || 'Failed to send OTP');
        onFailure(data.message);
      }
    } catch (error) {
      setErrorMessage('Network error. Please try again.');
      onFailure('Network error');
    } finally {
      setIsRequesting(false);
    }
  };

  const handleVerifyOTP = async () => {
    if (!otp.trim()) {
      setErrorMessage(currentResponses.otp_required);
      return;
    }

    if (otp.length !== 6) {
      setErrorMessage('Please enter 6-digit OTP');
      return;
    }

    setIsVerifying(true);
    setErrorMessage('');

    try {
      const endpoint = type === 'sms' ? '/api/auth/verify-otp' : '/api/auth/verify-email-otp';
      const payload = type === 'sms'
        ? { mobile: contact, otp, language }
        : { email: contact, otp, language };

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await response.json();

      if (data.success) {
        setErrorMessage('');
        onSuccess(data);
      } else {
        setErrorMessage(data.message || 'OTP verification failed');
        onFailure(data.message);
      }
    } catch (error) {
      setErrorMessage('Network error. Please try again.');
      onFailure('Network error');
    } finally {
      setIsVerifying(false);
    }
  };

  const handleResendOTP = async () => {
    if (!canResend) return;

    setIsRequesting(true);
    setErrorMessage('');

    try {
      const response = await fetch('/api/auth/resend-otp', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          contact,
          otp_type: type,
          language
        })
      });

      const data = await response.json();

      if (data.success) {
        setCountdown(60);
        setCanResend(false);
        setErrorMessage('');
      } else {
        setErrorMessage(data.message || 'Failed to resend OTP');
      }
    } catch (error) {
      setErrorMessage('Network error. Please try again.');
    } finally {
      setIsRequesting(false);
    }
  };

  const handleBack = () => {
    setContact('');
    setOtp('');
    setOtpSent(false);
    setCountdown(0);
    setErrorMessage('');
    setCanResend(false);
    onCancel();
  };

  const handleContactChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setContact(value);
    setErrorMessage(''); // Clear error when user starts typing
  };

  const handleOtpChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value.replace(/\D/g, '').slice(0, 6); // Only numbers, max 6 digits
    setOtp(value);
    setErrorMessage(''); // Clear error when user starts typing
  };

  return (
    <div className="otp-auth">
      <div className="otp-header">
        <button className="back-btn" onClick={handleBack}>
          ← {currentResponses.back}
        </button>
        <h2 className="otp-title">{currentResponses.title}</h2>
      </div>

      {errorMessage && (
        <div className="error-message">
          <p>{errorMessage}</p>
          <button className="retry-btn" onClick={() => setErrorMessage('')}>
            {currentResponses.try_again}
          </button>
        </div>
      )}

      {!otpSent ? (
        <div className="contact-section">
          <p className="section-subtitle">{currentResponses.subtitle}</p>
          
          <div className="input-group">
            <input
              type={type === 'sms' ? 'tel' : 'email'}
              className="contact-input"
              placeholder={currentResponses.contact_placeholder}
              value={contact}
              onChange={handleContactChange}
              disabled={isRequesting}
              autoFocus
            />
          </div>

          <button
            className="request-btn"
            onClick={handleRequestOTP}
            disabled={isRequesting || !contact.trim()}
          >
            {isRequesting ? currentResponses.processing : currentResponses.request_otp}
          </button>
        </div>
      ) : (
        <div className="otp-section">
          <div className="otp-sent-message">
            <div className="success-icon">✅</div>
            <p>{currentResponses.otp_sent}</p>
            <p className="contact-display">{contact}</p>
          </div>

          <div className="input-group">
            <input
              type="text"
              className="otp-input"
              placeholder={currentResponses.otp_placeholder}
              value={otp}
              onChange={handleOtpChange}
              disabled={isVerifying}
              autoFocus
              maxLength={6}
            />
          </div>

          <div className="otp-actions">
            <button
              className="verify-btn"
              onClick={handleVerifyOTP}
              disabled={isVerifying || otp.length !== 6}
            >
              {isVerifying ? currentResponses.processing : currentResponses.verify_otp}
            </button>

            <div className="resend-section">
              {countdown > 0 ? (
                <p className="countdown">
                  {currentResponses.resend_in} {countdown} {currentResponses.seconds}
                </p>
              ) : (
                <button
                  className="resend-btn"
                  onClick={handleResendOTP}
                  disabled={!canResend || isRequesting}
                >
                  {isRequesting ? currentResponses.processing : currentResponses.resend_otp}
                </button>
              )}
            </div>
          </div>

          <button className="change-contact-btn" onClick={handleBack}>
            {type === 'sms' ? 'Change Mobile Number' : 'Change Email Address'}
          </button>
        </div>
      )}

      {(isRequesting || isVerifying) && (
        <div className="processing-overlay">
          <div className="spinner"></div>
          <p>{currentResponses.processing}</p>
        </div>
      )}
    </div>
  );
};

export default OTPAuth; 
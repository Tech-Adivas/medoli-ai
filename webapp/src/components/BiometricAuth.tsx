import React, { useState, useEffect, useRef } from 'react';
import './BiometricAuth.css';

interface BiometricAuthProps {
  onSuccess: (result: any) => void;
  onFailure: (error: string) => void;
  language?: string;
  mode?: 'enroll' | 'verify';
  userId?: string;
}

interface DeviceCapabilities {
  fingerprint: boolean;
  face: boolean;
  voice: boolean;
  iris: boolean;
  multi_modal: boolean;
}

interface BiometricData {
  type: string;
  data: string | ArrayBuffer;
  deviceInfo: any;
}

const BiometricAuth: React.FC<BiometricAuthProps> = ({
  onSuccess,
  onFailure,
  language = 'en',
  mode = 'verify',
  userId
}) => {
  const [capabilities, setCapabilities] = useState<DeviceCapabilities | null>(null);
  const [selectedMethod, setSelectedMethod] = useState<string>('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [enrollmentStatus, setEnrollmentStatus] = useState<any>(null);
  const [isListening, setIsListening] = useState(false);
  const [isCapturing, setIsCapturing] = useState(false);
  
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);

  // Multi-language responses
  const responses = {
    en: {
      title: 'Biometric Authentication',
      enroll_title: 'Set Up Biometric',
      verify_title: 'Sign In with Biometric',
      fingerprint: 'Fingerprint',
      face: 'Face Recognition',
      voice: 'Voice Recognition',
      select_method: 'Choose your preferred method:',
      processing: 'Processing...',
      success: 'Authentication successful!',
      failed: 'Authentication failed. Please try again.',
      not_supported: 'This biometric is not supported on your device.',
      permission_denied: 'Permission denied. Please enable biometric access.',
      enrollment_success: 'Biometric setup completed!',
      enrollment_failed: 'Setup failed. Please try again.',
      guide_fingerprint: 'Place your finger on the sensor',
      guide_face: 'Look at the camera and stay still',
      guide_voice: 'Say your name clearly',
      tap_to_start: 'Tap to start',
      listening: 'Listening...',
      capturing: 'Capturing...',
      retry: 'Try Again',
      cancel: 'Cancel'
    },
    hi: {
      title: 'बायोमेट्रिक प्रमाणीकरण',
      enroll_title: 'बायोमेट्रिक सेटअप',
      verify_title: 'बायोमेट्रिक से साइन इन',
      fingerprint: 'फिंगरप्रिंट',
      face: 'चेहरा पहचान',
      voice: 'आवाज पहचान',
      select_method: 'अपनी पसंदीदा विधि चुनें:',
      processing: 'प्रोसेसिंग...',
      success: 'प्रमाणीकरण सफल!',
      failed: 'प्रमाणीकरण विफल। कृपया फिर से कोशिश करें।',
      not_supported: 'यह बायोमेट्रिक आपके डिवाइस पर समर्थित नहीं है।',
      permission_denied: 'अनुमति अस्वीकृत। कृपया बायोमेट्रिक एक्सेस सक्षम करें।',
      enrollment_success: 'बायोमेट्रिक सेटअप पूरा हुआ!',
      enrollment_failed: 'सेटअप विफल। कृपया फिर से कोशिश करें।',
      guide_fingerprint: 'सेंसर पर अपनी उंगली रखें',
      guide_face: 'कैमरे की ओर देखें और स्थिर रहें',
      guide_voice: 'अपना नाम स्पष्ट रूप से बोलें',
      tap_to_start: 'शुरू करने के लिए टैप करें',
      listening: 'सुन रहा है...',
      capturing: 'कैप्चर कर रहा है...',
      retry: 'फिर से कोशिश करें',
      cancel: 'रद्द करें'
    }
  };

  const currentResponses = responses[language as keyof typeof responses] || responses.en;

  useEffect(() => {
    checkDeviceCapabilities();
    if (userId) {
      getEnrollmentStatus();
    }
  }, [userId]);

  const checkDeviceCapabilities = async () => {
    try {
      const deviceInfo = {
        platform: navigator.platform,
        userAgent: navigator.userAgent,
        model: getDeviceModel(),
        language: navigator.language
      };

      const response = await fetch('/api/biometric/capabilities', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ device_info: deviceInfo })
      });

      const data = await response.json();
      if (data.success) {
        setCapabilities(data.capabilities);
      }
    } catch (error) {
      console.error('Failed to check capabilities:', error);
      // Fallback capabilities
      setCapabilities({
        fingerprint: false,
        face: true,
        voice: true,
        iris: false,
        multi_modal: false
      });
    }
  };

  const getDeviceModel = (): string => {
    const userAgent = navigator.userAgent;
    if (/iPhone/.test(userAgent)) {
      return 'iPhone';
    } else if (/Android/.test(userAgent)) {
      return 'Android';
    }
    return 'Unknown';
  };

  const getEnrollmentStatus = async () => {
    if (!userId) return;
    
    try {
      const response = await fetch(`/api/biometric/status/${userId}`);
      const data = await response.json();
      if (data.success) {
        setEnrollmentStatus(data);
      }
    } catch (error) {
      console.error('Failed to get enrollment status:', error);
    }
  };

  const handleMethodSelect = (method: string) => {
    if (!capabilities || !capabilities[method as keyof DeviceCapabilities]) {
      setErrorMessage(currentResponses.not_supported);
      return;
    }
    
    setSelectedMethod(method);
    setErrorMessage('');
    
    if (mode === 'verify') {
      startVerification(method);
    } else {
      startEnrollment(method);
    }
  };

  const startEnrollment = async (method: string) => {
    setIsProcessing(true);
    setErrorMessage('');

    try {
      let biometricData: BiometricData | null = null;

      switch (method) {
        case 'fingerprint':
          biometricData = await captureFingerprint();
          break;
        case 'face':
          biometricData = await captureFace();
          break;
        case 'voice':
          biometricData = await captureVoice();
          break;
      }

      if (biometricData) {
        await enrollBiometric(method, biometricData);
      }
    } catch (error) {
      setErrorMessage(currentResponses.enrollment_failed);
      onFailure(error as string);
    } finally {
      setIsProcessing(false);
    }
  };

  const startVerification = async (method: string) => {
    setIsProcessing(true);
    setErrorMessage('');

    try {
      let biometricData: BiometricData | null = null;

      switch (method) {
        case 'fingerprint':
          biometricData = await captureFingerprint();
          break;
        case 'face':
          biometricData = await captureFace();
          break;
        case 'voice':
          biometricData = await captureVoice();
          break;
      }

      if (biometricData) {
        await verifyBiometric(method, biometricData);
      }
    } catch (error) {
      setErrorMessage(currentResponses.failed);
      onFailure(error as string);
    } finally {
      setIsProcessing(false);
    }
  };

  const captureFingerprint = async (): Promise<BiometricData> => {
    // Simulate fingerprint capture
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    return {
      type: 'fingerprint',
      data: 'simulated_fingerprint_data',
      deviceInfo: { platform: navigator.platform }
    };
  };

  const captureFace = async (): Promise<BiometricData> => {
    setIsCapturing(true);
    
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { 
          width: 640, 
          height: 480,
          facingMode: 'user'
        } 
      });
      
      mediaStreamRef.current = stream;
      
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
      }

      // Wait for user to position face
      await new Promise(resolve => setTimeout(resolve, 3000));

      // Capture image
      if (canvasRef.current && videoRef.current) {
        const canvas = canvasRef.current;
        const video = videoRef.current;
        
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        
        const ctx = canvas.getContext('2d');
        ctx?.drawImage(video, 0, 0);
        
        const imageData = canvas.toDataURL('image/jpeg', 0.8);
        
        // Stop camera
        stream.getTracks().forEach(track => track.stop());
        mediaStreamRef.current = null;
        
        setIsCapturing(false);
        
        return {
          type: 'face',
          data: imageData,
          deviceInfo: { platform: navigator.platform }
        };
      }
      
      throw new Error('Failed to capture face image');
      
    } catch (error) {
      setIsCapturing(false);
      if (mediaStreamRef.current) {
        mediaStreamRef.current.getTracks().forEach(track => track.stop());
        mediaStreamRef.current = null;
      }
      throw error;
    }
  };

  const captureVoice = async (): Promise<BiometricData> => {
    setIsListening(true);
    
    try {
      // Simulate voice capture
      await new Promise(resolve => setTimeout(resolve, 3000));
      
      setIsListening(false);
      
      return {
        type: 'voice',
        data: 'simulated_voice_data',
        deviceInfo: { platform: navigator.platform }
      };
    } catch (error) {
      setIsListening(false);
      throw error;
    }
  };

  const enrollBiometric = async (method: string, biometricData: BiometricData) => {
    try {
      const response = await fetch('/api/biometric/enroll', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          biometric_type: method,
          biometric_data: biometricData.data,
          device_info: biometricData.deviceInfo,
          language
        })
      });

      const result = await response.json();
      
      if (result.success) {
        setErrorMessage('');
        onSuccess(result);
      } else {
        setErrorMessage(result.message || currentResponses.enrollment_failed);
        onFailure(result.message);
      }
    } catch (error) {
      setErrorMessage(currentResponses.enrollment_failed);
      onFailure(error as string);
    }
  };

  const verifyBiometric = async (method: string, biometricData: BiometricData) => {
    try {
      const response = await fetch('/api/biometric/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          biometric_type: method,
          biometric_data: biometricData.data,
          language
        })
      });

      const result = await response.json();
      
      if (result.success) {
        setErrorMessage('');
        onSuccess(result);
      } else {
        setErrorMessage(result.message || currentResponses.failed);
        onFailure(result.message);
      }
    } catch (error) {
      setErrorMessage(currentResponses.failed);
      onFailure(error as string);
    }
  };

  const handleRetry = () => {
    setErrorMessage('');
    setSelectedMethod('');
  };

  const handleCancel = () => {
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach(track => track.stop());
      mediaStreamRef.current = null;
    }
    setIsCapturing(false);
    setIsListening(false);
    setSelectedMethod('');
    setErrorMessage('');
  };

  if (!capabilities) {
    return (
      <div className="biometric-auth">
        <div className="loading">
          <div className="spinner"></div>
          <p>{currentResponses.processing}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="biometric-auth">
      <h2 className="auth-title">
        {mode === 'enroll' ? currentResponses.enroll_title : currentResponses.verify_title}
      </h2>

      {errorMessage && (
        <div className="error-message">
          <p>{errorMessage}</p>
          <div className="error-actions">
            <button className="retry-btn" onClick={handleRetry}>
              {currentResponses.retry}
            </button>
            <button className="cancel-btn" onClick={handleCancel}>
              {currentResponses.cancel}
            </button>
          </div>
        </div>
      )}

      {!selectedMethod && (
        <div className="method-selection">
          <p className="method-guide">{currentResponses.select_method}</p>
          <div className="method-grid">
            {capabilities.fingerprint && (
              <button
                className="method-btn fingerprint"
                onClick={() => handleMethodSelect('fingerprint')}
                disabled={isProcessing}
              >
                <span className="method-icon">👆</span>
                <span className="method-text">{currentResponses.fingerprint}</span>
              </button>
            )}
            
            {capabilities.face && (
              <button
                className="method-btn face"
                onClick={() => handleMethodSelect('face')}
                disabled={isProcessing}
              >
                <span className="method-icon">📷</span>
                <span className="method-text">{currentResponses.face}</span>
              </button>
            )}
            
            {capabilities.voice && (
              <button
                className="method-btn voice"
                onClick={() => handleMethodSelect('voice')}
                disabled={isProcessing}
              >
                <span className="method-icon">🎤</span>
                <span className="method-text">{currentResponses.voice}</span>
              </button>
            )}
          </div>
        </div>
      )}

      {selectedMethod === 'face' && (
        <div className="face-capture">
          <video
            ref={videoRef}
            className="camera-feed"
            autoPlay
            playsInline
            muted
          />
          <canvas ref={canvasRef} style={{ display: 'none' }} />
          
          {isCapturing && (
            <div className="capture-overlay">
              <div className="face-guide">
                <div className="face-frame"></div>
                <p>{currentResponses.guide_face}</p>
              </div>
            </div>
          )}
        </div>
      )}

      {selectedMethod === 'voice' && (
        <div className="voice-capture">
          <div className={`voice-button ${isListening ? 'listening' : ''}`}>
            {isListening ? currentResponses.listening : currentResponses.tap_to_start}
          </div>
          {isListening && (
            <div className="voice-indicator">
              <div className="pulse"></div>
              <p>{currentResponses.guide_voice}</p>
            </div>
          )}
        </div>
      )}

      {selectedMethod === 'fingerprint' && (
        <div className="fingerprint-capture">
          <div className="fingerprint-sensor">
            <div className="sensor-icon">👆</div>
            <p>{currentResponses.guide_fingerprint}</p>
          </div>
        </div>
      )}

      {isProcessing && (
        <div className="processing-overlay">
          <div className="spinner"></div>
          <p>{currentResponses.processing}</p>
        </div>
      )}

      {enrollmentStatus && enrollmentStatus.total_enrolled > 0 && (
        <div className="enrollment-status">
          <h3>Enrolled Biometrics:</h3>
          <div className="enrolled-list">
            {enrollmentStatus.enrolled_biometrics.map((bio: any, index: number) => (
              <div key={index} className="enrolled-item">
                <span className="bio-icon">
                  {bio.type === 'fingerprint' ? '👆' : 
                   bio.type === 'face' ? '📷' : '🎤'}
                </span>
                <span className="bio-type">{bio.type}</span>
                <span className="bio-date">
                  {new Date(bio.enrolled_date).toLocaleDateString()}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default BiometricAuth; 
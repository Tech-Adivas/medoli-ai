import React, { useState, useEffect } from 'react';
import './SimpleInterface.css';

interface SimpleInterfaceProps {
  language?: string;
  onCommand?: (command: string) => void;
  onVoiceInput?: () => void;
  onLogout?: () => void;
  onLanguageChange?: (language: string) => void;
  sessionWarning?: boolean;
  onExtendSession?: () => void;
}

interface VisualCue {
  icon: string;
  color: string;
  text: string;
}

interface CommandData {
  [key: string]: VisualCue;
}

const SimpleInterface: React.FC<SimpleInterfaceProps> = ({
  language = 'en',
  onCommand,
  onVoiceInput,
  onLogout,
  onLanguageChange,
  sessionWarning = false,
  onExtendSession,
}) => {
  const [isListening, setIsListening] = useState(false);
  const [currentResponse, setCurrentResponse] = useState('');
  const [nextOptions, setNextOptions] = useState<string[]>([]);
  const [showLanguageMenu, setShowLanguageMenu] = useState(false);

  // Simple commands with visual cues
  const commands: CommandData = {
    start: { icon: '🏥', color: '#4CAF50', text: 'Start' },
    help: { icon: '❓', color: '#2196F3', text: 'Help' },
    symptoms: { icon: '🤒', color: '#FF9800', text: 'Symptoms' },
    medicine: { icon: '💊', color: '#9C27B0', text: 'Medicine' },
    doctor: { icon: '👨‍⚕️', color: '#2196F3', text: 'Doctor' },
    emergency: { icon: '🚨', color: '#F44336', text: 'Emergency' },
    repeat: { icon: '🔄', color: '#607D8B', text: 'Repeat' },
    slow: { icon: '🐌', color: '#607D8B', text: 'Slow' },
    stop: { icon: '⏹️', color: '#F44336', text: 'Stop' }
  };

  // Available languages
  const languages = [
    { code: 'en', name: 'English', native: 'English' },
    { code: 'hi', name: 'Hindi', native: 'हिंदी' },
    { code: 'ta', name: 'Tamil', native: 'தமிழ்' },
    { code: 'te', name: 'Telugu', native: 'తెలుగు' },
    { code: 'bn', name: 'Bengali', native: 'বাংলা' },
    { code: 'mr', name: 'Marathi', native: 'मराठी' },
    { code: 'gu', name: 'Gujarati', native: 'ગુજરાતી' },
    { code: 'kn', name: 'Kannada', native: 'ಕನ್ನಡ' },
    { code: 'ml', name: 'Malayalam', native: 'മലയാളം' },
    { code: 'pa', name: 'Punjabi', native: 'ਪੰਜਾਬੀ' },
    { code: 'or', name: 'Odia', native: 'ଓଡ଼ିଆ' },
    { code: 'as', name: 'Assamese', native: 'অসমীয়া' },
  ];

  // Simple responses in multiple languages
  const responses = {
    en: {
      welcome: "Hello! I am your health assistant. Tap a button or say what you need.",
      help: "You can tap: Symptoms, Medicine, Doctor, or Emergency.",
      symptoms: "Tell me what hurts or feels wrong.",
      medicine: "Tell me what medicine you need help with.",
      doctor: "I will help you find a doctor.",
      emergency: "This is an emergency. I will help you quickly.",
      repeat: "I will repeat that for you.",
      slow: "I will speak slower.",
      stop: "Goodbye! Take care.",
      not_understood: "I didn't understand. Please try again.",
      processing: "Let me think about that...",
      success: "I understand. Let me help you."
    },
    hi: {
      welcome: "नमस्ते! मैं आपकी स्वास्थ्य सहायक हूं। बटन दबाएं या बताएं कि आपको क्या चाहिए।",
      help: "आप दबा सकते हैं: लक्षण, दवा, डॉक्टर, या आपातकाल।",
      symptoms: "मुझे बताएं कि क्या दर्द हो रहा है।",
      medicine: "मुझे बताएं कि आपको किस दवा में मदद चाहिए।",
      doctor: "मैं आपको डॉक्टर खोजने में मदद करूंगा।",
      emergency: "यह आपातकाल है। मैं आपकी तुरंत मदद करूंगा।",
      repeat: "मैं इसे आपके लिए दोहराऊंगा।",
      slow: "मैं धीरे बोलूंगा।",
      stop: "अलविदा! अपना ध्यान रखें।",
      not_understood: "मैं समझ नहीं पाया। कृपया फिर से कोशिश करें।",
      processing: "मुझे इसके बारे में सोचने दें...",
      success: "मैं समझ गया। मुझे आपकी मदद करने दें।"
    }
  };

  useEffect(() => {
    // Start with welcome message
    handleCommand('start');
  }, []);

  const handleCommand = async (command: string) => {
    try {
      // Show processing state
      setCurrentResponse(responses[language as keyof typeof responses]?.processing || 'Processing...');
      
      // Simulate API call
      const response = await fetch('/api/simple-interface', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command, language })
      });
      
      const data = await response.json();
      
      setCurrentResponse(data.text || responses[language as keyof typeof responses]?.[command as keyof typeof responses.en] || '');
      setNextOptions(data.next_options || []);
      
      // Call parent callback
      if (onCommand) {
        onCommand(command);
      }
      
    } catch (error) {
      console.error('Error processing command:', error);
      setCurrentResponse(responses[language as keyof typeof responses]?.not_understood || 'Error occurred');
    }
  };

  const startVoiceInput = () => {
    setIsListening(true);
    if (onVoiceInput) {
      onVoiceInput();
    }
    // Simulate voice input
    setTimeout(() => {
      setIsListening(false);
      handleCommand('symptoms');
    }, 2000);
  };

  const stopVoiceInput = () => {
    setIsListening(false);
  };

  const handleLogout = () => {
    if (onLogout) {
      onLogout();
    }
  };

  const handleLanguageSelect = (langCode: string) => {
    if (onLanguageChange) {
      onLanguageChange(langCode);
    }
    setShowLanguageMenu(false);
  };

  const getCurrentLanguage = () => {
    return languages.find(lang => lang.code === language) || languages[0];
  };

  return (
    <div className="simple-interface">
      {/* Header */}
      <div className="header">
        <h1 className="title">🏥 Health Assistant</h1>
        <div className="header-controls">
          {/* Session Warning Indicator */}
          {sessionWarning && (
            <div className="session-warning">
              <span className="warning-icon">⚠️</span>
              <span className="warning-text">Session Expiring</span>
              {onExtendSession && (
                <button className="extend-btn" onClick={onExtendSession}>
                  Extend
                </button>
              )}
            </div>
          )}
          
          {/* Language Transcription Icon */}
          <div className="language-selector">
            <button 
              className="language-btn"
              onClick={() => setShowLanguageMenu(!showLanguageMenu)}
              title="Change Language"
            >
              <span className="language-icon">🌐</span>
              <span className="current-language">{getCurrentLanguage().native}</span>
            </button>
            {showLanguageMenu && (
              <div className="language-menu">
                {languages.map((lang) => (
                  <button
                    key={lang.code}
                    className={`language-option ${language === lang.code ? 'active' : ''}`}
                    onClick={() => handleLanguageSelect(lang.code)}
                  >
                    {lang.native}
                  </button>
                ))}
              </div>
            )}
          </div>
          
          {/* Logout Button */}
          <button className="logout-btn" onClick={handleLogout} title="Logout">
            <span className="logout-icon">🚪</span>
            <span className="logout-text">Logout</span>
          </button>
        </div>
      </div>

      {/* Response Display */}
      <div className="response-area">
        <div className="response-text">
          {currentResponse}
        </div>
        <div className="response-actions">
          <button 
            className="action-btn repeat-btn"
            onClick={() => handleCommand('repeat')}
          >
            🔄 Repeat
          </button>
          <button 
            className="action-btn slow-btn"
            onClick={() => handleCommand('slow')}
          >
            🐌 Slow
          </button>
        </div>
      </div>

      {/* Voice Input */}
      <div className="voice-section">
        <button 
          className={`voice-btn ${isListening ? 'listening' : ''}`}
          onClick={isListening ? stopVoiceInput : startVoiceInput}
        >
          {isListening ? '🎤 Listening...' : '🎤 Tap to Speak'}
        </button>
        {isListening && (
          <div className="voice-indicator">
            <div className="pulse"></div>
            <span>Speak now...</span>
          </div>
        )}
      </div>

      {/* Main Command Buttons */}
      <div className="command-grid">
        {Object.entries(commands).map(([key, cue]) => (
          <button
            key={key}
            className="command-btn"
            style={{ backgroundColor: cue.color }}
            onClick={() => handleCommand(key)}
          >
            <span className="command-icon">{cue.icon}</span>
            <span className="command-text">{cue.text}</span>
          </button>
        ))}
      </div>

      {/* Next Options */}
      {nextOptions.length > 0 && (
        <div className="next-options">
          <h3>What would you like to do next?</h3>
          <div className="options-grid">
            {nextOptions.map((option, index) => (
              <button
                key={index}
                className="option-btn"
                onClick={() => handleCommand(option.toLowerCase())}
              >
                {option}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Emergency Button (Always visible) */}
      <div className="emergency-section">
        <button 
          className="emergency-btn"
          onClick={() => handleCommand('emergency')}
        >
          🚨 EMERGENCY
        </button>
      </div>

      {/* Help Section */}
      <div className="help-section">
        <button 
          className="help-btn"
          onClick={() => handleCommand('help')}
        >
          ❓ Need Help?
        </button>
      </div>
    </div>
  );
};

export default SimpleInterface; 
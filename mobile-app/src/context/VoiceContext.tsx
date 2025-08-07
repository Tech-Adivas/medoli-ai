import React, { createContext, useContext, useState, useEffect } from 'react';
import Voice from '@react-native-voice/voice';
import { Alert } from 'react-native';

interface VoiceContextType {
  isListening: boolean;
  isSpeaking: boolean;
  recognizedText: string;
  startVoiceRecognition: () => Promise<void>;
  stopVoiceRecognition: () => Promise<string | null>;
  speakText: (text: string) => Promise<void>;
  stopSpeaking: () => Promise<void>;
  clearRecognizedText: () => void;
}

const VoiceContext = createContext<VoiceContextType | undefined>(undefined);

export const useVoice = () => {
  const context = useContext(VoiceContext);
  if (!context) {
    throw new Error('useVoice must be used within a VoiceProvider');
  }
  return context;
};

export const VoiceProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [recognizedText, setRecognizedText] = useState('');

  useEffect(() => {
    // Initialize voice recognition
    Voice.onSpeechStart = () => setIsListening(true);
    Voice.onSpeechEnd = () => setIsListening(false);
    Voice.onSpeechResults = (event: any) => {
      if (event.value && event.value.length > 0) {
        setRecognizedText(event.value[0]);
      }
    };
    Voice.onSpeechError = (event: any) => {
      console.error('Voice recognition error:', event);
      setIsListening(false);
      Alert.alert('Voice Error', 'Could not recognize speech. Please try again.');
    };

    return () => {
      Voice.destroy().then(Voice.removeAllListeners);
    };
  }, []);

  const startVoiceRecognition = async (): Promise<void> => {
    try {
      setRecognizedText('');
      await Voice.start('en-IN'); // Default to Indian English
    } catch (error) {
      console.error('Error starting voice recognition:', error);
      throw error;
    }
  };

  const stopVoiceRecognition = async (): Promise<string | null> => {
    try {
      await Voice.stop();
      return recognizedText || null;
    } catch (error) {
      console.error('Error stopping voice recognition:', error);
      return null;
    }
  };

  const speakText = async (text: string): Promise<void> => {
    try {
      setIsSpeaking(true);
      // For now, we'll use a simple approach
      // In a real implementation, you'd integrate with a TTS service
      console.log('Speaking:', text);
      
      // Simulate TTS delay
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Here you would integrate with actual TTS service
      // Example: await TTS.speak(text, { language: 'en-IN' });
      
    } catch (error) {
      console.error('Error speaking text:', error);
      throw error;
    } finally {
      setIsSpeaking(false);
    }
  };

  const stopSpeaking = async (): Promise<void> => {
    try {
      setIsSpeaking(false);
      // Stop TTS if it's running
      // Example: await TTS.stop();
    } catch (error) {
      console.error('Error stopping speech:', error);
      throw error;
    }
  };

  const clearRecognizedText = (): void => {
    setRecognizedText('');
  };

  const value: VoiceContextType = {
    isListening,
    isSpeaking,
    recognizedText,
    startVoiceRecognition,
    stopVoiceRecognition,
    speakText,
    stopSpeaking,
    clearRecognizedText,
  };

  return (
    <VoiceContext.Provider value={value}>
      {children}
    </VoiceContext.Provider>
  );
}; 
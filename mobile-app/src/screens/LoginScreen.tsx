import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  TextInput,
  Alert,
  KeyboardAvoidingView,
  Platform,
  Dimensions,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../context/AuthContext';
import { useVoice } from '../context/VoiceContext';
import { useTheme } from '../context/ThemeContext';

const { width } = Dimensions.get('window');

const LoginScreen = ({ navigation }: any) => {
  const [phone, setPhone] = useState('');
  const [otp, setOtp] = useState('');
  const [isOtpSent, setIsOtpSent] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [countdown, setCountdown] = useState(0);
  
  const { login } = useAuth();
  const { startVoiceRecognition, stopVoiceRecognition, isListening } = useVoice();
  const { theme } = useTheme();

  useEffect(() => {
    if (countdown > 0) {
      const timer = setTimeout(() => setCountdown(countdown - 1), 1000);
      return () => clearTimeout(timer);
    }
  }, [countdown]);

  const handleSendOTP = async () => {
    if (!phone || phone.length < 10) {
      Alert.alert('Invalid Phone', 'Please enter a valid phone number');
      return;
    }

    setIsLoading(true);
    try {
      // Simulate OTP sending
      await new Promise(resolve => setTimeout(resolve, 1000));
      setIsOtpSent(true);
      setCountdown(30);
      Alert.alert('OTP Sent', `OTP has been sent to ${phone}`);
    } catch (error) {
      Alert.alert('Error', 'Failed to send OTP. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleVerifyOTP = async () => {
    if (!otp || otp.length < 4) {
      Alert.alert('Invalid OTP', 'Please enter the 4-digit OTP');
      return;
    }

    setIsLoading(true);
    try {
      const success = await login(phone, otp);
      if (success) {
        navigation.replace('Home');
      }
    } catch (error) {
      Alert.alert('Login Failed', 'Invalid OTP. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleVoiceInput = async () => {
    if (isListening) {
      const result = await stopVoiceRecognition();
      if (result) {
        // Extract phone number or OTP from voice input
        const numbers = result.match(/\d+/g);
        if (numbers && numbers.length > 0) {
          if (!isOtpSent) {
            setPhone(numbers.join(''));
          } else {
            setOtp(numbers.join(''));
          }
        }
      }
    } else {
      await startVoiceRecognition();
    }
  };

  const LargeButton = ({ 
    title, 
    onPress, 
    color = theme.colors.primary,
    disabled = false 
  }: any) => (
    <TouchableOpacity
      style={[
        styles.largeButton,
        { backgroundColor: disabled ? theme.colors.disabled : color }
      ]}
      onPress={onPress}
      disabled={disabled}
      accessible={true}
      accessibilityLabel={title}
      accessibilityRole="button"
    >
      <Text style={styles.largeButtonText}>{title}</Text>
    </TouchableOpacity>
  );

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: theme.colors.background }]}>
      <KeyboardAvoidingView 
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={styles.keyboardView}
      >
        <View style={styles.content}>
          {/* Header */}
          <View style={styles.header}>
            <Ionicons 
              name="storefront" 
              size={80} 
              color={theme.colors.primary} 
            />
            <Text style={[styles.title, { color: theme.colors.text }]}>
              Welcome to Pasaar
            </Text>
            <Text style={[styles.subtitle, { color: theme.colors.textSecondary }]}>
              Voice-first marketplace for everyone
            </Text>
          </View>

          {/* Voice Input Button */}
          <TouchableOpacity
            style={[
              styles.voiceButton,
              { backgroundColor: isListening ? theme.colors.error : theme.colors.secondary }
            ]}
            onPress={handleVoiceInput}
            accessible={true}
            accessibilityLabel={isListening ? "Stop voice input" : "Start voice input"}
            accessibilityRole="button"
          >
            <Ionicons 
              name={isListening ? "mic" : "mic-outline"} 
              size={40} 
              color="white" 
            />
            <Text style={styles.voiceButtonText}>
              {isListening ? "Listening..." : "Voice Input"}
            </Text>
          </TouchableOpacity>

          {/* Phone Input */}
          <View style={styles.inputContainer}>
            <Text style={[styles.inputLabel, { color: theme.colors.text }]}>
              Phone Number
            </Text>
            <TextInput
              style={[
                styles.input,
                { 
                  borderColor: theme.colors.border,
                  color: theme.colors.text,
                  backgroundColor: theme.colors.surface,
                  fontSize: theme.fontSize.md
                }
              ]}
              value={phone}
              onChangeText={setPhone}
              placeholder="Enter phone number"
              placeholderTextColor={theme.colors.textSecondary}
              keyboardType="phone-pad"
              maxLength={10}
              accessible={true}
              accessibilityLabel="Phone number input"
            />
          </View>

          {/* OTP Input */}
          {isOtpSent && (
            <View style={styles.inputContainer}>
              <Text style={[styles.inputLabel, { color: theme.colors.text }]}>
                OTP Code
              </Text>
              <TextInput
                style={[
                  styles.input,
                  { 
                    borderColor: theme.colors.border,
                    color: theme.colors.text,
                    backgroundColor: theme.colors.surface,
                    fontSize: theme.fontSize.md
                  }
                ]}
                value={otp}
                onChangeText={setOtp}
                placeholder="Enter 4-digit OTP"
                placeholderTextColor={theme.colors.textSecondary}
                keyboardType="number-pad"
                maxLength={4}
                accessible={true}
                accessibilityLabel="OTP input"
              />
            </View>
          )}

          {/* Action Buttons */}
          <View style={styles.buttonContainer}>
            {!isOtpSent ? (
              <LargeButton
                title={isLoading ? "Sending..." : "Send OTP"}
                onPress={handleSendOTP}
                disabled={isLoading || !phone}
              />
            ) : (
              <LargeButton
                title={isLoading ? "Verifying..." : "Verify & Login"}
                onPress={handleVerifyOTP}
                disabled={isLoading || !otp}
              />
            )}
          </View>

          {/* Resend OTP */}
          {isOtpSent && countdown === 0 && (
            <TouchableOpacity
              style={styles.resendButton}
              onPress={handleSendOTP}
              disabled={isLoading}
            >
              <Text style={[styles.resendText, { color: theme.colors.primary }]}>
                Resend OTP
              </Text>
            </TouchableOpacity>
          )}

          {countdown > 0 && (
            <Text style={[styles.countdownText, { color: theme.colors.textSecondary }]}>
              Resend in {countdown}s
            </Text>
          )}

          {/* Register Link */}
          <View style={styles.registerContainer}>
            <Text style={[styles.registerText, { color: theme.colors.textSecondary }]}>
              New to Pasaar?{' '}
            </Text>
            <TouchableOpacity onPress={() => navigation.navigate('Register')}>
              <Text style={[styles.registerLink, { color: theme.colors.primary }]}>
                Create Account
              </Text>
            </TouchableOpacity>
          </View>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  keyboardView: {
    flex: 1,
  },
  content: {
    flex: 1,
    padding: 20,
    justifyContent: 'center',
  },
  header: {
    alignItems: 'center',
    marginBottom: 40,
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    marginTop: 20,
    marginBottom: 8,
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 16,
    textAlign: 'center',
  },
  voiceButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 15,
    borderRadius: 25,
    marginBottom: 30,
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.2,
    shadowRadius: 4,
  },
  voiceButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
    marginLeft: 10,
  },
  inputContainer: {
    marginBottom: 20,
  },
  inputLabel: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  input: {
    borderWidth: 2,
    borderRadius: 12,
    padding: 15,
    fontSize: 16,
  },
  buttonContainer: {
    marginBottom: 20,
  },
  largeButton: {
    padding: 20,
    borderRadius: 15,
    alignItems: 'center',
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.2,
    shadowRadius: 4,
  },
  largeButtonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
  },
  resendButton: {
    alignItems: 'center',
    marginBottom: 20,
  },
  resendText: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  countdownText: {
    textAlign: 'center',
    fontSize: 14,
    marginBottom: 20,
  },
  registerContainer: {
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
  },
  registerText: {
    fontSize: 16,
  },
  registerLink: {
    fontSize: 16,
    fontWeight: 'bold',
  },
});

export default LoginScreen; 
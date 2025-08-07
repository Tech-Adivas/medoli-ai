import React, { useState, useRef } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Alert,
  Dimensions,
  Image,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import * as ImagePicker from 'expo-image-picker';
import { Camera } from 'expo-camera';
import { useVoice } from '../context/VoiceContext';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const { width, height } = Dimensions.get('window');

const VoiceListingScreen = ({ navigation }: any) => {
  const [isListening, setIsListening] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [selectedImages, setSelectedImages] = useState<string[]>([]);
  const [aiGeneratedData, setAiGeneratedData] = useState<any>(null);
  const [listingStep, setListingStep] = useState<'photo' | 'voice' | 'review' | 'pricing'>('photo');
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();
  const cameraRef = useRef<Camera>(null);

  // 🚀 WOW FEATURE 1: AI-Powered Photo Analysis
  const analyzePhoto = async (imageUri: string) => {
    setIsAnalyzing(true);
    try {
      // Simulate AI analysis
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const mockAnalysis = {
        title: 'iPhone 13 Pro - Excellent Condition',
        category: 'Electronics',
        condition: 'Like New',
        suggestedPrice: 45000,
        description: 'iPhone 13 Pro 128GB, Pacific Blue, 95% battery health, no scratches, original box included',
        tags: ['Apple', 'iPhone', 'Smartphone', '5G'],
        confidence: 0.92,
      };
      
      setAiGeneratedData(mockAnalysis);
      await speakText(`I found an iPhone 13 Pro in excellent condition. Suggested price is ₹45,000. Would you like to proceed?`);
      
    } catch (error) {
      Alert.alert('Analysis Failed', 'Could not analyze the photo. Please try again.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  // 🚀 WOW FEATURE 2: One-Tap Photo Capture & Analysis
  const takePhoto = async () => {
    const { status } = await Camera.requestCameraPermissionsAsync();
    if (status !== 'granted') {
      Alert.alert('Camera Permission', 'Please allow camera access to take photos.');
      return;
    }

    if (cameraRef.current) {
      const photo = await cameraRef.current.takePictureAsync({
        quality: 0.8,
        base64: true,
      });
      
      setSelectedImages([photo.uri]);
      await analyzePhoto(photo.uri);
      setListingStep('voice');
    }
  };

  // 🚀 WOW FEATURE 3: Voice-Controlled Listing Creation
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('price') || lowerCommand.includes('cost')) {
      // Extract price from voice
      const priceMatch = command.match(/\d+/);
      if (priceMatch) {
        setAiGeneratedData(prev => ({ ...prev, suggestedPrice: parseInt(priceMatch[0]) }));
        await speakText(`Price set to ₹${priceMatch[0]}. Ready to list?`);
      }
    } else if (lowerCommand.includes('list') || lowerCommand.includes('post')) {
      await createListing();
    } else if (lowerCommand.includes('cancel')) {
      navigation.goBack();
    } else {
      // Update description from voice
      setAiGeneratedData(prev => ({ ...prev, description: command }));
      await speakText('Description updated. Say "list" to post or "cancel" to go back.');
    }
  };

  // 🚀 WOW FEATURE 4: Instant Listing Creation
  const createListing = async () => {
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      Alert.alert(
        '🎉 Listing Created!',
        'Your item is now live! You can go LIVE to show it to buyers.',
        [
          {
            text: 'Go LIVE Now',
            onPress: () => navigation.navigate('LiveStream', { productId: 'new-listing' }),
          },
          {
            text: 'View Listing',
            onPress: () => navigation.navigate('ProductDetail', { productId: 'new-listing' }),
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to create listing. Please try again.');
    }
  };

  const startVoiceInput = async () => {
    setIsListening(true);
    try {
      await startVoiceRecognition();
    } catch (error) {
      console.error('Voice recognition error:', error);
      setIsListening(false);
    }
  };

  const stopVoiceInput = async () => {
    setIsListening(false);
    try {
      const result = await stopVoiceRecognition();
      if (result) {
        handleVoiceCommand(result);
      }
    } catch (error) {
      console.error('Stop voice recognition error:', error);
    }
  };

  const QuickActionButton = ({ 
    icon, 
    title, 
    onPress, 
    color = theme.colors.primary,
    disabled = false 
  }: any) => (
    <TouchableOpacity
      style={[
        styles.quickActionButton,
        { backgroundColor: disabled ? theme.colors.disabled : color }
      ]}
      onPress={onPress}
      disabled={disabled}
      accessible={true}
      accessibilityLabel={title}
      accessibilityRole="button"
    >
      <Ionicons name={icon} size={32} color="white" />
      <Text style={styles.quickActionText}>{title}</Text>
    </TouchableOpacity>
  );

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: theme.colors.background }]}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        {/* Header */}
        <View style={styles.header}>
          <TouchableOpacity onPress={() => navigation.goBack()}>
            <Ionicons name="arrow-back" size={24} color={theme.colors.text} />
          </TouchableOpacity>
          <Text style={[styles.headerTitle, { color: theme.colors.text }]}>
            Create Listing
          </Text>
          <View style={{ width: 24 }} />
        </View>

        {/* Step Indicator */}
        <View style={styles.stepIndicator}>
          <View style={[styles.step, listingStep === 'photo' && styles.activeStep]}>
            <Ionicons name="camera" size={20} color={listingStep === 'photo' ? 'white' : theme.colors.textSecondary} />
            <Text style={[styles.stepText, listingStep === 'photo' && styles.activeStepText]}>Photo</Text>
          </View>
          <View style={[styles.step, listingStep === 'voice' && styles.activeStep]}>
            <Ionicons name="mic" size={20} color={listingStep === 'voice' ? 'white' : theme.colors.textSecondary} />
            <Text style={[styles.stepText, listingStep === 'voice' && styles.activeStepText]}>Voice</Text>
          </View>
          <View style={[styles.step, listingStep === 'review' && styles.activeStep]}>
            <Ionicons name="checkmark" size={20} color={listingStep === 'review' ? 'white' : theme.colors.textSecondary} />
            <Text style={[styles.stepText, listingStep === 'review' && styles.activeStepText]}>Review</Text>
          </View>
        </View>

        {/* Photo Capture Section */}
        {listingStep === 'photo' && (
          <View style={styles.section}>
            <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
              📸 Take Photo of Your Item
            </Text>
            <Text style={[styles.sectionSubtitle, { color: theme.colors.textSecondary }]}>
              AI will automatically analyze and suggest details
            </Text>

            <View style={styles.cameraContainer}>
              <Camera
                ref={cameraRef}
                style={styles.camera}
                type={Camera.Constants.Type.back}
              >
                <View style={styles.cameraOverlay}>
                  <View style={styles.cameraFrame} />
                  <Text style={styles.cameraText}>Position item in frame</Text>
                </View>
              </Camera>
            </View>

            <View style={styles.cameraControls}>
              <QuickActionButton
                icon="camera"
                title="Take Photo"
                onPress={takePhoto}
                color={theme.colors.success}
              />
              <QuickActionButton
                icon="images"
                title="Choose from Gallery"
                onPress={() => {
                  // Image picker logic
                }}
                color={theme.colors.secondary}
              />
            </View>
          </View>
        )}

        {/* Voice Input Section */}
        {listingStep === 'voice' && (
          <View style={styles.section}>
            <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
              🎤 Describe Your Item
            </Text>
            <Text style={[styles.sectionSubtitle, { color: theme.colors.textSecondary }]}>
              Speak naturally about your item
            </Text>

            {/* AI Analysis Results */}
            {aiGeneratedData && (
              <View style={[styles.aiResults, { backgroundColor: theme.colors.surface }]}>
                <View style={styles.aiHeader}>
                  <Ionicons name="sparkles" size={24} color={theme.colors.primary} />
                  <Text style={[styles.aiTitle, { color: theme.colors.text }]}>
                    AI Analysis Results
                  </Text>
                </View>
                
                <View style={styles.aiContent}>
                  <Text style={[styles.aiItem, { color: theme.colors.text }]}>
                    <Text style={styles.aiLabel}>Title:</Text> {aiGeneratedData.title}
                  </Text>
                  <Text style={[styles.aiItem, { color: theme.colors.text }]}>
                    <Text style={styles.aiLabel}>Category:</Text> {aiGeneratedData.category}
                  </Text>
                  <Text style={[styles.aiItem, { color: theme.colors.text }]}>
                    <Text style={styles.aiLabel}>Condition:</Text> {aiGeneratedData.condition}
                  </Text>
                  <Text style={[styles.aiItem, { color: theme.colors.text }]}>
                    <Text style={styles.aiLabel}>Suggested Price:</Text> ₹{aiGeneratedData.suggestedPrice}
                  </Text>
                  <Text style={[styles.aiItem, { color: theme.colors.text }]}>
                    <Text style={styles.aiLabel}>Confidence:</Text> {Math.round(aiGeneratedData.confidence * 100)}%
                  </Text>
                </View>
              </View>
            )}

            {/* Voice Input Button */}
            <TouchableOpacity
              style={[
                styles.voiceButton,
                { backgroundColor: isListening ? theme.colors.error : theme.colors.primary }
              ]}
              onPress={isListening ? stopVoiceInput : startVoiceInput}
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
                {isListening ? "Listening..." : "Tap to Speak"}
              </Text>
            </TouchableOpacity>

            <Text style={[styles.voiceHint, { color: theme.colors.textSecondary }]}>
              Say: "Price is 50000" or "Add more details" or "List now"
            </Text>
          </View>
        )}

        {/* Review Section */}
        {listingStep === 'review' && (
          <View style={styles.section}>
            <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
              ✅ Review Your Listing
            </Text>

            <View style={[styles.reviewCard, { backgroundColor: theme.colors.surface }]}>
              {selectedImages.length > 0 && (
                <Image source={{ uri: selectedImages[0] }} style={styles.reviewImage} />
              )}
              
              <View style={styles.reviewContent}>
                <Text style={[styles.reviewTitle, { color: theme.colors.text }]}>
                  {aiGeneratedData?.title}
                </Text>
                <Text style={[styles.reviewPrice, { color: theme.colors.primary }]}>
                  ₹{aiGeneratedData?.suggestedPrice}
                </Text>
                <Text style={[styles.reviewDescription, { color: theme.colors.textSecondary }]}>
                  {aiGeneratedData?.description}
                </Text>
              </View>
            </View>

            <View style={styles.reviewActions}>
              <QuickActionButton
                icon="create"
                title="Edit Details"
                onPress={() => setListingStep('voice')}
                color={theme.colors.secondary}
              />
              <QuickActionButton
                icon="checkmark-circle"
                title="List Now"
                onPress={createListing}
                color={theme.colors.success}
              />
            </View>
          </View>
        )}

        {/* Loading State */}
        {isAnalyzing && (
          <View style={styles.loadingOverlay}>
            <View style={[styles.loadingCard, { backgroundColor: theme.colors.surface }]}>
              <ActivityIndicator size="large" color={theme.colors.primary} />
              <Text style={[styles.loadingText, { color: theme.colors.text }]}>
                🤖 AI is analyzing your photo...
              </Text>
              <Text style={[styles.loadingSubtext, { color: theme.colors.textSecondary }]}>
                Detecting item type, condition, and suggesting price
              </Text>
            </View>
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  scrollContent: {
    padding: 20,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: 'bold',
  },
  stepIndicator: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginBottom: 30,
    paddingHorizontal: 20,
  },
  step: {
    alignItems: 'center',
    padding: 10,
    borderRadius: 20,
    minWidth: 80,
  },
  activeStep: {
    backgroundColor: '#2563EB',
  },
  stepText: {
    fontSize: 12,
    marginTop: 4,
  },
  activeStepText: {
    color: 'white',
    fontWeight: 'bold',
  },
  section: {
    marginBottom: 30,
  },
  sectionTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 8,
    textAlign: 'center',
  },
  sectionSubtitle: {
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 20,
  },
  cameraContainer: {
    height: 300,
    borderRadius: 15,
    overflow: 'hidden',
    marginBottom: 20,
  },
  camera: {
    flex: 1,
  },
  cameraOverlay: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  cameraFrame: {
    width: 200,
    height: 200,
    borderWidth: 2,
    borderColor: 'white',
    borderRadius: 10,
  },
  cameraText: {
    color: 'white',
    fontSize: 16,
    marginTop: 20,
    textAlign: 'center',
  },
  cameraControls: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  quickActionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 15,
    borderRadius: 12,
    minWidth: 120,
    justifyContent: 'center',
  },
  quickActionText: {
    color: 'white',
    fontSize: 14,
    fontWeight: 'bold',
    marginLeft: 8,
  },
  aiResults: {
    padding: 20,
    borderRadius: 15,
    marginBottom: 20,
  },
  aiHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 15,
  },
  aiTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginLeft: 10,
  },
  aiContent: {
    gap: 8,
  },
  aiItem: {
    fontSize: 14,
  },
  aiLabel: {
    fontWeight: 'bold',
  },
  voiceButton: {
    alignItems: 'center',
    justifyContent: 'center',
    padding: 30,
    borderRadius: 100,
    marginBottom: 20,
    elevation: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
  },
  voiceButtonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    marginTop: 10,
  },
  voiceHint: {
    textAlign: 'center',
    fontSize: 14,
    fontStyle: 'italic',
  },
  reviewCard: {
    borderRadius: 15,
    overflow: 'hidden',
    marginBottom: 20,
  },
  reviewImage: {
    width: '100%',
    height: 200,
    resizeMode: 'cover',
  },
  reviewContent: {
    padding: 20,
  },
  reviewTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  reviewPrice: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  reviewDescription: {
    fontSize: 14,
    lineHeight: 20,
  },
  reviewActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  loadingOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: 'rgba(0,0,0,0.7)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingCard: {
    padding: 30,
    borderRadius: 15,
    alignItems: 'center',
    margin: 20,
  },
  loadingText: {
    fontSize: 18,
    fontWeight: 'bold',
    marginTop: 15,
    marginBottom: 8,
  },
  loadingSubtext: {
    fontSize: 14,
    textAlign: 'center',
  },
});

export default VoiceListingScreen; 
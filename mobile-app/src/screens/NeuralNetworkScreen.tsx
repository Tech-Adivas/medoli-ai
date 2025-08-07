import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  Dimensions,
  ScrollView,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useVoice } from '../context/VoiceContext';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const { width } = Dimensions.get('window');

const NeuralNetworkScreen = ({ navigation }: any) => {
  const [neuralPredictions, setNeuralPredictions] = useState<any[]>([]);
  const [userBehavior, setUserBehavior] = useState<any[]>([]);
  const [aiOptimizations, setAiOptimizations] = useState<any[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [neuralConfidence, setNeuralConfidence] = useState(0);
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();

  useEffect(() => {
    loadNeuralData();
  }, []);

  // 🚀 WOW FEATURE 1: Neural Network Predictions
  const loadNeuralData = async () => {
    try {
      const mockNeuralPredictions = [
        {
          id: '1',
          type: 'User Behavior',
          prediction: 'Will buy iPhone 15 Pro within 3 days',
          confidence: 94.2,
          factors: ['Search History', 'Price Sensitivity', 'Brand Preference'],
          neuralNodes: 1250000,
          trainingData: '2.5M user interactions',
        },
        {
          id: '2',
          type: 'Market Trend',
          prediction: 'Electronics prices will rise 15% in 2 weeks',
          confidence: 89.7,
          factors: ['Supply Chain', 'Demand Patterns', 'Seasonal Trends'],
          neuralNodes: 890000,
          trainingData: '1.8M market data points',
        },
        {
          id: '3',
          type: 'Listing Optimization',
          prediction: 'Add "Gaming" tag for 40% more views',
          confidence: 92.1,
          factors: ['Category Analysis', 'Viewer Demographics', 'Search Patterns'],
          neuralNodes: 650000,
          trainingData: '1.2M listing interactions',
        },
      ];
      
      setNeuralPredictions(mockNeuralPredictions);
      
      const mockUserBehavior = [
        {
          id: '1',
          behavior: 'Price Comparison',
          frequency: 'High',
          pattern: 'Compares 3-5 similar items',
          neuralInsight: 'Price-conscious buyer, responds to discounts',
          recommendation: 'Show competitive pricing',
        },
        {
          id: '2',
          behavior: 'Category Browsing',
          frequency: 'Medium',
          pattern: 'Spends 5-8 minutes per category',
          neuralInsight: 'Exploratory buyer, open to suggestions',
          recommendation: 'Show related categories',
        },
        {
          id: '3',
          behavior: 'Trust Verification',
          frequency: 'Very High',
          pattern: 'Checks seller ratings and reviews',
          neuralInsight: 'Trust-focused buyer, values reputation',
          recommendation: 'Highlight trust indicators',
        },
      ];
      
      setUserBehavior(mockUserBehavior);
      
      const mockAiOptimizations = [
        {
          id: '1',
          optimization: 'Dynamic Pricing',
          currentValue: 'Fixed ₹45,000',
          optimizedValue: '₹42,000 - ₹48,000 range',
          benefit: '+23% conversion rate',
          neuralConfidence: 96.8,
        },
        {
          id: '2',
          optimization: 'Listing Timing',
          currentValue: 'Posted now',
          optimizedValue: 'Post on Tuesday 2 PM',
          benefit: '+35% initial views',
          neuralConfidence: 91.4,
        },
        {
          id: '3',
          optimization: 'Image Optimization',
          currentValue: '5 photos',
          optimizedValue: '8 photos + 360° view',
          benefit: '+47% engagement',
          neuralConfidence: 94.2,
        },
      ];
      
      setAiOptimizations(mockAiOptimizations);
      
      await speakText('Neural network ready. Say "analyze behavior", "optimize listing", or "predict trends".');
      
    } catch (error) {
      Alert.alert('Neural Error', 'Failed to load neural network data.');
    }
  };

  // 🚀 WOW FEATURE 2: Voice-Controlled Neural Analysis
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('analyze') || lowerCommand.includes('behavior')) {
      await analyzeUserBehavior();
    } else if (lowerCommand.includes('optimize') || lowerCommand.includes('listing')) {
      await optimizeListing();
    } else if (lowerCommand.includes('predict') || lowerCommand.includes('trend')) {
      await predictMarketTrends();
    } else if (lowerCommand.includes('learn') || lowerCommand.includes('train')) {
      await trainNeuralNetwork();
    } else if (lowerCommand.includes('personalize') || lowerCommand.includes('customize')) {
      await personalizeExperience();
    } else {
      await speakText('Say "analyze behavior", "optimize listing", "predict trends", or "train neural network".');
    }
  };

  // 🚀 WOW FEATURE 3: Neural User Behavior Analysis
  const analyzeUserBehavior = async () => {
    try {
      setNeuralConfidence(0);
      
      // Simulate neural analysis
      const interval = setInterval(() => {
        setNeuralConfidence(prev => {
          if (prev >= 95) {
            clearInterval(interval);
            return 95;
          }
          return prev + 3;
        });
      }, 150);
      
      await speakText('Neural network analyzing user behavior patterns...');
      
      setTimeout(() => {
        Alert.alert(
          '🧠 Neural Analysis Complete',
          `User behavior analyzed with ${neuralConfidence}% neural confidence:\n\n• Price-conscious buyer pattern detected\n• Trust verification behavior identified\n• Category exploration patterns mapped\n• Personalized recommendations ready`,
          [
            {
              text: 'View Details',
              onPress: () => navigation.navigate('BehaviorAnalysis'),
            },
            {
              text: 'Apply Insights',
              onPress: () => personalizeExperience(),
            },
            {
              text: 'OK',
              style: 'cancel',
            },
          ]
        );
      }, 2500);
      
    } catch (error) {
      Alert.alert('Error', 'Failed to analyze user behavior.');
    }
  };

  // 🚀 WOW FEATURE 4: Neural Listing Optimization
  const optimizeListing = async () => {
    try {
      Alert.alert(
        '🧠 Neural Listing Optimization',
        'AI will analyze your listing and suggest optimizations based on neural network patterns:',
        [
          {
            text: 'Optimize Now',
            onPress: () => {
              setTimeout(() => {
                Alert.alert(
                  '🎯 Neural Optimization Complete',
                  'AI found 3 optimization opportunities:\n\n• Dynamic pricing: +23% conversion\n• Better timing: +35% views\n• Enhanced images: +47% engagement\n\nApply these optimizations?',
                  [
                    {
                      text: 'Apply All',
                      onPress: () => navigation.navigate('ApplyOptimizations'),
                    },
                    {
                      text: 'View Details',
                      onPress: () => navigation.navigate('OptimizationDetails'),
                    },
                    {
                      text: 'Cancel',
                      style: 'cancel',
                    },
                  ]
                );
              }, 2000);
            },
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to optimize listing.');
    }
  };

  // 🚀 WOW FEATURE 5: Neural Market Prediction
  const predictMarketTrends = async () => {
    try {
      Alert.alert(
        '🔮 Neural Market Prediction',
        'AI will predict market trends using neural network analysis:',
        [
          {
            text: 'Predict Now',
            onPress: () => {
              setTimeout(() => {
                Alert.alert(
                  '📊 Neural Predictions Ready',
                  'Based on 2.5M data points:\n\n• Electronics: +15% price increase in 2 weeks\n• Gaming: +28% demand spike\n• Furniture: -8% price drop\n• Vehicles: Stable with slight increase\n\nConfidence: 89.7%',
                  [
                    {
                      text: 'View Full Report',
                      onPress: () => navigation.navigate('MarketPredictions'),
                    },
                    {
                      text: 'Set Alerts',
                      onPress: () => navigation.navigate('SetAlerts'),
                    },
                    {
                      text: 'Cancel',
                      style: 'cancel',
                    },
                  ]
                );
              }, 1800);
            },
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to predict market trends.');
    }
  };

  const trainNeuralNetwork = async () => {
    await speakText('Training neural network with new user data. This improves prediction accuracy by 2.3%.');
  };

  const personalizeExperience = async () => {
    await speakText('Personalizing your experience based on neural network analysis. Showing relevant products and optimized pricing.');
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

  const NeuralPredictionCard = ({ item }: any) => (
    <View style={[styles.neuralCard, { backgroundColor: theme.colors.surface }]}>
      <View style={styles.neuralHeader}>
        <Text style={[styles.neuralType, { color: theme.colors.text }]}>
          {item.type}
        </Text>
        <View style={[styles.confidenceBadge, { backgroundColor: theme.colors.success }]}>
          <Text style={styles.confidenceText}>{item.confidence}%</Text>
        </View>
      </View>
      
      <Text style={[styles.neuralPrediction, { color: theme.colors.primary }]}>
        {item.prediction}
      </Text>
      
      <View style={styles.neuralFactors}>
        <Text style={[styles.factorsLabel, { color: theme.colors.textSecondary }]}>
          Neural Factors:
        </Text>
        {item.factors.map((factor: string, index: number) => (
          <Text key={index} style={[styles.factorText, { color: theme.colors.textSecondary }]}>
            • {factor}
          </Text>
        ))}
      </View>
      
      <View style={styles.neuralStats}>
        <View style={styles.statItem}>
          <Ionicons name="analytics" size={16} color={theme.colors.primary} />
          <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
            {item.neuralNodes.toLocaleString()} nodes
          </Text>
        </View>
        
        <View style={styles.statItem}>
          <Ionicons name="school" size={16} color={theme.colors.warning} />
          <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
            {item.trainingData}
          </Text>
        </View>
      </View>
    </View>
  );

  const UserBehaviorCard = ({ item }: any) => (
    <View style={[styles.behaviorCard, { backgroundColor: theme.colors.surface }]}>
      <View style={styles.behaviorHeader}>
        <Text style={[styles.behaviorTitle, { color: theme.colors.text }]}>
          {item.behavior}
        </Text>
        <View style={[styles.frequencyBadge, { backgroundColor: theme.colors.primary }]}>
          <Text style={styles.frequencyText}>{item.frequency}</Text>
        </View>
      </View>
      
      <Text style={[styles.behaviorPattern, { color: theme.colors.textSecondary }]}>
        Pattern: {item.pattern}
      </Text>
      
      <View style={styles.neuralInsight}>
        <Text style={[styles.insightLabel, { color: theme.colors.warning }]}>
          🧠 Neural Insight:
        </Text>
        <Text style={[styles.insightText, { color: theme.colors.textSecondary }]}>
          {item.neuralInsight}
        </Text>
      </View>
      
      <View style={styles.recommendation}>
        <Text style={[styles.recommendationLabel, { color: theme.colors.success }]}>
          💡 Recommendation:
        </Text>
        <Text style={[styles.recommendationText, { color: theme.colors.textSecondary }]}>
          {item.recommendation}
        </Text>
      </View>
    </View>
  );

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: theme.colors.background }]}>
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity onPress={() => navigation.goBack()}>
          <Ionicons name="arrow-back" size={24} color={theme.colors.text} />
        </TouchableOpacity>
        <Text style={[styles.headerTitle, { color: theme.colors.text }]}>
          Neural Network AI
        </Text>
        <TouchableOpacity
          style={[styles.voiceButton, { backgroundColor: isListening ? theme.colors.error : theme.colors.primary }]}
          onPress={isListening ? stopVoiceInput : startVoiceInput}
        >
          <Ionicons 
            name={isListening ? "mic" : "mic-outline"} 
            size={20} 
            color="white" 
          />
        </TouchableOpacity>
      </View>

      {/* Voice Instructions */}
      <View style={[styles.voiceInstructions, { backgroundColor: theme.colors.surface }]}>
        <Text style={[styles.voiceInstructionText, { color: theme.colors.textSecondary }]}>
          🎤 Say: "Analyze behavior", "Optimize listing", "Predict trends", or "Train neural network"
        </Text>
      </View>

      {/* Neural Confidence Indicator */}
      <View style={[styles.neuralConfidenceIndicator, { backgroundColor: theme.colors.surface }]}>
        <Text style={[styles.confidenceLabel, { color: theme.colors.text }]}>
          Neural Confidence: {neuralConfidence}%
        </Text>
        <View style={[styles.confidenceBar, { backgroundColor: theme.colors.background }]}>
          <View 
            style={[
              styles.confidenceFill, 
              { 
                backgroundColor: theme.colors.success,
                width: `${neuralConfidence}%` 
              }
            ]} 
          />
        </View>
      </View>

      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Neural Predictions */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🧠 Neural Predictions
          </Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false}>
            {neuralPredictions.map((prediction) => (
              <NeuralPredictionCard key={prediction.id} item={prediction} />
            ))}
          </ScrollView>
        </View>

        {/* User Behavior Analysis */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            👤 User Behavior Analysis
          </Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false}>
            {userBehavior.map((behavior) => (
              <UserBehaviorCard key={behavior.id} item={behavior} />
            ))}
          </ScrollView>
        </View>

        {/* AI Optimizations */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            ⚡ AI Optimizations
          </Text>
          <View style={styles.optimizationsContainer}>
            {aiOptimizations.map((optimization) => (
              <View key={optimization.id} style={[styles.optimizationCard, { backgroundColor: theme.colors.surface }]}>
                <Text style={[styles.optimizationType, { color: theme.colors.text }]}>
                  {optimization.optimization}
                </Text>
                
                <View style={styles.optimizationComparison}>
                  <Text style={[styles.currentValue, { color: theme.colors.textSecondary }]}>
                    Current: {optimization.currentValue}
                  </Text>
                  <Text style={[styles.optimizedValue, { color: theme.colors.primary }]}>
                    Optimized: {optimization.optimizedValue}
                  </Text>
                </View>
                
                <Text style={[styles.optimizationBenefit, { color: theme.colors.success }]}>
                  {optimization.benefit}
                </Text>
                
                <Text style={[styles.neuralConfidence, { color: theme.colors.textSecondary }]}>
                  {optimization.neuralConfidence}% neural confidence
                </Text>
              </View>
            ))}
          </View>
        </View>

        {/* Neural Actions */}
        <View style={styles.neuralActions}>
          <TouchableOpacity
            style={[styles.neuralActionButton, { backgroundColor: theme.colors.primary }]}
            onPress={analyzeUserBehavior}
          >
            <Ionicons name="analytics" size={24} color="white" />
            <Text style={styles.neuralActionText}>Analyze Behavior</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.neuralActionButton, { backgroundColor: theme.colors.success }]}
            onPress={optimizeListing}
          >
            <Ionicons name="trending-up" size={24} color="white" />
            <Text style={styles.neuralActionText}>Optimize Listing</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.neuralActionButton, { backgroundColor: theme.colors.warning }]}
            onPress={predictMarketTrends}
          >
            <Ionicons name="analytics" size={24} color="white" />
            <Text style={styles.neuralActionText}>Predict Trends</Text>
          </TouchableOpacity>
        </View>

        {/* Neural Features Info */}
        <View style={[styles.neuralFeatures, { backgroundColor: theme.colors.surface }]}>
          <Text style={[styles.featuresTitle, { color: theme.colors.text }]}>
            🚀 Neural Network Features
          </Text>
          <View style={styles.featuresList}>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • 2.5M+ neural nodes for behavior analysis
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Real-time user behavior prediction
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • AI-powered listing optimization
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Market trend prediction with 89.7% accuracy
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Continuous neural network learning
            </Text>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: 20,
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: 'bold',
  },
  voiceButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
  },
  voiceInstructions: {
    margin: 20,
    padding: 15,
    borderRadius: 10,
  },
  voiceInstructionText: {
    fontSize: 14,
    textAlign: 'center',
  },
  neuralConfidenceIndicator: {
    margin: 20,
    padding: 15,
    borderRadius: 10,
  },
  confidenceLabel: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 10,
  },
  confidenceBar: {
    height: 8,
    borderRadius: 4,
    overflow: 'hidden',
  },
  confidenceFill: {
    height: '100%',
    borderRadius: 4,
  },
  section: {
    marginBottom: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginHorizontal: 20,
    marginBottom: 15,
  },
  neuralCard: {
    width: 280,
    marginRight: 15,
    padding: 15,
    borderRadius: 15,
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  neuralHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  neuralType: {
    fontSize: 16,
    fontWeight: 'bold',
    flex: 1,
  },
  confidenceBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  confidenceText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
  },
  neuralPrediction: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 10,
    lineHeight: 22,
  },
  neuralFactors: {
    marginBottom: 10,
  },
  factorsLabel: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  factorText: {
    fontSize: 10,
    lineHeight: 14,
  },
  neuralStats: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  statItem: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  statText: {
    fontSize: 10,
    marginLeft: 4,
  },
  behaviorCard: {
    width: 250,
    marginRight: 15,
    padding: 15,
    borderRadius: 15,
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  behaviorHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  behaviorTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    flex: 1,
  },
  frequencyBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  frequencyText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  behaviorPattern: {
    fontSize: 12,
    marginBottom: 10,
  },
  neuralInsight: {
    marginBottom: 10,
  },
  insightLabel: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  insightText: {
    fontSize: 10,
    lineHeight: 14,
  },
  recommendation: {
    marginBottom: 10,
  },
  recommendationLabel: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  recommendationText: {
    fontSize: 10,
    lineHeight: 14,
  },
  optimizationsContainer: {
    paddingHorizontal: 20,
  },
  optimizationCard: {
    marginBottom: 15,
    padding: 15,
    borderRadius: 12,
  },
  optimizationType: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  optimizationComparison: {
    marginBottom: 8,
  },
  currentValue: {
    fontSize: 14,
  },
  optimizedValue: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  optimizationBenefit: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 5,
  },
  neuralConfidence: {
    fontSize: 12,
  },
  neuralActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 20,
    backgroundColor: 'white',
  },
  neuralActionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 15,
    paddingVertical: 10,
    borderRadius: 20,
    minWidth: 100,
  },
  neuralActionText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  neuralFeatures: {
    padding: 20,
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
  },
  featuresTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 15,
  },
  featuresList: {
    gap: 8,
  },
  feature: {
    fontSize: 14,
    lineHeight: 20,
  },
});

export default NeuralNetworkScreen; 
import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  Dimensions,
  ScrollView,
  Animated,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useVoice } from '../context/VoiceContext';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const { width } = Dimensions.get('window');

const QuantumMarketplaceScreen = ({ navigation }: any) => {
  const [quantumState, setQuantumState] = useState<'superposition' | 'entangled' | 'measured'>('superposition');
  const [isListening, setIsListening] = useState(false);
  const [quantumPredictions, setQuantumPredictions] = useState<any[]>([]);
  const [quantumOptimizations, setQuantumOptimizations] = useState<any[]>([]);
  const [entangledDeals, setEntangledDeals] = useState<any[]>([]);
  const [quantumConfidence, setQuantumConfidence] = useState(0);
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();
  const quantumAnimation = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    loadQuantumData();
    startQuantumAnimation();
  }, []);

  // 🚀 WOW FEATURE 1: Quantum Market Analysis
  const loadQuantumData = async () => {
    try {
      const mockQuantumPredictions = [
        {
          id: '1',
          product: 'iPhone 15 Pro',
          currentPrice: 149999,
          quantumPrediction: 165000,
          confidence: 94.7,
          timeframe: '7 days',
          quantumFactors: ['Demand Spike', 'Supply Constraint', 'Market Sentiment'],
          superposition: ['High Demand', 'Low Supply', 'Price Increase'],
        },
        {
          id: '2',
          product: 'Tesla Model 3',
          currentPrice: 2500000,
          quantumPrediction: 2350000,
          confidence: 87.3,
          timeframe: '14 days',
          quantumFactors: ['Competition', 'Tax Benefits', 'Market Correction'],
          superposition: ['Price Drop', 'Stable', 'Slight Increase'],
        },
      ];
      
      setQuantumPredictions(mockQuantumPredictions);
      
      const mockOptimizations = [
        {
          id: '1',
          type: 'Price Optimization',
          currentValue: 45000,
          optimizedValue: 48500,
          quantumBenefit: '+₹3,500',
          confidence: 96.8,
          factors: ['Market Analysis', 'Competition', 'Demand Curve'],
        },
        {
          id: '2',
          type: 'Timing Optimization',
          currentValue: 'Now',
          optimizedValue: '3 days later',
          quantumBenefit: '+₹8,200',
          confidence: 89.4,
          factors: ['Market Cycle', 'Buyer Behavior', 'Supply Timing'],
        },
      ];
      
      setQuantumOptimizations(mockOptimizations);
      
      await speakText('Quantum marketplace ready. Say "analyze market", "optimize price", or "find entangled deals".');
      
    } catch (error) {
      Alert.alert('Quantum Error', 'Failed to load quantum market data.');
    }
  };

  // 🚀 WOW FEATURE 2: Voice-Controlled Quantum Analysis
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('analyze') || lowerCommand.includes('quantum')) {
      await analyzeQuantumMarket();
    } else if (lowerCommand.includes('optimize') || lowerCommand.includes('price')) {
      await optimizeQuantumPrice();
    } else if (lowerCommand.includes('entangled') || lowerCommand.includes('deal')) {
      await findEntangledDeals();
    } else if (lowerCommand.includes('superposition') || lowerCommand.includes('state')) {
      await showQuantumSuperposition();
    } else if (lowerCommand.includes('measure') || lowerCommand.includes('collapse')) {
      await measureQuantumState();
    } else {
      await speakText('Say "analyze market", "optimize price", "find entangled deals", or "quantum prediction".');
    }
  };

  // 🚀 WOW FEATURE 3: Quantum Market Analysis
  const analyzeQuantumMarket = async () => {
    try {
      setQuantumState('superposition');
      setQuantumConfidence(0);
      
      // Simulate quantum analysis
      const interval = setInterval(() => {
        setQuantumConfidence(prev => {
          if (prev >= 95) {
            clearInterval(interval);
            return 95;
          }
          return prev + 5;
        });
      }, 200);
      
      await speakText('Quantum analysis in progress. Analyzing market superposition states...');
      
      setTimeout(() => {
        Alert.alert(
          '🔬 Quantum Analysis Complete',
          `Market analyzed with ${quantumConfidence}% quantum confidence:\n\n• 3 price optimization opportunities\n• 2 entangled deal matches\n• 5 quantum predictions ready\n• Market superposition: Stable`,
          [
            {
              text: 'View Details',
              onPress: () => navigation.navigate('QuantumAnalysisDetails'),
            },
            {
              text: 'Apply Optimizations',
              onPress: () => optimizeQuantumPrice(),
            },
            {
              text: 'OK',
              style: 'cancel',
            },
          ]
        );
      }, 3000);
      
    } catch (error) {
      Alert.alert('Error', 'Failed to perform quantum analysis.');
    }
  };

  // 🚀 WOW FEATURE 4: Quantum Price Optimization
  const optimizeQuantumPrice = async () => {
    try {
      Alert.alert(
        '⚛️ Quantum Price Optimization',
        'Quantum algorithm will find the optimal price considering all possible market states:',
        [
          {
            text: 'Optimize Now',
            onPress: () => {
              setQuantumState('entangled');
              setTimeout(() => {
                Alert.alert(
                  '🎯 Quantum Optimization Complete',
                  'Optimal price found using quantum superposition:\n\n• Current: ₹45,000\n• Optimized: ₹48,500\n• Quantum Benefit: +₹3,500\n• Confidence: 96.8%',
                  [
                    {
                      text: 'Apply Optimization',
                      onPress: () => navigation.navigate('ApplyOptimization'),
                    },
                    {
                      text: 'View Analysis',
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
      Alert.alert('Error', 'Failed to optimize price.');
    }
  };

  // 🚀 WOW FEATURE 5: Entangled Deal Discovery
  const findEntangledDeals = async () => {
    try {
      Alert.alert(
        '🔗 Quantum Entangled Deals',
        'Finding deals where buyer and seller are quantum-entangled (perfect matches):',
        [
          {
            text: 'Find Entangled Deals',
            onPress: () => {
              setQuantumState('measured');
              setTimeout(() => {
                Alert.alert(
                  '🎯 Entangled Deals Found',
                  'Quantum algorithm found 2 perfectly matched deals:\n\n• iPhone 15 Pro: Rajesh ↔ Priya (98.5% match)\n• MacBook Air: Amit ↔ Neha (87.2% match)\n\nThese deals have the highest probability of successful completion.',
                  [
                    {
                      text: 'View Deals',
                      onPress: () => navigation.navigate('EntangledDeals'),
                    },
                    {
                      text: 'Initiate Deal',
                      onPress: () => navigation.navigate('InitiateQuantumDeal'),
                    },
                    {
                      text: 'Cancel',
                      style: 'cancel',
                    },
                  ]
                );
              }, 1500);
            },
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to find entangled deals.');
    }
  };

  const showQuantumSuperposition = async () => {
    await speakText('Quantum superposition: Market exists in multiple states simultaneously until measured. Current superposition: High demand, low supply, price increase.');
  };

  const measureQuantumState = async () => {
    await speakText('Measuring quantum state. Market superposition collapsed to: Price will increase by 10% in the next 7 days with 94.7% confidence.');
  };

  const startQuantumAnimation = () => {
    Animated.loop(
      Animated.sequence([
        Animated.timing(quantumAnimation, {
          toValue: 1,
          duration: 2000,
          useNativeDriver: true,
        }),
        Animated.timing(quantumAnimation, {
          toValue: 0,
          duration: 2000,
          useNativeDriver: true,
        }),
      ])
    ).start();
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

  const QuantumPredictionCard = ({ item }: any) => (
    <View style={[styles.quantumCard, { backgroundColor: theme.colors.surface }]}>
      <View style={styles.quantumHeader}>
        <Text style={[styles.quantumTitle, { color: theme.colors.text }]}>
          {item.product}
        </Text>
        <View style={[styles.confidenceBadge, { backgroundColor: theme.colors.success }]}>
          <Text style={styles.confidenceText}>{item.confidence}%</Text>
        </View>
      </View>
      
      <View style={styles.priceComparison}>
        <Text style={[styles.currentPrice, { color: theme.colors.textSecondary }]}>
          Current: ₹{item.currentPrice.toLocaleString()}
        </Text>
        <Text style={[styles.predictedPrice, { color: theme.colors.primary }]}>
          Quantum: ₹{item.quantumPrediction.toLocaleString()}
        </Text>
      </View>
      
      <Text style={[styles.timeframe, { color: theme.colors.textSecondary }]}>
        ⏰ {item.timeframe}
      </Text>
      
      <View style={styles.quantumFactors}>
        <Text style={[styles.factorsLabel, { color: theme.colors.textSecondary }]}>
          Quantum Factors:
        </Text>
        {item.quantumFactors.map((factor: string, index: number) => (
          <Text key={index} style={[styles.factorText, { color: theme.colors.textSecondary }]}>
            • {factor}
          </Text>
        ))}
      </View>
      
      <View style={styles.superposition}>
        <Text style={[styles.superpositionLabel, { color: theme.colors.warning }]}>
          Superposition States:
        </Text>
        {item.superposition.map((state: string, index: number) => (
          <Text key={index} style={[styles.stateText, { color: theme.colors.warning }]}>
            ⚛️ {state}
          </Text>
        ))}
      </View>
    </View>
  );

  const QuantumOptimizationCard = ({ item }: any) => (
    <View style={[styles.optimizationCard, { backgroundColor: theme.colors.surface }]}>
      <Text style={[styles.optimizationType, { color: theme.colors.text }]}>
        {item.type}
      </Text>
      
      <View style={styles.optimizationComparison}>
        <Text style={[styles.currentValue, { color: theme.colors.textSecondary }]}>
          Current: {item.currentValue}
        </Text>
        <Text style={[styles.optimizedValue, { color: theme.colors.primary }]}>
          Optimized: {item.optimizedValue}
        </Text>
      </View>
      
      <Text style={[styles.quantumBenefit, { color: theme.colors.success }]}>
        {item.quantumBenefit} benefit
      </Text>
      
      <Text style={[styles.optimizationConfidence, { color: theme.colors.textSecondary }]}>
        {item.confidence}% quantum confidence
      </Text>
      
      <View style={styles.optimizationFactors}>
        {item.factors.map((factor: string, index: number) => (
          <Text key={index} style={[styles.factorText, { color: theme.colors.textSecondary }]}>
            • {factor}
          </Text>
        ))}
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
          Quantum Marketplace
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
          🎤 Say: "Analyze market", "Optimize price", "Find entangled deals", or "Quantum prediction"
        </Text>
      </View>

      {/* Quantum State Indicator */}
      <View style={[styles.quantumStateIndicator, { backgroundColor: theme.colors.surface }]}>
        <View style={styles.stateInfo}>
          <Text style={[styles.stateLabel, { color: theme.colors.text }]}>
            Quantum State:
          </Text>
          <Text style={[styles.stateValue, { 
            color: quantumState === 'superposition' ? theme.colors.warning :
                   quantumState === 'entangled' ? theme.colors.primary :
                   theme.colors.success 
          }]}>
            {quantumState.toUpperCase()}
          </Text>
        </View>
        
        <View style={styles.confidenceInfo}>
          <Text style={[styles.confidenceLabel, { color: theme.colors.text }]}>
            Confidence:
          </Text>
          <Text style={[styles.confidenceValue, { color: theme.colors.success }]}>
            {quantumConfidence}%
          </Text>
        </View>
      </View>

      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Quantum Predictions */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🔮 Quantum Predictions
          </Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false}>
            {quantumPredictions.map((prediction) => (
              <QuantumPredictionCard key={prediction.id} item={prediction} />
            ))}
          </ScrollView>
        </View>

        {/* Quantum Optimizations */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            ⚛️ Quantum Optimizations
          </Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false}>
            {quantumOptimizations.map((optimization) => (
              <QuantumOptimizationCard key={optimization.id} item={optimization} />
            ))}
          </ScrollView>
        </View>

        {/* Entangled Deals */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🔗 Entangled Deals
          </Text>
          <View style={styles.entangledDealsContainer}>
            {entangledDeals.map((deal) => (
              <View key={deal.id} style={[styles.entangledDealCard, { backgroundColor: theme.colors.surface }]}>
                <View style={styles.dealHeader}>
                  <Text style={[styles.dealProduct, { color: theme.colors.text }]}>
                    {deal.product}
                  </Text>
                  <View style={[styles.entanglementBadge, { backgroundColor: theme.colors.primary }]}>
                    <Text style={styles.entanglementText}>
                      {deal.quantumState.toUpperCase()}
                    </Text>
                  </View>
                </View>
                
                <Text style={[styles.dealPrice, { color: theme.colors.primary }]}>
                  ₹{deal.price.toLocaleString()}
                </Text>
                
                <View style={styles.dealParties}>
                  <Text style={[styles.partyText, { color: theme.colors.textSecondary }]}>
                    Buyer: {deal.buyer}
                  </Text>
                  <Text style={[styles.partyText, { color: theme.colors.textSecondary }]}>
                    Seller: {deal.seller}
                  </Text>
                </View>
                
                <Text style={[styles.dealConfidence, { color: theme.colors.success }]}>
                  {deal.confidence}% match confidence
                </Text>
                
                <View style={styles.dealFactors}>
                  {deal.factors.map((factor: string, index: number) => (
                    <Text key={index} style={[styles.factorText, { color: theme.colors.textSecondary }]}>
                      • {factor}
                    </Text>
                  ))}
                </View>
              </View>
            ))}
          </View>
        </View>

        {/* Quantum Actions */}
        <View style={styles.quantumActions}>
          <TouchableOpacity
            style={[styles.quantumActionButton, { backgroundColor: theme.colors.primary }]}
            onPress={analyzeQuantumMarket}
          >
            <Ionicons name="analytics" size={24} color="white" />
            <Text style={styles.quantumActionText}>Quantum Analysis</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.quantumActionButton, { backgroundColor: theme.colors.success }]}
            onPress={optimizeQuantumPrice}
          >
            <Ionicons name="trending-up" size={24} color="white" />
            <Text style={styles.quantumActionText}>Optimize Price</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.quantumActionButton, { backgroundColor: theme.colors.warning }]}
            onPress={findEntangledDeals}
          >
            <Ionicons name="link" size={24} color="white" />
            <Text style={styles.quantumActionText}>Find Deals</Text>
          </TouchableOpacity>
        </View>

        {/* Quantum Features Info */}
        <View style={[styles.quantumFeatures, { backgroundColor: theme.colors.surface }]}>
          <Text style={[styles.featuresTitle, { color: theme.colors.text }]}>
            🚀 Quantum Features
          </Text>
          <View style={styles.featuresList}>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Quantum superposition market analysis
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Entangled deal discovery with perfect matches
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Quantum price optimization algorithms
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Multi-state market predictions with confidence scores
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Quantum measurement for market state collapse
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
  quantumStateIndicator: {
    margin: 20,
    padding: 15,
    borderRadius: 10,
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  stateInfo: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  stateLabel: {
    fontSize: 14,
    marginRight: 8,
  },
  stateValue: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  confidenceInfo: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  confidenceLabel: {
    fontSize: 14,
    marginRight: 8,
  },
  confidenceValue: {
    fontSize: 16,
    fontWeight: 'bold',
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
  quantumCard: {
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
  quantumHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  quantumTitle: {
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
  priceComparison: {
    marginBottom: 8,
  },
  currentPrice: {
    fontSize: 14,
  },
  predictedPrice: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  timeframe: {
    fontSize: 12,
    marginBottom: 10,
  },
  quantumFactors: {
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
  superposition: {
    marginBottom: 10,
  },
  superpositionLabel: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  stateText: {
    fontSize: 10,
    lineHeight: 14,
  },
  optimizationCard: {
    width: 200,
    marginRight: 15,
    padding: 15,
    borderRadius: 15,
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  optimizationType: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 10,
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
  quantumBenefit: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 5,
  },
  optimizationConfidence: {
    fontSize: 12,
    marginBottom: 10,
  },
  optimizationFactors: {
    gap: 4,
  },
  entangledDealsContainer: {
    paddingHorizontal: 20,
  },
  entangledDealCard: {
    marginBottom: 15,
    padding: 15,
    borderRadius: 15,
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  dealHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  dealProduct: {
    fontSize: 16,
    fontWeight: 'bold',
    flex: 1,
  },
  entanglementBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  entanglementText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  dealPrice: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  dealParties: {
    marginBottom: 8,
  },
  partyText: {
    fontSize: 12,
    marginBottom: 2,
  },
  dealConfidence: {
    fontSize: 14,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  dealFactors: {
    gap: 4,
  },
  quantumActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 20,
    backgroundColor: 'white',
  },
  quantumActionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 15,
    paddingVertical: 10,
    borderRadius: 20,
    minWidth: 100,
  },
  quantumActionText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  quantumFeatures: {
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

export default QuantumMarketplaceScreen; 
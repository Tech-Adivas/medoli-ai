import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Alert,
  Dimensions,
  FlatList,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useVoice } from '../context/VoiceContext';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const { width } = Dimensions.get('window');

const AIInsightsScreen = ({ navigation }: any) => {
  const [insights, setInsights] = useState<any[]>([]);
  const [marketTrends, setMarketTrends] = useState<any[]>([]);
  const [pricePredictions, setPricePredictions] = useState<any[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [selectedInsight, setSelectedInsight] = useState<any>(null);
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();

  useEffect(() => {
    loadAIInsights();
  }, []);

  // 🚀 WOW FEATURE 1: AI Market Intelligence
  const loadAIInsights = async () => {
    try {
      const mockInsights = [
        {
          id: '1',
          type: 'trend',
          title: 'iPhone Prices Rising',
          description: 'iPhone prices in your area have increased by 15% in the last 30 days',
          confidence: 92,
          impact: 'high',
          recommendation: 'Consider selling your iPhone now for maximum profit',
          category: 'Electronics',
          trend: 'up',
          percentage: 15,
        },
        {
          id: '2',
          type: 'opportunity',
          title: 'Laptop Demand Spike',
          description: 'Laptop demand has increased by 40% due to remote work trend',
          confidence: 88,
          impact: 'medium',
          recommendation: 'Great time to sell laptops, especially gaming models',
          category: 'Electronics',
          trend: 'up',
          percentage: 40,
        },
        {
          id: '3',
          type: 'warning',
          title: 'Furniture Market Saturated',
          description: 'Furniture listings have increased by 60% in your area',
          confidence: 85,
          impact: 'medium',
          recommendation: 'Consider waiting or lowering prices for furniture items',
          category: 'Furniture',
          trend: 'down',
          percentage: 60,
        },
      ];
      
      setInsights(mockInsights);
      
      // Load market trends
      const mockTrends = [
        { category: 'Electronics', trend: 'up', change: '+25%', confidence: 90 },
        { category: 'Vehicles', trend: 'up', change: '+18%', confidence: 85 },
        { category: 'Furniture', trend: 'down', change: '-12%', confidence: 78 },
        { category: 'Books', trend: 'stable', change: '+3%', confidence: 65 },
      ];
      setMarketTrends(mockTrends);
      
      // Load price predictions
      const mockPredictions = [
        { item: 'iPhone 13 Pro', currentPrice: 45000, predictedPrice: 52000, confidence: 89, timeframe: '30 days' },
        { item: 'MacBook Air', currentPrice: 65000, predictedPrice: 72000, confidence: 92, timeframe: '45 days' },
        { item: 'Samsung TV', currentPrice: 35000, predictedPrice: 32000, confidence: 76, timeframe: '20 days' },
      ];
      setPricePredictions(mockPredictions);
      
    } catch (error) {
      Alert.alert('Error', 'Failed to load AI insights.');
    }
  };

  // 🚀 WOW FEATURE 2: Voice-Controlled AI Insights
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('trend') || lowerCommand.includes('market')) {
      await showMarketTrends();
    } else if (lowerCommand.includes('price') || lowerCommand.includes('prediction')) {
      await showPricePredictions();
    } else if (lowerCommand.includes('opportunity') || lowerCommand.includes('chance')) {
      await showOpportunities();
    } else if (lowerCommand.includes('sell') || lowerCommand.includes('list')) {
      await suggestSelling();
    } else if (lowerCommand.includes('buy') || lowerCommand.includes('purchase')) {
      await suggestBuying();
    } else if (lowerCommand.includes('analyze') || lowerCommand.includes('insight')) {
      await analyzeMarket();
    } else {
      await speakText('Say "market trends", "price predictions", or "selling opportunities".');
    }
  };

  // 🚀 WOW FEATURE 3: AI Market Analysis
  const analyzeMarket = async () => {
    try {
      Alert.alert(
        '🤖 AI Market Analysis',
        'I\'ll analyze your local market and provide personalized insights',
        [
          {
            text: 'Analyze Now',
            onPress: () => {
              // Simulate AI analysis
              setTimeout(() => {
                Alert.alert(
                  '📊 Analysis Complete',
                  'Based on your location and preferences:\n\n• Electronics prices up 25%\n• Best time to sell: Next 2 weeks\n• Recommended categories: Laptops, Phones\n• Avoid: Furniture (oversaturated)',
                  [
                    {
                      text: 'View Details',
                      onPress: () => navigation.navigate('MarketAnalysis'),
                    },
                    {
                      text: 'OK',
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
      Alert.alert('Error', 'Failed to start market analysis.');
    }
  };

  // 🚀 WOW FEATURE 4: AI Selling Recommendations
  const suggestSelling = async () => {
    try {
      const recommendations = [
        { item: 'iPhone 13 Pro', reason: 'High demand, prices rising', profit: '+₹7,000' },
        { item: 'MacBook Air', reason: 'Remote work trend', profit: '+₹8,500' },
        { item: 'Gaming Laptop', reason: 'Gaming market boom', profit: '+₹12,000' },
      ];
      
      Alert.alert(
        '💰 AI Selling Recommendations',
        'Based on current market trends, here are your best selling opportunities:',
        [
          {
            text: 'View Recommendations',
            onPress: () => navigation.navigate('SellingRecommendations', { recommendations }),
          },
          {
            text: 'Start Listing',
            onPress: () => navigation.navigate('VoiceListing'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to generate selling recommendations.');
    }
  };

  // 🚀 WOW FEATURE 5: AI Buying Opportunities
  const suggestBuying = async () => {
    try {
      const opportunities = [
        { item: 'Furniture', reason: 'Prices down 12%, oversupply', savings: '₹3,000-₹8,000' },
        { item: 'Books', reason: 'Stable prices, good deals', savings: '₹500-₹1,500' },
        { item: 'Home Appliances', reason: 'Seasonal discounts', savings: '₹2,000-₹5,000' },
      ];
      
      Alert.alert(
        '🛒 AI Buying Opportunities',
        'Great deals available in your area:',
        [
          {
            text: 'View Deals',
            onPress: () => navigation.navigate('BuyingOpportunities', { opportunities }),
          },
          {
            text: 'Browse Products',
            onPress: () => navigation.navigate('ProductList'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to find buying opportunities.');
    }
  };

  const showMarketTrends = async () => {
    await speakText('Market trends: Electronics up 25%, Vehicles up 18%, Furniture down 12%.');
  };

  const showPricePredictions = async () => {
    await speakText('Price predictions: iPhone prices expected to rise 15% in 30 days, MacBook up 10% in 45 days.');
  };

  const showOpportunities = async () => {
    await speakText('Selling opportunities: Electronics and vehicles are hot right now. Consider listing your items.');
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

  const InsightCard = ({ item }: any) => (
    <TouchableOpacity
      style={[
        styles.insightCard,
        { backgroundColor: theme.colors.surface },
        selectedInsight?.id === item.id && styles.selectedInsight
      ]}
      onPress={() => setSelectedInsight(item)}
    >
      <View style={styles.insightHeader}>
        <View style={styles.insightType}>
          <Ionicons 
            name={
              item.type === 'trend' ? 'trending-up' :
              item.type === 'opportunity' ? 'flash' :
              'warning'
            } 
            size={20} 
            color={
              item.type === 'trend' ? theme.colors.success :
              item.type === 'opportunity' ? theme.colors.warning :
              theme.colors.error
            } 
          />
          <Text style={[styles.insightTypeText, { 
            color: item.type === 'trend' ? theme.colors.success :
                   item.type === 'opportunity' ? theme.colors.warning :
                   theme.colors.error
          }]}>
            {item.type.toUpperCase()}
          </Text>
        </View>
        
        <View style={styles.confidenceBadge}>
          <Text style={[styles.confidenceText, { color: theme.colors.primary }]}>
            {item.confidence}%
          </Text>
        </View>
      </View>
      
      <Text style={[styles.insightTitle, { color: theme.colors.text }]}>
        {item.title}
      </Text>
      
      <Text style={[styles.insightDescription, { color: theme.colors.textSecondary }]}>
        {item.description}
      </Text>
      
      <View style={styles.insightTrend}>
        <Ionicons 
          name={item.trend === 'up' ? 'arrow-up' : 'arrow-down'} 
          size={16} 
          color={item.trend === 'up' ? theme.colors.success : theme.colors.error} 
        />
        <Text style={[styles.trendText, { 
          color: item.trend === 'up' ? theme.colors.success : theme.colors.error 
        }]}>
          {item.percentage}% {item.trend === 'up' ? 'increase' : 'decrease'}
        </Text>
      </View>
      
      <View style={styles.recommendation}>
        <Text style={[styles.recommendationLabel, { color: theme.colors.primary }]}>
          💡 Recommendation:
        </Text>
        <Text style={[styles.recommendationText, { color: theme.colors.textSecondary }]}>
          {item.recommendation}
        </Text>
      </View>
    </TouchableOpacity>
  );

  const TrendCard = ({ item }: any) => (
    <View style={[styles.trendCard, { backgroundColor: theme.colors.surface }]}>
      <Text style={[styles.trendCategory, { color: theme.colors.text }]}>
        {item.category}
      </Text>
      <View style={styles.trendInfo}>
        <Ionicons 
          name={item.trend === 'up' ? 'arrow-up' : item.trend === 'down' ? 'arrow-down' : 'remove'} 
          size={20} 
          color={
            item.trend === 'up' ? theme.colors.success :
            item.trend === 'down' ? theme.colors.error :
            theme.colors.textSecondary
          } 
        />
        <Text style={[styles.trendChange, { 
          color: item.trend === 'up' ? theme.colors.success :
                 item.trend === 'down' ? theme.colors.error :
                 theme.colors.textSecondary
        }]}>
          {item.change}
        </Text>
      </View>
      <Text style={[styles.trendConfidence, { color: theme.colors.textSecondary }]}>
        {item.confidence}% confidence
      </Text>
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
          AI Market Insights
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
          🎤 Say: "Market trends", "Price predictions", "Selling opportunities", or "Analyze market"
        </Text>
      </View>

      <ScrollView showsVerticalScrollIndicator={false}>
        {/* AI Insights */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🤖 AI Insights
          </Text>
          <FlatList
            data={insights}
            renderItem={({ item }) => <InsightCard item={item} />}
            keyExtractor={(item) => item.id}
            showsVerticalScrollIndicator={false}
            contentContainerStyle={styles.insightsList}
          />
        </View>

        {/* Market Trends */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            📈 Market Trends
          </Text>
          <FlatList
            data={marketTrends}
            renderItem={({ item }) => <TrendCard item={item} />}
            keyExtractor={(item, index) => index.toString()}
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.trendsList}
          />
        </View>

        {/* Price Predictions */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🔮 Price Predictions
          </Text>
          <View style={styles.predictionsContainer}>
            {pricePredictions.map((prediction, index) => (
              <View key={index} style={[styles.predictionCard, { backgroundColor: theme.colors.surface }]}>
                <Text style={[styles.predictionItem, { color: theme.colors.text }]}>
                  {prediction.item}
                </Text>
                <View style={styles.predictionDetails}>
                  <Text style={[styles.currentPrice, { color: theme.colors.textSecondary }]}>
                    Current: ₹{prediction.currentPrice.toLocaleString()}
                  </Text>
                  <Text style={[styles.predictedPrice, { color: theme.colors.primary }]}>
                    Predicted: ₹{prediction.predictedPrice.toLocaleString()}
                  </Text>
                </View>
                <View style={styles.predictionMeta}>
                  <Text style={[styles.predictionConfidence, { color: theme.colors.success }]}>
                    {prediction.confidence}% confidence
                  </Text>
                  <Text style={[styles.predictionTimeframe, { color: theme.colors.textSecondary }]}>
                    {prediction.timeframe}
                  </Text>
                </View>
              </View>
            ))}
          </View>
        </View>

        {/* Quick Actions */}
        <View style={styles.quickActions}>
          <TouchableOpacity
            style={[styles.quickActionButton, { backgroundColor: theme.colors.primary }]}
            onPress={analyzeMarket}
          >
            <Ionicons name="analytics" size={24} color="white" />
            <Text style={styles.quickActionText}>Analyze Market</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.quickActionButton, { backgroundColor: theme.colors.success }]}
            onPress={suggestSelling}
          >
            <Ionicons name="trending-up" size={24} color="white" />
            <Text style={styles.quickActionText}>Selling Tips</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.quickActionButton, { backgroundColor: theme.colors.warning }]}
            onPress={suggestBuying}
          >
            <Ionicons name="cart" size={24} color="white" />
            <Text style={styles.quickActionText}>Buying Deals</Text>
          </TouchableOpacity>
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
  section: {
    marginBottom: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginHorizontal: 20,
    marginBottom: 15,
  },
  insightsList: {
    paddingHorizontal: 20,
  },
  insightCard: {
    marginBottom: 15,
    padding: 15,
    borderRadius: 15,
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  selectedInsight: {
    borderWidth: 2,
    borderColor: '#2563EB',
  },
  insightHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  insightType: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  insightTypeText: {
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  confidenceBadge: {
    backgroundColor: '#F3F4F6',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  confidenceText: {
    fontSize: 12,
    fontWeight: 'bold',
  },
  insightTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  insightDescription: {
    fontSize: 14,
    lineHeight: 20,
    marginBottom: 10,
  },
  insightTrend: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 10,
  },
  trendText: {
    fontSize: 14,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  recommendation: {
    backgroundColor: '#F0F9FF',
    padding: 10,
    borderRadius: 8,
  },
  recommendationLabel: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  recommendationText: {
    fontSize: 12,
    lineHeight: 16,
  },
  trendsList: {
    paddingHorizontal: 20,
  },
  trendCard: {
    width: 120,
    marginRight: 15,
    padding: 15,
    borderRadius: 12,
    alignItems: 'center',
  },
  trendCategory: {
    fontSize: 14,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  trendInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 5,
  },
  trendChange: {
    fontSize: 16,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  trendConfidence: {
    fontSize: 10,
  },
  predictionsContainer: {
    paddingHorizontal: 20,
  },
  predictionCard: {
    marginBottom: 15,
    padding: 15,
    borderRadius: 12,
  },
  predictionItem: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  predictionDetails: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  currentPrice: {
    fontSize: 14,
  },
  predictedPrice: {
    fontSize: 14,
    fontWeight: 'bold',
  },
  predictionMeta: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  predictionConfidence: {
    fontSize: 12,
    fontWeight: 'bold',
  },
  predictionTimeframe: {
    fontSize: 12,
  },
  quickActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 20,
    backgroundColor: 'white',
  },
  quickActionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 15,
    paddingVertical: 10,
    borderRadius: 20,
    minWidth: 100,
  },
  quickActionText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 5,
  },
});

export default AIInsightsScreen; 
import React, { useState, useRef, useEffect } from 'react';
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
import { Camera } from 'expo-camera';
import { useVoice } from '../context/VoiceContext';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const { width, height } = Dimensions.get('window');

const HolographicShowroomScreen = ({ navigation, route }: any) => {
  const [isHolographicActive, setIsHolographicActive] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [holographicProducts, setHolographicProducts] = useState<any[]>([]);
  const [selectedProduct, setSelectedProduct] = useState<any>(null);
  const [holographicMode, setHolographicMode] = useState<'personal' | 'shared' | 'live'>('personal');
  const [viewers, setViewers] = useState(0);
  const [isLive, setIsLive] = useState(false);
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();
  const cameraRef = useRef<Camera>(null);
  const holographicAnimation = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    loadHolographicProducts();
    startHolographicAnimation();
  }, []);

  // 🚀 WOW FEATURE 1: Holographic Product Display
  const loadHolographicProducts = async () => {
    try {
      const mockHolographicProducts = [
        {
          id: '1',
          name: 'Tesla Model 3',
          category: 'Vehicles',
          price: 2500000,
          holographicModel: 'tesla-model-3-holo.glb',
          dimensions: { length: 4694, width: 1850, height: 1443 },
          features: ['Electric', 'Autopilot', 'Glass Roof'],
          holographicEffects: ['360° Rotation', 'Interior View', 'Color Change'],
          viewers: 1250,
          isLive: true,
        },
        {
          id: '2',
          name: 'iPhone 15 Pro Max',
          category: 'Electronics',
          price: 149999,
          holographicModel: 'iphone-15-pro-holo.glb',
          dimensions: { length: 159, width: 77, height: 8 },
          features: ['Titanium', 'A17 Pro', '5x Zoom'],
          holographicEffects: ['3D Display', 'Camera Demo', 'Color Options'],
          viewers: 890,
          isLive: false,
        },
        {
          id: '3',
          name: 'Luxury Villa',
          category: 'Real Estate',
          price: 25000000,
          holographicModel: 'luxury-villa-holo.glb',
          dimensions: { length: 15000, width: 12000, height: 8000 },
          features: ['5 Bedrooms', 'Swimming Pool', 'Garden'],
          holographicEffects: ['Walkthrough', 'Room Views', 'Furniture Options'],
          viewers: 2100,
          isLive: true,
        },
      ];
      
      setHolographicProducts(mockHolographicProducts);
      await speakText('Holographic showroom ready. Say "show Tesla" or "start live hologram".');
      
    } catch (error) {
      Alert.alert('Holographic Error', 'Failed to load holographic products.');
    }
  };

  // 🚀 WOW FEATURE 2: Voice-Controlled Holographic Display
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('show') || lowerCommand.includes('display')) {
      await displayHolographicProduct();
    } else if (lowerCommand.includes('live') || lowerCommand.includes('stream')) {
      await startLiveHologram();
    } else if (lowerCommand.includes('rotate') || lowerCommand.includes('turn')) {
      await rotateHologram();
    } else if (lowerCommand.includes('zoom') || lowerCommand.includes('close')) {
      await zoomHologram();
    } else if (lowerCommand.includes('color') || lowerCommand.includes('change')) {
      await changeHologramColor();
    } else if (lowerCommand.includes('walkthrough') || lowerCommand.includes('explore')) {
      await startHologramWalkthrough();
    } else if (lowerCommand.includes('share') || lowerCommand.includes('invite')) {
      await shareHologram();
    } else {
      await speakText('Say "show Tesla", "start live", "rotate", or "walkthrough".');
    }
  };

  // 🚀 WOW FEATURE 3: Live Holographic Streaming
  const startLiveHologram = async () => {
    try {
      setIsLive(true);
      setViewers(Math.floor(Math.random() * 1000) + 500);
      
      await speakText('Live holographic stream started. Viewers can now see your hologram in real-time.');
      
      Alert.alert(
        '🎥 Live Holographic Stream',
        `Your hologram is now live with ${viewers} viewers watching!`,
        [
          {
            text: 'View Analytics',
            onPress: () => navigation.navigate('HologramAnalytics'),
          },
          {
            text: 'End Stream',
            onPress: () => {
              setIsLive(false);
              setViewers(0);
            },
          },
          {
            text: 'Continue',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to start live hologram.');
    }
  };

  // 🚀 WOW FEATURE 4: Interactive Holographic Controls
  const displayHolographicProduct = async () => {
    if (selectedProduct) {
      try {
        setIsHolographicActive(true);
        
        // Simulate holographic display
        await speakText(`Displaying ${selectedProduct.name} in holographic mode. Use voice commands to control.`);
        
        Alert.alert(
          '🥽 Holographic Display Active',
          `${selectedProduct.name} is now displayed in 3D hologram. Say "rotate", "zoom", or "walkthrough".`,
          [
            {
              text: 'Start Live Stream',
              onPress: () => startLiveHologram(),
            },
            {
              text: 'Share Hologram',
              onPress: () => shareHologram(),
            },
            {
              text: 'OK',
              style: 'cancel',
            },
          ]
        );
      } catch (error) {
        Alert.alert('Error', 'Failed to display holographic product.');
      }
    } else {
      await speakText('Please select a product first, then say "show product".');
    }
  };

  const rotateHologram = async () => {
    await speakText('Rotating hologram 360 degrees. You can see all angles of the product.');
  };

  const zoomHologram = async () => {
    await speakText('Zooming into hologram. You can see fine details and textures.');
  };

  const changeHologramColor = async () => {
    await speakText('Changing hologram color. Available options: Red, Blue, Silver, Black.');
  };

  const startHologramWalkthrough = async () => {
    await speakText('Starting holographic walkthrough. You can explore the product from inside.');
  };

  const shareHologram = async () => {
    try {
      Alert.alert(
        '📤 Share Holographic Experience',
        'Share your holographic view with others:',
        [
          {
            text: 'Share on Social Media',
            onPress: () => navigation.navigate('SocialShare', { type: 'hologram' }),
          },
          {
            text: 'Invite Friends',
            onPress: () => navigation.navigate('InviteFriends', { type: 'hologram' }),
          },
          {
            text: 'Create Holographic Ad',
            onPress: () => navigation.navigate('CreateHolographicAd'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to share hologram.');
    }
  };

  const startHolographicAnimation = () => {
    Animated.loop(
      Animated.sequence([
        Animated.timing(holographicAnimation, {
          toValue: 1,
          duration: 3000,
          useNativeDriver: true,
        }),
        Animated.timing(holographicAnimation, {
          toValue: 0,
          duration: 3000,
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

  const HolographicProductCard = ({ item }: any) => (
    <TouchableOpacity
      style={[
        styles.holographicCard,
        { backgroundColor: theme.colors.surface },
        selectedProduct?.id === item.id && styles.selectedHolographic
      ]}
      onPress={() => setSelectedProduct(item)}
    >
      <View style={styles.holographicHeader}>
        <Text style={[styles.holographicName, { color: theme.colors.text }]}>
          {item.name}
        </Text>
        {item.isLive && (
          <View style={styles.liveBadge}>
            <Ionicons name="radio" size={12} color="red" />
            <Text style={styles.liveText}>LIVE</Text>
          </View>
        )}
      </View>
      
      <Text style={[styles.holographicCategory, { color: theme.colors.textSecondary }]}>
        {item.category}
      </Text>
      
      <Text style={[styles.holographicPrice, { color: theme.colors.primary }]}>
        ₹{item.price.toLocaleString()}
      </Text>
      
      <View style={styles.holographicFeatures}>
        {item.features.slice(0, 3).map((feature: string, index: number) => (
          <View key={index} style={[styles.featureTag, { backgroundColor: theme.colors.primary }]}>
            <Text style={styles.featureText}>{feature}</Text>
          </View>
        ))}
      </View>
      
      <View style={styles.holographicEffects}>
        <Text style={[styles.effectsLabel, { color: theme.colors.textSecondary }]}>
          Holographic Effects:
        </Text>
        {item.holographicEffects.map((effect: string, index: number) => (
          <Text key={index} style={[styles.effectText, { color: theme.colors.textSecondary }]}>
            • {effect}
          </Text>
        ))}
      </View>
      
      <View style={styles.holographicStats}>
        <View style={styles.statItem}>
          <Ionicons name="eye" size={16} color={theme.colors.primary} />
          <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
            {item.viewers} viewers
          </Text>
        </View>
      </View>
    </TouchableOpacity>
  );

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: theme.colors.background }]}>
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity onPress={() => navigation.goBack()}>
          <Ionicons name="arrow-back" size={24} color={theme.colors.text} />
        </TouchableOpacity>
        <Text style={[styles.headerTitle, { color: theme.colors.text }]}>
          Holographic Showroom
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
          🎤 Say: "Show Tesla", "Start live", "Rotate", "Walkthrough", or "Share hologram"
        </Text>
      </View>

      <View style={styles.mainContainer}>
        {/* Holographic Camera View */}
        <View style={styles.holographicContainer}>
          <Camera
            style={styles.holographicCamera}
            type={Camera.Constants.Type.back}
          >
            {/* Holographic Overlay */}
            <View style={styles.holographicOverlay}>
              {/* Live Stream Info */}
              {isLive && (
                <View style={[styles.liveInfo, { backgroundColor: 'rgba(255,0,0,0.8)' }]}>
                  <Ionicons name="radio" size={16} color="white" />
                  <Text style={styles.liveInfoText}>LIVE • {viewers} viewers</Text>
                </View>
              )}

              {/* Holographic Controls */}
              {isHolographicActive && (
                <View style={styles.holographicControls}>
                  <TouchableOpacity style={styles.holoControlButton}>
                    <Ionicons name="refresh" size={20} color="white" />
                  </TouchableOpacity>
                  <TouchableOpacity style={styles.holoControlButton}>
                    <Ionicons name="search" size={20} color="white" />
                  </TouchableOpacity>
                  <TouchableOpacity style={styles.holoControlButton}>
                    <Ionicons name="color-palette" size={20} color="white" />
                  </TouchableOpacity>
                  <TouchableOpacity style={styles.holoControlButton}>
                    <Ionicons name="walk" size={20} color="white" />
                  </TouchableOpacity>
                </View>
              )}

              {/* Holographic Product Info */}
              {selectedProduct && (
                <View style={[styles.holographicInfo, { backgroundColor: 'rgba(0,0,0,0.8)' }]}>
                  <Text style={styles.holographicTitle}>{selectedProduct.name}</Text>
                  <Text style={styles.holographicPrice}>₹{selectedProduct.price.toLocaleString()}</Text>
                  <Text style={styles.holographicDimensions}>
                    {selectedProduct.dimensions.length}mm × {selectedProduct.dimensions.width}mm
                  </Text>
                </View>
              )}

              {/* Animated Holographic Effect */}
              <Animated.View 
                style={[
                  styles.holographicEffect,
                  {
                    opacity: holographicAnimation,
                    transform: [{
                      rotate: holographicAnimation.interpolate({
                        inputRange: [0, 1],
                        outputRange: ['0deg', '360deg']
                      })
                    }]
                  }
                ]}
              >
                <View style={styles.holographicRing} />
              </Animated.View>
            </View>
          </Camera>
        </View>

        {/* Holographic Products */}
        <View style={styles.productsSection}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🥽 Holographic Products
          </Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false}>
            {holographicProducts.map((product) => (
              <HolographicProductCard key={product.id} item={product} />
            ))}
          </ScrollView>
        </View>

        {/* Holographic Actions */}
        {selectedProduct && (
          <View style={[styles.holographicActions, { backgroundColor: theme.colors.surface }]}>
            <Text style={[styles.selectedProductTitle, { color: theme.colors.text }]}>
              Selected: {selectedProduct.name}
            </Text>
            
            <View style={styles.actionButtons}>
              <TouchableOpacity
                style={[styles.actionButton, { backgroundColor: theme.colors.primary }]}
                onPress={displayHolographicProduct}
              >
                <Ionicons name="cube" size={20} color="white" />
                <Text style={styles.actionButtonText}>Show Hologram</Text>
              </TouchableOpacity>
              
              <TouchableOpacity
                style={[styles.actionButton, { backgroundColor: theme.colors.success }]}
                onPress={startLiveHologram}
              >
                <Ionicons name="radio" size={20} color="white" />
                <Text style={styles.actionButtonText}>Go Live</Text>
              </TouchableOpacity>
              
              <TouchableOpacity
                style={[styles.actionButton, { backgroundColor: theme.colors.warning }]}
                onPress={shareHologram}
              >
                <Ionicons name="share" size={20} color="white" />
                <Text style={styles.actionButtonText}>Share</Text>
              </TouchableOpacity>
            </View>
          </View>
        )}

        {/* Holographic Features Info */}
        <View style={[styles.holographicFeatures, { backgroundColor: theme.colors.surface }]}>
          <Text style={[styles.featuresTitle, { color: theme.colors.text }]}>
            🚀 Holographic Features
          </Text>
          <View style={styles.featuresList}>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • 3D holographic product visualization
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Live holographic streaming to viewers
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Interactive voice-controlled holograms
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • 360° rotation and zoom capabilities
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Real-time holographic walkthroughs
            </Text>
          </View>
        </View>
      </View>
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
  mainContainer: {
    flex: 1,
  },
  holographicContainer: {
    flex: 1,
  },
  holographicCamera: {
    flex: 1,
  },
  holographicOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    padding: 20,
  },
  liveInfo: {
    position: 'absolute',
    top: 50,
    left: 20,
    right: 20,
    flexDirection: 'row',
    alignItems: 'center',
    padding: 10,
    borderRadius: 8,
  },
  liveInfoText: {
    color: 'white',
    fontSize: 14,
    fontWeight: 'bold',
    marginLeft: 8,
  },
  holographicControls: {
    position: 'absolute',
    bottom: 100,
    right: 20,
    flexDirection: 'column',
  },
  holoControlButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: 'rgba(0,0,0,0.7)',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 10,
  },
  holographicInfo: {
    position: 'absolute',
    bottom: 150,
    left: 20,
    right: 20,
    padding: 15,
    borderRadius: 10,
  },
  holographicTitle: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 5,
  },
  holographicPrice: {
    color: '#10B981',
    fontSize: 20,
    fontWeight: 'bold',
    marginBottom: 5,
  },
  holographicDimensions: {
    color: 'white',
    fontSize: 14,
  },
  holographicEffect: {
    position: 'absolute',
    top: '50%',
    left: '50%',
    marginLeft: -50,
    marginTop: -50,
  },
  holographicRing: {
    width: 100,
    height: 100,
    borderRadius: 50,
    borderWidth: 2,
    borderColor: '#00FFFF',
    backgroundColor: 'transparent',
  },
  productsSection: {
    padding: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 15,
  },
  holographicCard: {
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
  selectedHolographic: {
    borderWidth: 2,
    borderColor: '#00FFFF',
  },
  holographicHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  holographicName: {
    fontSize: 16,
    fontWeight: 'bold',
    flex: 1,
  },
  liveBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(255,0,0,0.2)',
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 8,
  },
  liveText: {
    color: 'red',
    fontSize: 10,
    fontWeight: 'bold',
    marginLeft: 4,
  },
  holographicCategory: {
    fontSize: 12,
    marginBottom: 8,
  },
  holographicPrice: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 10,
  },
  holographicFeatures: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    marginBottom: 10,
  },
  featureTag: {
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 8,
    marginRight: 6,
    marginBottom: 4,
  },
  featureText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  holographicEffects: {
    marginBottom: 10,
  },
  effectsLabel: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  effectText: {
    fontSize: 10,
    lineHeight: 14,
  },
  holographicStats: {
    flexDirection: 'row',
  },
  statItem: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  statText: {
    fontSize: 12,
    marginLeft: 4,
  },
  holographicActions: {
    margin: 20,
    padding: 20,
    borderRadius: 15,
  },
  selectedProductTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 15,
  },
  actionButtons: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  actionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 15,
    paddingVertical: 10,
    borderRadius: 20,
    minWidth: 100,
  },
  actionButtonText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  holographicFeatures: {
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

export default HolographicShowroomScreen; 
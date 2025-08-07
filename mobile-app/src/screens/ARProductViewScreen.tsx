import React, { useState, useRef, useEffect } from 'react';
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
import { Camera } from 'expo-camera';
import * as AR from 'expo-ar';
import { useVoice } from '../context/VoiceContext';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const { width, height } = Dimensions.get('window');

const ARProductViewScreen = ({ navigation, route }: any) => {
  const [isARActive, setIsARActive] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [productModel, setProductModel] = useState<any>(null);
  const [arPlacement, setArPlacement] = useState<any>(null);
  const [measurements, setMeasurements] = useState<any>(null);
  const [isMeasuring, setIsMeasuring] = useState(false);
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();
  const arSessionRef = useRef<AR.ARSession>(null);

  const productId = route.params?.productId;

  useEffect(() => {
    loadProductForAR();
  }, [productId]);

  // 🚀 WOW FEATURE 1: AR Product Visualization
  const loadProductForAR = async () => {
    try {
      // Simulate loading 3D model
      const mockProduct = {
        id: productId,
        title: 'Samsung 55" Smart TV',
        price: 35000,
        dimensions: { width: 123, height: 70, depth: 5 },
        modelUrl: 'https://example.com/tv-3d-model.glb',
        arPlacement: 'wall',
        category: 'Electronics',
      };
      
      setProductModel(mockProduct);
      await speakText(`AR mode ready for ${mockProduct.title}. Say "place" to position it.`);
      
    } catch (error) {
      Alert.alert('AR Error', 'Failed to load product for AR viewing.');
    }
  };

  // 🚀 WOW FEATURE 2: Voice-Controlled AR Placement
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('place') || lowerCommand.includes('put')) {
      await placeProductInAR();
    } else if (lowerCommand.includes('measure') || lowerCommand.includes('size')) {
      await startMeasuring();
    } else if (lowerCommand.includes('move') || lowerCommand.includes('adjust')) {
      await adjustProductPosition();
    } else if (lowerCommand.includes('buy') || lowerCommand.includes('purchase')) {
      await purchaseInAR();
    } else if (lowerCommand.includes('compare') || lowerCommand.includes('similar')) {
      await showSimilarProducts();
    } else {
      await speakText('Say "place" to position, "measure" for size, or "buy" to purchase.');
    }
  };

  // 🚀 WOW FEATURE 3: AR Product Placement
  const placeProductInAR = async () => {
    try {
      setIsARActive(true);
      
      // Simulate AR placement
      const placement = {
        position: { x: 0, y: 0, z: -2 },
        rotation: { x: 0, y: 0, z: 0 },
        scale: { x: 1, y: 1, z: 1 },
      };
      
      setArPlacement(placement);
      await speakText(`${productModel.title} placed in your room. You can now see how it looks.`);
      
    } catch (error) {
      Alert.alert('AR Error', 'Failed to place product in AR.');
    }
  };

  // 🚀 WOW FEATURE 4: AR Measurement Tool
  const startMeasuring = async () => {
    try {
      setIsMeasuring(true);
      
      // Simulate measurement
      const mockMeasurements = {
        width: productModel.dimensions.width,
        height: productModel.dimensions.height,
        depth: productModel.dimensions.depth,
        area: productModel.dimensions.width * productModel.dimensions.height,
        fitsInSpace: true,
      };
      
      setMeasurements(mockMeasurements);
      await speakText(`Product dimensions: ${mockMeasurements.width}cm wide, ${mockMeasurements.height}cm tall. It fits in your space.`);
      
    } catch (error) {
      Alert.alert('Measurement Error', 'Failed to measure product.');
    } finally {
      setIsMeasuring(false);
    }
  };

  // 🚀 WOW FEATURE 5: AR Purchase Experience
  const purchaseInAR = async () => {
    try {
      Alert.alert(
        '🎉 AR Purchase Experience',
        `You're buying ${productModel.title} for ₹${productModel.price.toLocaleString()}. The product is now placed in your room!`,
        [
          {
            text: 'Complete Purchase',
            onPress: () => {
              navigation.navigate('Payment', { 
                productId: productId,
                arPurchase: true,
                placement: arPlacement 
              });
            },
          },
          {
            text: 'Continue Viewing',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Purchase Error', 'Failed to initiate AR purchase.');
    }
  };

  // 🚀 WOW FEATURE 6: AR Product Comparison
  const showSimilarProducts = async () => {
    try {
      const similarProducts = [
        { id: '2', title: 'LG 50" Smart TV', price: 32000, dimensions: { width: 112, height: 64, depth: 4 } },
        { id: '3', title: 'Sony 55" 4K TV', price: 45000, dimensions: { width: 123, height: 70, depth: 5 } },
      ];
      
      Alert.alert(
        'Similar Products in AR',
        'Would you like to compare with similar products in your room?',
        [
          {
            text: 'Compare Now',
            onPress: () => navigation.navigate('ARComparison', { products: similarProducts }),
          },
          {
            text: 'Later',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Comparison Error', 'Failed to load similar products.');
    }
  };

  const adjustProductPosition = async () => {
    await speakText('Use hand gestures to move the product. Pinch to resize, drag to move.');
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

  const ARControlButton = ({ 
    icon, 
    title, 
    onPress, 
    color = theme.colors.primary,
    disabled = false 
  }: any) => (
    <TouchableOpacity
      style={[
        styles.arControlButton,
        { backgroundColor: disabled ? theme.colors.disabled : color }
      ]}
      onPress={onPress}
      disabled={disabled}
    >
      <Ionicons name={icon} size={24} color="white" />
      <Text style={styles.arControlText}>{title}</Text>
    </TouchableOpacity>
  );

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: theme.colors.background }]}>
      <View style={styles.mainContainer}>
        {/* AR Camera View */}
        <View style={styles.arContainer}>
          <Camera
            style={styles.arCamera}
            type={Camera.Constants.Type.back}
          >
            {/* AR Overlay */}
            <View style={styles.arOverlay}>
              {/* AR Instructions */}
              <View style={styles.arInstructions}>
                <Text style={styles.arInstructionText}>
                  {isARActive ? 'Product placed in AR' : 'Point camera at wall to place product'}
                </Text>
              </View>

              {/* AR Product Info */}
              {productModel && (
                <View style={[styles.arProductInfo, { backgroundColor: 'rgba(0,0,0,0.8)' }]}>
                  <Text style={styles.arProductTitle}>{productModel.title}</Text>
                  <Text style={styles.arProductPrice}>₹{productModel.price.toLocaleString()}</Text>
                  <Text style={styles.arProductDimensions}>
                    {productModel.dimensions.width}cm × {productModel.dimensions.height}cm
                  </Text>
                </View>
              )}

              {/* AR Measurements */}
              {measurements && (
                <View style={[styles.arMeasurements, { backgroundColor: 'rgba(0,255,0,0.8)' }]}>
                  <Text style={styles.measurementText}>
                    ✓ Fits in your space
                  </Text>
                  <Text style={styles.measurementText}>
                    Area: {measurements.area}cm²
                  </Text>
                </View>
              )}

              {/* Voice Control Button */}
              <TouchableOpacity
                style={[
                  styles.voiceButton,
                  { backgroundColor: isListening ? theme.colors.error : theme.colors.primary }
                ]}
                onPress={isListening ? stopVoiceInput : startVoiceInput}
              >
                <Ionicons 
                  name={isListening ? "mic" : "mic-outline"} 
                  size={24} 
                  color="white" 
                />
              </TouchableOpacity>
            </View>
          </Camera>
        </View>

        {/* AR Controls */}
        <View style={styles.arControls}>
          <ScrollView horizontal showsHorizontalScrollIndicator={false}>
            <ARControlButton
              icon="cube"
              title="Place Product"
              onPress={placeProductInAR}
              color={theme.colors.success}
            />
            <ARControlButton
              icon="resize"
              title="Measure"
              onPress={startMeasuring}
              color={theme.colors.warning}
            />
            <ARControlButton
              icon="move"
              title="Adjust"
              onPress={adjustProductPosition}
              color={theme.colors.secondary}
            />
            <ARControlButton
              icon="shuffle"
              title="Compare"
              onPress={showSimilarProducts}
              color={theme.colors.primary}
            />
            <ARControlButton
              icon="cart"
              title="Buy in AR"
              onPress={purchaseInAR}
              color={theme.colors.success}
            />
          </ScrollView>
        </View>

        {/* AR Features Info */}
        <View style={[styles.arFeatures, { backgroundColor: theme.colors.surface }]}>
          <Text style={[styles.arFeaturesTitle, { color: theme.colors.text }]}>
            🚀 AR Features
          </Text>
          <View style={styles.arFeaturesList}>
            <Text style={[styles.arFeature, { color: theme.colors.textSecondary }]}>
              • See products in your real environment
            </Text>
            <Text style={[styles.arFeature, { color: theme.colors.textSecondary }]}>
              • Measure if it fits your space
            </Text>
            <Text style={[styles.arFeature, { color: theme.colors.textSecondary }]}>
              • Compare multiple products side by side
            </Text>
            <Text style={[styles.arFeature, { color: theme.colors.textSecondary }]}>
              • Purchase directly from AR view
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
  mainContainer: {
    flex: 1,
  },
  arContainer: {
    flex: 1,
  },
  arCamera: {
    flex: 1,
  },
  arOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    padding: 20,
  },
  arInstructions: {
    position: 'absolute',
    top: 50,
    left: 20,
    right: 20,
    backgroundColor: 'rgba(0,0,0,0.8)',
    padding: 15,
    borderRadius: 10,
  },
  arInstructionText: {
    color: 'white',
    fontSize: 16,
    textAlign: 'center',
    fontWeight: 'bold',
  },
  arProductInfo: {
    position: 'absolute',
    bottom: 150,
    left: 20,
    right: 20,
    padding: 15,
    borderRadius: 10,
  },
  arProductTitle: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 5,
  },
  arProductPrice: {
    color: '#10B981',
    fontSize: 20,
    fontWeight: 'bold',
    marginBottom: 5,
  },
  arProductDimensions: {
    color: 'white',
    fontSize: 14,
  },
  arMeasurements: {
    position: 'absolute',
    top: 120,
    right: 20,
    padding: 10,
    borderRadius: 8,
  },
  measurementText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
  },
  voiceButton: {
    position: 'absolute',
    bottom: 20,
    right: 20,
    width: 50,
    height: 50,
    borderRadius: 25,
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
  },
  arControls: {
    padding: 20,
    backgroundColor: 'white',
  },
  arControlButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 15,
    paddingVertical: 10,
    borderRadius: 20,
    marginRight: 10,
    minWidth: 100,
  },
  arControlText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  arFeatures: {
    padding: 20,
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
  },
  arFeaturesTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 15,
  },
  arFeaturesList: {
    gap: 8,
  },
  arFeature: {
    fontSize: 14,
    lineHeight: 20,
  },
});

export default ARProductViewScreen; 
import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Alert,
  Dimensions,
  FlatList,
  TextInput,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { Camera } from 'expo-camera';
import { useVoice } from '../context/VoiceContext';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const { width, height } = Dimensions.get('window');

const LiveStreamScreen = ({ navigation, route }: any) => {
  const [isLive, setIsLive] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [viewers, setViewers] = useState(0);
  const [duration, setDuration] = useState(0);
  const [messages, setMessages] = useState<any[]>([]);
  const [newMessage, setNewMessage] = useState('');
  const [productInfo, setProductInfo] = useState<any>(null);
  const [isDealClosed, setIsDealClosed] = useState(false);
  const [buyerInfo, setBuyerInfo] = useState<any>(null);
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();
  const cameraRef = useRef<Camera>(null);
  const intervalRef = useRef<NodeJS.Timeout>();

  const productId = route.params?.productId;

  useEffect(() => {
    // Load product info
    setProductInfo({
      id: productId,
      title: 'iPhone 13 Pro - Excellent Condition',
      price: 45000,
      description: 'iPhone 13 Pro 128GB, Pacific Blue, 95% battery health',
      seller: user?.name || 'Seller',
      location: 'Mumbai, Maharashtra',
    });

    // Simulate viewers joining
    const viewerInterval = setInterval(() => {
      setViewers(prev => prev + Math.floor(Math.random() * 3) + 1);
    }, 5000);

    return () => clearInterval(viewerInterval);
  }, [productId, user]);

  useEffect(() => {
    if (isLive) {
      intervalRef.current = setInterval(() => {
        setDuration(prev => prev + 1);
      }, 1000);
    }

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [isLive]);

  // 🚀 WOW FEATURE 1: Instant Live Streaming
  const startLiveStream = async () => {
    const { status } = await Camera.requestCameraPermissionsAsync();
    if (status !== 'granted') {
      Alert.alert('Camera Permission', 'Please allow camera access to go live.');
      return;
    }

    setIsLive(true);
    await speakText('Live stream started! Welcome everyone to my product showcase.');
    
    // Simulate initial viewers
    setViewers(15);
    
    // Add welcome message
    addMessage({
      id: Date.now(),
      user: 'System',
      message: '🎉 Live stream started! Welcome everyone!',
      type: 'system',
      timestamp: new Date(),
    });
  };

  // 🚀 WOW FEATURE 2: Voice-Controlled Live Stream
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('show') || lowerCommand.includes('demonstrate')) {
      await speakText('Let me show you the product features in detail.');
      addMessage({
        id: Date.now(),
        user: user?.name || 'Seller',
        message: '🎥 Demonstrating product features...',
        type: 'seller',
        timestamp: new Date(),
      });
    } else if (lowerCommand.includes('price') || lowerCommand.includes('cost')) {
      await speakText(`The price is ₹${productInfo?.price}. I can negotiate if you're interested.`);
    } else if (lowerCommand.includes('deal') || lowerCommand.includes('buy')) {
      await closeDeal();
    } else if (lowerCommand.includes('end') || lowerCommand.includes('stop')) {
      await endLiveStream();
    } else {
      // Add voice message to chat
      addMessage({
        id: Date.now(),
        user: user?.name || 'Seller',
        message: command,
        type: 'seller',
        timestamp: new Date(),
      });
    }
  };

  // 🚀 WOW FEATURE 3: Instant Deal Closing
  const closeDeal = async () => {
    const buyer = {
      name: 'Rahul Kumar',
      phone: '+91 98765 43210',
      location: 'Andheri, Mumbai',
      offer: productInfo?.price - 2000,
    };
    
    setBuyerInfo(buyer);
    setIsDealClosed(true);
    
    await speakText(`Great! Deal closed with ${buyer.name} for ₹${buyer.offer}. I'll contact you shortly.`);
    
    addMessage({
      id: Date.now(),
      user: 'System',
      message: `🎉 DEAL CLOSED! ${buyer.name} bought for ₹${buyer.offer}`,
      type: 'deal',
      timestamp: new Date(),
    });
  };

  // 🚀 WOW FEATURE 4: Real-Time Buyer Interaction
  const addMessage = (message: any) => {
    setMessages(prev => [...prev, message]);
  };

  const sendMessage = () => {
    if (newMessage.trim()) {
      addMessage({
        id: Date.now(),
        user: user?.name || 'Seller',
        message: newMessage,
        type: 'seller',
        timestamp: new Date(),
      });
      setNewMessage('');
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

  const endLiveStream = async () => {
    setIsLive(false);
    await speakText('Thank you everyone for joining! Live stream ended.');
    
    Alert.alert(
      'Live Stream Ended',
      `Duration: ${Math.floor(duration / 60)}:${(duration % 60).toString().padStart(2, '0')}\nViewers: ${viewers}`,
      [
        {
          text: 'View Analytics',
          onPress: () => navigation.navigate('Profile'),
        },
        {
          text: 'OK',
          style: 'cancel',
        },
      ]
    );
  };

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const MessageItem = ({ item }: any) => (
    <View style={[
      styles.messageItem,
      item.type === 'system' && styles.systemMessage,
      item.type === 'deal' && styles.dealMessage,
    ]}>
      <Text style={[styles.messageUser, { color: theme.colors.primary }]}>
        {item.user}
      </Text>
      <Text style={[styles.messageText, { color: theme.colors.text }]}>
        {item.message}
      </Text>
      <Text style={[styles.messageTime, { color: theme.colors.textSecondary }]}>
        {item.timestamp.toLocaleTimeString()}
      </Text>
    </View>
  );

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: theme.colors.background }]}>
      <View style={styles.mainContainer}>
        {/* Camera View */}
        <View style={styles.cameraContainer}>
          <Camera
            ref={cameraRef}
            style={styles.camera}
            type={Camera.Constants.Type.back}
          >
            {/* Live Stream Overlay */}
            <View style={styles.overlay}>
              {/* Live Indicator */}
              <View style={styles.liveIndicator}>
                <View style={styles.liveDot} />
                <Text style={styles.liveText}>LIVE</Text>
                <Text style={styles.durationText}>{formatDuration(duration)}</Text>
              </View>

              {/* Viewer Count */}
              <View style={styles.viewerCount}>
                <Ionicons name="eye" size={16} color="white" />
                <Text style={styles.viewerText}>{viewers}</Text>
              </View>

              {/* Product Info */}
              {productInfo && (
                <View style={styles.productInfo}>
                  <Text style={styles.productTitle}>{productInfo.title}</Text>
                  <Text style={styles.productPrice}>₹{productInfo.price}</Text>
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

        {/* Chat Section */}
        <View style={[styles.chatContainer, { backgroundColor: theme.colors.surface }]}>
          <View style={styles.chatHeader}>
            <Text style={[styles.chatTitle, { color: theme.colors.text }]}>
              Live Chat ({messages.length})
            </Text>
            <TouchableOpacity onPress={() => navigation.goBack()}>
              <Ionicons name="close" size={24} color={theme.colors.text} />
            </TouchableOpacity>
          </View>

          <FlatList
            data={messages}
            renderItem={MessageItem}
            keyExtractor={(item) => item.id.toString()}
            style={styles.messagesList}
            showsVerticalScrollIndicator={false}
          />

          {/* Message Input */}
          <KeyboardAvoidingView
            behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
            style={styles.inputContainer}
          >
            <TextInput
              style={[
                styles.messageInput,
                { 
                  borderColor: theme.colors.border,
                  color: theme.colors.text,
                  backgroundColor: theme.colors.background,
                }
              ]}
              value={newMessage}
              onChangeText={setNewMessage}
              placeholder="Type a message..."
              placeholderTextColor={theme.colors.textSecondary}
              multiline
            />
            <TouchableOpacity
              style={[styles.sendButton, { backgroundColor: theme.colors.primary }]}
              onPress={sendMessage}
            >
              <Ionicons name="send" size={20} color="white" />
            </TouchableOpacity>
          </KeyboardAvoidingView>
        </View>

        {/* Control Buttons */}
        <View style={styles.controls}>
          {!isLive ? (
            <TouchableOpacity
              style={[styles.controlButton, { backgroundColor: theme.colors.error }]}
              onPress={startLiveStream}
            >
              <Ionicons name="radio" size={24} color="white" />
              <Text style={styles.controlText}>Go LIVE</Text>
            </TouchableOpacity>
          ) : (
            <>
              <TouchableOpacity
                style={[styles.controlButton, { backgroundColor: theme.colors.warning }]}
                onPress={closeDeal}
                disabled={isDealClosed}
              >
                <Ionicons name="handshake" size={24} color="white" />
                <Text style={styles.controlText}>Close Deal</Text>
              </TouchableOpacity>
              
              <TouchableOpacity
                style={[styles.controlButton, { backgroundColor: theme.colors.error }]}
                onPress={endLiveStream}
              >
                <Ionicons name="stop" size={24} color="white" />
                <Text style={styles.controlText}>End Stream</Text>
              </TouchableOpacity>
            </>
          )}
        </View>
      </View>

      {/* Deal Closed Modal */}
      {isDealClosed && buyerInfo && (
        <View style={styles.dealModal}>
          <View style={[styles.dealCard, { backgroundColor: theme.colors.surface }]}>
            <View style={styles.dealHeader}>
              <Ionicons name="checkmark-circle" size={48} color={theme.colors.success} />
              <Text style={[styles.dealTitle, { color: theme.colors.text }]}>
                🎉 Deal Closed!
              </Text>
            </View>
            
            <View style={styles.dealInfo}>
              <Text style={[styles.dealText, { color: theme.colors.text }]}>
                <Text style={styles.dealLabel}>Buyer:</Text> {buyerInfo.name}
              </Text>
              <Text style={[styles.dealText, { color: theme.colors.text }]}>
                <Text style={styles.dealLabel}>Phone:</Text> {buyerInfo.phone}
              </Text>
              <Text style={[styles.dealText, { color: theme.colors.text }]}>
                <Text style={styles.dealLabel}>Location:</Text> {buyerInfo.location}
              </Text>
              <Text style={[styles.dealText, { color: theme.colors.primary }]}>
                <Text style={styles.dealLabel}>Final Price:</Text> ₹{buyerInfo.offer}
              </Text>
            </View>

            <View style={styles.dealActions}>
              <TouchableOpacity
                style={[styles.dealButton, { backgroundColor: theme.colors.success }]}
                onPress={() => {
                  // Navigate to payment/escrow
                  navigation.navigate('Payment', { buyer: buyerInfo });
                }}
              >
                <Text style={styles.dealButtonText}>Process Payment</Text>
              </TouchableOpacity>
              
              <TouchableOpacity
                style={[styles.dealButton, { backgroundColor: theme.colors.secondary }]}
                onPress={() => setIsDealClosed(false)}
              >
                <Text style={styles.dealButtonText}>Continue Stream</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      )}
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
  cameraContainer: {
    flex: 1,
  },
  camera: {
    flex: 1,
  },
  overlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    padding: 20,
  },
  liveIndicator: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(220, 38, 38, 0.9)',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 20,
    alignSelf: 'flex-start',
    marginTop: 40,
  },
  liveDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: 'white',
    marginRight: 6,
  },
  liveText: {
    color: 'white',
    fontWeight: 'bold',
    fontSize: 12,
  },
  durationText: {
    color: 'white',
    fontSize: 12,
    marginLeft: 8,
  },
  viewerCount: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(0, 0, 0, 0.7)',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 20,
    alignSelf: 'flex-end',
    marginTop: 40,
  },
  viewerText: {
    color: 'white',
    fontWeight: 'bold',
    marginLeft: 4,
  },
  productInfo: {
    position: 'absolute',
    bottom: 100,
    left: 20,
    right: 20,
    backgroundColor: 'rgba(0, 0, 0, 0.8)',
    padding: 15,
    borderRadius: 10,
  },
  productTitle: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  productPrice: {
    color: '#10B981',
    fontSize: 18,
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
  chatContainer: {
    height: 300,
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
  },
  chatHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 15,
    borderBottomWidth: 1,
    borderBottomColor: '#E5E7EB',
  },
  chatTitle: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  messagesList: {
    flex: 1,
    padding: 15,
  },
  messageItem: {
    marginBottom: 10,
    padding: 10,
    borderRadius: 10,
    backgroundColor: '#F3F4F6',
  },
  systemMessage: {
    backgroundColor: '#DBEAFE',
    borderLeftWidth: 4,
    borderLeftColor: '#2563EB',
  },
  dealMessage: {
    backgroundColor: '#D1FAE5',
    borderLeftWidth: 4,
    borderLeftColor: '#10B981',
  },
  messageUser: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 2,
  },
  messageText: {
    fontSize: 14,
    marginBottom: 4,
  },
  messageTime: {
    fontSize: 10,
  },
  inputContainer: {
    flexDirection: 'row',
    padding: 15,
    alignItems: 'flex-end',
  },
  messageInput: {
    flex: 1,
    borderWidth: 1,
    borderRadius: 20,
    paddingHorizontal: 15,
    paddingVertical: 10,
    marginRight: 10,
    maxHeight: 80,
  },
  sendButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
  },
  controls: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 20,
    backgroundColor: 'white',
  },
  controlButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 25,
    minWidth: 120,
    justifyContent: 'center',
  },
  controlText: {
    color: 'white',
    fontWeight: 'bold',
    marginLeft: 8,
  },
  dealModal: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: 'rgba(0, 0, 0, 0.8)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  dealCard: {
    margin: 20,
    padding: 30,
    borderRadius: 20,
    alignItems: 'center',
  },
  dealHeader: {
    alignItems: 'center',
    marginBottom: 20,
  },
  dealTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    marginTop: 10,
  },
  dealInfo: {
    width: '100%',
    marginBottom: 20,
  },
  dealText: {
    fontSize: 16,
    marginBottom: 8,
  },
  dealLabel: {
    fontWeight: 'bold',
  },
  dealActions: {
    flexDirection: 'row',
    gap: 10,
  },
  dealButton: {
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 25,
    minWidth: 120,
  },
  dealButtonText: {
    color: 'white',
    fontWeight: 'bold',
    textAlign: 'center',
  },
});

export default LiveStreamScreen; 
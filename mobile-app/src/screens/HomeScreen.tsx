import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Dimensions,
  Alert,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import Voice from '@react-native-voice/voice';
import { useVoice } from '../context/VoiceContext';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const { width, height } = Dimensions.get('window');

const HomeScreen = ({ navigation }: any) => {
  const [isListening, setIsListening] = useState(false);
  const [voiceCommand, setVoiceCommand] = useState('');
  const { startVoiceRecognition, stopVoiceRecognition } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();

  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('sell') || lowerCommand.includes('list')) {
      navigation.navigate('VoiceListing');
    } else if (lowerCommand.includes('buy') || lowerCommand.includes('search')) {
      navigation.navigate('ProductList');
    } else if (lowerCommand.includes('profile')) {
      navigation.navigate('Profile');
    } else if (lowerCommand.includes('live')) {
      navigation.navigate('LiveStream');
    } else {
      Alert.alert('Voice Command', `I heard: "${command}". Please try again.`);
    }
  };

  const startListening = async () => {
    setIsListening(true);
    try {
      await startVoiceRecognition();
    } catch (error) {
      console.error('Voice recognition error:', error);
      setIsListening(false);
    }
  };

  const stopListening = async () => {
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
    color = theme.colors.primary 
  }: any) => (
    <TouchableOpacity
      style={[styles.quickActionButton, { backgroundColor: color }]}
      onPress={onPress}
      accessible={true}
      accessibilityLabel={title}
      accessibilityRole="button"
    >
      <Ionicons name={icon} size={40} color="white" />
      <Text style={styles.quickActionText}>{title}</Text>
    </TouchableOpacity>
  );

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: theme.colors.background }]}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        {/* Header */}
        <View style={styles.header}>
          <Text style={[styles.welcomeText, { color: theme.colors.text }]}>
            Welcome to Pasaar! 🛍️
          </Text>
          <Text style={[styles.subtitleText, { color: theme.colors.textSecondary }]}>
            Voice-first marketplace for everyone
          </Text>
        </View>

        {/* Voice Command Button */}
        <TouchableOpacity
          style={[
            styles.voiceButton,
            { backgroundColor: isListening ? theme.colors.error : theme.colors.primary }
          ]}
          onPress={isListening ? stopListening : startListening}
          accessible={true}
          accessibilityLabel={isListening ? "Stop listening" : "Start voice command"}
          accessibilityRole="button"
        >
          <Ionicons 
            name={isListening ? "mic" : "mic-outline"} 
            size={60} 
            color="white" 
          />
          <Text style={styles.voiceButtonText}>
            {isListening ? "Listening..." : "Tap to Speak"}
          </Text>
        </TouchableOpacity>

        {/* Quick Actions Grid */}
        <View style={styles.quickActionsContainer}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            Quick Actions
          </Text>
          <View style={styles.quickActionsGrid}>
            <QuickActionButton
              icon="add-circle-outline"
              title="Sell Item"
              onPress={() => navigation.navigate('VoiceListing')}
              color={theme.colors.success}
            />
            <QuickActionButton
              icon="search-outline"
              title="Buy Items"
              onPress={() => navigation.navigate('ProductList')}
              color={theme.colors.primary}
            />
            <QuickActionButton
              icon="videocam-outline"
              title="Go Live"
              onPress={() => navigation.navigate('LiveStream')}
              color={theme.colors.warning}
            />
            <QuickActionButton
              icon="person-outline"
              title="Profile"
              onPress={() => navigation.navigate('Profile')}
              color={theme.colors.secondary}
            />
          </View>
        </View>

        {/* Recent Activity */}
        <View style={styles.recentContainer}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            Recent Activity
          </Text>
          <View style={[styles.recentItem, { backgroundColor: theme.colors.surface }]}>
            <Ionicons name="time-outline" size={24} color={theme.colors.primary} />
            <Text style={[styles.recentText, { color: theme.colors.text }]}>
              No recent activity yet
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
  scrollContent: {
    padding: 20,
  },
  header: {
    alignItems: 'center',
    marginBottom: 30,
  },
  welcomeText: {
    fontSize: 28,
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 8,
  },
  subtitleText: {
    fontSize: 16,
    textAlign: 'center',
  },
  voiceButton: {
    alignItems: 'center',
    justifyContent: 'center',
    padding: 30,
    borderRadius: 100,
    marginBottom: 40,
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
  quickActionsContainer: {
    marginBottom: 30,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    marginBottom: 15,
  },
  quickActionsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  quickActionButton: {
    width: (width - 60) / 2,
    height: 120,
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: 15,
    marginBottom: 15,
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.2,
    shadowRadius: 4,
  },
  quickActionText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
    marginTop: 8,
    textAlign: 'center',
  },
  recentContainer: {
    marginBottom: 20,
  },
  recentItem: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 15,
    borderRadius: 10,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
  },
  recentText: {
    fontSize: 16,
    marginLeft: 10,
  },
});

export default HomeScreen; 
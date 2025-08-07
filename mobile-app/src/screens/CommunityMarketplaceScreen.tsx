import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  FlatList,
  Alert,
  Dimensions,
  Image,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useVoice } from '../context/VoiceContext';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const { width } = Dimensions.get('window');

const CommunityMarketplaceScreen = ({ navigation }: any) => {
  const [communities, setCommunities] = useState<any[]>([]);
  const [myCommunities, setMyCommunities] = useState<any[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [selectedCommunity, setSelectedCommunity] = useState<any>(null);
  const [communityProducts, setCommunityProducts] = useState<any[]>([]);
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();

  useEffect(() => {
    loadCommunities();
  }, []);

  // 🚀 WOW FEATURE 1: Community Discovery
  const loadCommunities = async () => {
    try {
      const mockCommunities = [
        {
          id: '1',
          name: 'Andheri West Community',
          location: 'Andheri West, Mumbai',
          members: 1250,
          trustScore: 95,
          distance: 0.5,
          description: 'A vibrant community of tech professionals and families',
          image: 'https://via.placeholder.com/300x200',
          categories: ['Electronics', 'Furniture', 'Books'],
          recentActivity: '5 new listings today',
          isMember: true,
        },
        {
          id: '2',
          name: 'Bandra East Local Market',
          location: 'Bandra East, Mumbai',
          members: 890,
          trustScore: 88,
          distance: 2.1,
          description: 'Local market for daily needs and second-hand items',
          image: 'https://via.placeholder.com/300x200',
          categories: ['Groceries', 'Clothing', 'Home'],
          recentActivity: '12 new listings today',
          isMember: false,
        },
        {
          id: '3',
          name: 'Thane Tech Community',
          location: 'Thane, Mumbai',
          members: 2100,
          trustScore: 92,
          distance: 8.5,
          description: 'Tech professionals sharing gadgets and equipment',
          image: 'https://via.placeholder.com/300x200',
          categories: ['Electronics', 'Gadgets', 'Office'],
          recentActivity: '8 new listings today',
          isMember: true,
        },
      ];
      
      setCommunities(mockCommunities);
      setMyCommunities(mockCommunities.filter(c => c.isMember));
      
    } catch (error) {
      Alert.alert('Error', 'Failed to load communities.');
    }
  };

  // 🚀 WOW FEATURE 2: Voice-Controlled Community Navigation
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('join') || lowerCommand.includes('community')) {
      await joinCommunity();
    } else if (lowerCommand.includes('create') || lowerCommand.includes('start')) {
      await createCommunity();
    } else if (lowerCommand.includes('search') || lowerCommand.includes('find')) {
      await searchInCommunity();
    } else if (lowerCommand.includes('trust') || lowerCommand.includes('verify')) {
      await verifyCommunityMember();
    } else if (lowerCommand.includes('share') || lowerCommand.includes('donate')) {
      await shareResource();
    } else {
      await speakText('Say "join community", "create market", or "search items".');
    }
  };

  // 🚀 WOW FEATURE 3: Community Trust Verification
  const verifyCommunityMember = async () => {
    try {
      Alert.alert(
        '🔒 Community Trust Verification',
        'Verify your identity to build trust in the community',
        [
          {
            text: 'Verify with Aadhaar',
            onPress: () => navigation.navigate('KYCVerification'),
          },
          {
            text: 'Verify with Neighbors',
            onPress: () => navigation.navigate('NeighborVerification'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to start verification process.');
    }
  };

  // 🚀 WOW FEATURE 4: Resource Sharing System
  const shareResource = async () => {
    try {
      Alert.alert(
        '🤝 Share with Community',
        'What would you like to share with your neighbors?',
        [
          {
            text: 'Share Items',
            onPress: () => navigation.navigate('VoiceListing', { communityMode: true }),
          },
          {
            text: 'Donate to Community',
            onPress: () => navigation.navigate('DonationScreen'),
          },
          {
            text: 'Share Skills',
            onPress: () => navigation.navigate('SkillSharingScreen'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to open sharing options.');
    }
  };

  // 🚀 WOW FEATURE 5: Create Local Market
  const createCommunity = async () => {
    try {
      Alert.alert(
        '🏘️ Create Local Market',
        'Start a new community marketplace for your neighborhood',
        [
          {
            text: 'Create Market',
            onPress: () => navigation.navigate('CreateCommunityScreen'),
          },
          {
            text: 'Learn More',
            onPress: () => navigation.navigate('CommunityGuideScreen'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to open community creation.');
    }
  };

  // 🚀 WOW FEATURE 6: Join Community
  const joinCommunity = async () => {
    if (selectedCommunity) {
      try {
        // Simulate joining community
        const updatedCommunities = communities.map(c => 
          c.id === selectedCommunity.id ? { ...c, isMember: true } : c
        );
        setCommunities(updatedCommunities);
        setMyCommunities(updatedCommunities.filter(c => c.isMember));
        
        await speakText(`Welcome to ${selectedCommunity.name}! You can now buy and sell with trusted neighbors.`);
        
        Alert.alert(
          '🎉 Community Joined!',
          `You're now a member of ${selectedCommunity.name}. Start trading with trusted neighbors!`,
          [
            {
              text: 'Browse Items',
              onPress: () => navigation.navigate('CommunityProducts', { communityId: selectedCommunity.id }),
            },
            {
              text: 'OK',
              style: 'cancel',
            },
          ]
        );
      } catch (error) {
        Alert.alert('Error', 'Failed to join community.');
      }
    } else {
      await speakText('Please select a community first, then say "join community".');
    }
  };

  const searchInCommunity = async () => {
    if (selectedCommunity) {
      navigation.navigate('CommunitySearch', { communityId: selectedCommunity.id });
    } else {
      await speakText('Please select a community first, then say "search items".');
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

  const CommunityCard = ({ item, isMyCommunity = false }: any) => (
    <TouchableOpacity
      style={[
        styles.communityCard,
        { backgroundColor: theme.colors.surface },
        selectedCommunity?.id === item.id && styles.selectedCommunity
      ]}
      onPress={() => setSelectedCommunity(item)}
    >
      <Image source={{ uri: item.image }} style={styles.communityImage} />
      
      <View style={styles.communityInfo}>
        <View style={styles.communityHeader}>
          <Text style={[styles.communityName, { color: theme.colors.text }]}>
            {item.name}
          </Text>
          {item.isMember && (
            <View style={styles.memberBadge}>
              <Ionicons name="checkmark-circle" size={16} color={theme.colors.success} />
              <Text style={[styles.memberText, { color: theme.colors.success }]}>
                Member
              </Text>
            </View>
          )}
        </View>
        
        <Text style={[styles.communityLocation, { color: theme.colors.textSecondary }]}>
          📍 {item.location} ({item.distance}km)
        </Text>
        
        <Text style={[styles.communityDescription, { color: theme.colors.textSecondary }]}>
          {item.description}
        </Text>
        
        <View style={styles.communityStats}>
          <View style={styles.statItem}>
            <Ionicons name="people" size={16} color={theme.colors.primary} />
            <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
              {item.members} members
            </Text>
          </View>
          
          <View style={styles.statItem}>
            <Ionicons name="shield-checkmark" size={16} color={theme.colors.success} />
            <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
              {item.trustScore}% trust
            </Text>
          </View>
        </View>
        
        <View style={styles.communityCategories}>
          {item.categories.slice(0, 3).map((category: string, index: number) => (
            <View key={index} style={[styles.categoryTag, { backgroundColor: theme.colors.primary }]}>
              <Text style={styles.categoryText}>{category}</Text>
            </View>
          ))}
        </View>
        
        <Text style={[styles.recentActivity, { color: theme.colors.success }]}>
          ⏰ {item.recentActivity}
        </Text>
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
          Community Markets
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
          🎤 Say: "Join community", "Create market", "Share items", or "Verify trust"
        </Text>
      </View>

      {/* My Communities */}
      {myCommunities.length > 0 && (
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🏠 My Communities
          </Text>
          <FlatList
            data={myCommunities}
            renderItem={({ item }) => <CommunityCard item={item} isMyCommunity={true} />}
            keyExtractor={(item) => item.id}
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.communitiesList}
          />
        </View>
      )}

      {/* Nearby Communities */}
      <View style={styles.section}>
        <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
          📍 Nearby Communities
        </Text>
        <FlatList
          data={communities}
          renderItem={({ item }) => <CommunityCard item={item} />}
          keyExtractor={(item) => item.id}
          showsVerticalScrollIndicator={false}
          contentContainerStyle={styles.communitiesList}
        />
      </View>

      {/* Community Actions */}
      {selectedCommunity && (
        <View style={[styles.communityActions, { backgroundColor: theme.colors.surface }]}>
          <Text style={[styles.selectedCommunityTitle, { color: theme.colors.text }]}>
            Selected: {selectedCommunity.name}
          </Text>
          
          <View style={styles.actionButtons}>
            <TouchableOpacity
              style={[styles.actionButton, { backgroundColor: theme.colors.success }]}
              onPress={joinCommunity}
            >
              <Ionicons name="people" size={20} color="white" />
              <Text style={styles.actionButtonText}>Join Community</Text>
            </TouchableOpacity>
            
            <TouchableOpacity
              style={[styles.actionButton, { backgroundColor: theme.colors.primary }]}
              onPress={() => navigation.navigate('CommunityProducts', { communityId: selectedCommunity.id })}
            >
              <Ionicons name="search" size={20} color="white" />
              <Text style={styles.actionButtonText}>Browse Items</Text>
            </TouchableOpacity>
            
            <TouchableOpacity
              style={[styles.actionButton, { backgroundColor: theme.colors.warning }]}
              onPress={shareResource}
            >
              <Ionicons name="share" size={20} color="white" />
              <Text style={styles.actionButtonText}>Share</Text>
            </TouchableOpacity>
          </View>
        </View>
      )}

      {/* Quick Actions */}
      <View style={styles.quickActions}>
        <TouchableOpacity
          style={[styles.quickActionButton, { backgroundColor: theme.colors.primary }]}
          onPress={createCommunity}
        >
          <Ionicons name="add-circle" size={24} color="white" />
          <Text style={styles.quickActionText}>Create Market</Text>
        </TouchableOpacity>
        
        <TouchableOpacity
          style={[styles.quickActionButton, { backgroundColor: theme.colors.success }]}
          onPress={verifyCommunityMember}
        >
          <Ionicons name="shield-checkmark" size={24} color="white" />
          <Text style={styles.quickActionText}>Verify Trust</Text>
        </TouchableOpacity>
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
  section: {
    marginBottom: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginHorizontal: 20,
    marginBottom: 15,
  },
  communitiesList: {
    paddingHorizontal: 20,
  },
  communityCard: {
    width: width - 40,
    marginBottom: 15,
    borderRadius: 15,
    overflow: 'hidden',
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  selectedCommunity: {
    borderWidth: 2,
    borderColor: '#2563EB',
  },
  communityImage: {
    width: '100%',
    height: 150,
    resizeMode: 'cover',
  },
  communityInfo: {
    padding: 15,
  },
  communityHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  communityName: {
    fontSize: 18,
    fontWeight: 'bold',
    flex: 1,
  },
  memberBadge: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  memberText: {
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 4,
  },
  communityLocation: {
    fontSize: 14,
    marginBottom: 8,
  },
  communityDescription: {
    fontSize: 14,
    lineHeight: 20,
    marginBottom: 12,
  },
  communityStats: {
    flexDirection: 'row',
    marginBottom: 12,
  },
  statItem: {
    flexDirection: 'row',
    alignItems: 'center',
    marginRight: 20,
  },
  statText: {
    fontSize: 12,
    marginLeft: 4,
  },
  communityCategories: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    marginBottom: 8,
  },
  categoryTag: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
    marginRight: 8,
    marginBottom: 4,
  },
  categoryText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  recentActivity: {
    fontSize: 12,
    fontWeight: 'bold',
  },
  communityActions: {
    margin: 20,
    padding: 20,
    borderRadius: 15,
  },
  selectedCommunityTitle: {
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
  quickActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 20,
    backgroundColor: 'white',
  },
  quickActionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 25,
    minWidth: 120,
  },
  quickActionText: {
    color: 'white',
    fontSize: 14,
    fontWeight: 'bold',
    marginLeft: 8,
  },
});

export default CommunityMarketplaceScreen; 
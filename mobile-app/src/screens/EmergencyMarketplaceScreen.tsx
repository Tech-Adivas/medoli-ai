import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  Dimensions,
  ScrollView,
  FlatList,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useVoice } from '../context/VoiceContext';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const { width } = Dimensions.get('window');

const EmergencyMarketplaceScreen = ({ navigation }: any) => {
  const [emergencyRequests, setEmergencyRequests] = useState<any[]>([]);
  const [urgentNeeds, setUrgentNeeds] = useState<any[]>([]);
  const [disasterRelief, setDisasterRelief] = useState<any[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [selectedEmergency, setSelectedEmergency] = useState<any>(null);
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();

  useEffect(() => {
    loadEmergencyData();
  }, []);

  // 🚀 WOW FEATURE 1: Emergency Request System
  const loadEmergencyData = async () => {
    try {
      const mockEmergencyRequests = [
        {
          id: '1',
          type: 'Medical Emergency',
          title: 'Need Insulin - Urgent',
          description: 'Out of insulin, need immediate help',
          location: 'Andheri West, Mumbai',
          distance: 0.5,
          urgency: 'Critical',
          timePosted: '2 minutes ago',
          contact: '+91 98765 43210',
          verified: true,
          category: 'Medical',
          reward: '₹500 + Gratitude',
        },
        {
          id: '2',
          type: 'Vehicle Breakdown',
          title: 'Car Won\'t Start - Need Jump',
          description: 'Battery dead, need jump start assistance',
          location: 'Bandra East, Mumbai',
          distance: 1.2,
          urgency: 'High',
          timePosted: '5 minutes ago',
          contact: '+91 98765 43211',
          verified: true,
          category: 'Automotive',
          reward: '₹300 + Coffee',
        },
        {
          id: '3',
          type: 'Home Emergency',
          title: 'Water Pipe Burst - Need Plumber',
          description: 'Water leaking everywhere, need immediate help',
          location: 'Thane, Mumbai',
          distance: 3.8,
          urgency: 'Critical',
          timePosted: '1 minute ago',
          contact: '+91 98765 43212',
          verified: false,
          category: 'Home',
          reward: '₹1000 + Urgent',
        },
      ];
      
      setEmergencyRequests(mockEmergencyRequests);
      
      const mockUrgentNeeds = [
        {
          id: '1',
          need: 'Blood Donation',
          type: 'Medical',
          urgency: 'Critical',
          location: 'KEM Hospital, Parel',
          timeNeeded: 'Within 2 hours',
          bloodType: 'O+',
          contact: '+91 98765 43213',
          verified: true,
        },
        {
          id: '2',
          need: 'Baby Formula',
          type: 'Childcare',
          urgency: 'High',
          location: 'Powai, Mumbai',
          timeNeeded: 'Within 1 hour',
          details: 'Similac Stage 1',
          contact: '+91 98765 43214',
          verified: true,
        },
        {
          id: '3',
          need: 'Elderly Care',
          type: 'Senior Care',
          urgency: 'Medium',
          location: 'Juhu, Mumbai',
          timeNeeded: 'Today',
          details: 'Need someone to check on elderly parent',
          contact: '+91 98765 43215',
          verified: true,
        },
      ];
      
      setUrgentNeeds(mockUrgentNeeds);
      
      const mockDisasterRelief = [
        {
          id: '1',
          disaster: 'Flood Relief',
          location: 'Kerala',
          needs: ['Food', 'Water', 'Clothing', 'Medicines'],
          volunteers: 45,
          donations: 125000,
          status: 'Active',
          contact: '+91 98765 43216',
        },
        {
          id: '2',
          disaster: 'Earthquake Recovery',
          location: 'Delhi',
          needs: ['Shelter', 'Food', 'Medical Aid'],
          volunteers: 23,
          donations: 89000,
          status: 'Active',
          contact: '+91 98765 43217',
        },
      ];
      
      setDisasterRelief(mockDisasterRelief);
      
      await speakText('Emergency marketplace ready. Say "help needed", "offer assistance", or "disaster relief".');
      
    } catch (error) {
      Alert.alert('Emergency Error', 'Failed to load emergency data.');
    }
  };

  // 🚀 WOW FEATURE 2: Voice-Controlled Emergency Response
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('help') || lowerCommand.includes('assist')) {
      await offerAssistance();
    } else if (lowerCommand.includes('need') || lowerCommand.includes('emergency')) {
      await requestEmergencyHelp();
    } else if (lowerCommand.includes('disaster') || lowerCommand.includes('relief')) {
      await joinDisasterRelief();
    } else if (lowerCommand.includes('blood') || lowerCommand.includes('donate')) {
      await bloodDonation();
    } else if (lowerCommand.includes('medical') || lowerCommand.includes('doctor')) {
      await medicalEmergency();
    } else if (lowerCommand.includes('vehicle') || lowerCommand.includes('car')) {
      await vehicleEmergency();
    } else {
      await speakText('Say "help needed", "offer assistance", "disaster relief", or "blood donation".');
    }
  };

  // 🚀 WOW FEATURE 3: Emergency Help Request
  const requestEmergencyHelp = async () => {
    try {
      Alert.alert(
        '🚨 Emergency Help Request',
        'What type of emergency do you need help with?',
        [
          {
            text: 'Medical Emergency',
            onPress: () => medicalEmergency(),
          },
          {
            text: 'Vehicle Breakdown',
            onPress: () => vehicleEmergency(),
          },
          {
            text: 'Home Emergency',
            onPress: () => homeEmergency(),
          },
          {
            text: 'Other Emergency',
            onPress: () => navigation.navigate('EmergencyRequestForm'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to request emergency help.');
    }
  };

  // 🚀 WOW FEATURE 4: Offer Assistance
  const offerAssistance = async () => {
    try {
      if (selectedEmergency) {
        Alert.alert(
          '🤝 Offer Assistance',
          `Help ${selectedEmergency.title}?\n\nLocation: ${selectedEmergency.location}\nUrgency: ${selectedEmergency.urgency}\nReward: ${selectedEmergency.reward}`,
          [
            {
              text: 'Call Now',
              onPress: () => {
                // Simulate calling
                Alert.alert('📞 Calling', `Calling ${selectedEmergency.contact}...`);
              },
            },
            {
              text: 'Send Message',
              onPress: () => navigation.navigate('EmergencyChat', { emergencyId: selectedEmergency.id }),
            },
            {
              text: 'Navigate There',
              onPress: () => navigation.navigate('EmergencyNavigation', { location: selectedEmergency.location }),
            },
            {
              text: 'Cancel',
              style: 'cancel',
            },
          ]
        );
      } else {
        await speakText('Please select an emergency request first, then say "offer assistance".');
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to offer assistance.');
    }
  };

  // 🚀 WOW FEATURE 5: Blood Donation System
  const bloodDonation = async () => {
    try {
      Alert.alert(
        '🩸 Blood Donation System',
        'Connect blood donors with those in need:',
        [
          {
            text: 'I Need Blood',
            onPress: () => navigation.navigate('BloodRequestForm'),
          },
          {
            text: 'I Can Donate Blood',
            onPress: () => navigation.navigate('BloodDonationForm'),
          },
          {
            text: 'View Blood Requests',
            onPress: () => navigation.navigate('BloodRequests'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access blood donation system.');
    }
  };

  // 🚀 WOW FEATURE 6: Medical Emergency Response
  const medicalEmergency = async () => {
    try {
      Alert.alert(
        '🏥 Medical Emergency Response',
        'Quick medical assistance options:',
        [
          {
            text: 'Call Ambulance',
            onPress: () => {
              Alert.alert('🚑 Ambulance', 'Calling nearest ambulance...');
            },
          },
          {
            text: 'Find Nearby Doctor',
            onPress: () => navigation.navigate('FindDoctor'),
          },
          {
            text: 'Request Medical Help',
            onPress: () => navigation.navigate('MedicalRequestForm'),
          },
          {
            text: 'Emergency Contacts',
            onPress: () => navigation.navigate('EmergencyContacts'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access medical emergency system.');
    }
  };

  // 🚀 WOW FEATURE 7: Vehicle Emergency Response
  const vehicleEmergency = async () => {
    try {
      Alert.alert(
        '🚗 Vehicle Emergency Response',
        'Vehicle breakdown assistance:',
        [
          {
            text: 'Call Mechanic',
            onPress: () => navigation.navigate('FindMechanic'),
          },
          {
            text: 'Request Jump Start',
            onPress: () => navigation.navigate('JumpStartRequest'),
          },
          {
            text: 'Find Tow Truck',
            onPress: () => navigation.navigate('FindTowTruck'),
          },
          {
            text: 'Emergency Fuel',
            onPress: () => navigation.navigate('EmergencyFuel'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access vehicle emergency system.');
    }
  };

  // 🚀 WOW FEATURE 8: Home Emergency Response
  const homeEmergency = async () => {
    try {
      Alert.alert(
        '🏠 Home Emergency Response',
        'Home emergency assistance:',
        [
          {
            text: 'Call Plumber',
            onPress: () => navigation.navigate('FindPlumber'),
          },
          {
            text: 'Call Electrician',
            onPress: () => navigation.navigate('FindElectrician'),
          },
          {
            text: 'Call Locksmith',
            onPress: () => navigation.navigate('FindLocksmith'),
          },
          {
            text: 'Request Home Help',
            onPress: () => navigation.navigate('HomeEmergencyForm'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access home emergency system.');
    }
  };

  // 🚀 WOW FEATURE 9: Disaster Relief Coordination
  const joinDisasterRelief = async () => {
    try {
      Alert.alert(
        '🌪️ Disaster Relief Coordination',
        'Help with disaster relief efforts:',
        [
          {
            text: 'Join Relief Team',
            onPress: () => navigation.navigate('JoinReliefTeam'),
          },
          {
            text: 'Donate Supplies',
            onPress: () => navigation.navigate('DonateSupplies'),
          },
          {
            text: 'Volunteer Time',
            onPress: () => navigation.navigate('VolunteerTime'),
          },
          {
            text: 'View Relief Efforts',
            onPress: () => navigation.navigate('DisasterReliefMap'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access disaster relief system.');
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

  const EmergencyRequestCard = ({ item }: any) => (
    <TouchableOpacity
      style={[
        styles.emergencyCard,
        { backgroundColor: theme.colors.surface },
        selectedEmergency?.id === item.id && styles.selectedEmergency
      ]}
      onPress={() => setSelectedEmergency(item)}
    >
      <View style={styles.emergencyHeader}>
        <View style={styles.emergencyType}>
          <Ionicons 
            name={
              item.category === 'Medical' ? 'medical' :
              item.category === 'Automotive' ? 'car' :
              'home'
            } 
            size={20} 
            color={
              item.urgency === 'Critical' ? theme.colors.error :
              item.urgency === 'High' ? theme.colors.warning :
              theme.colors.primary
            } 
          />
          <Text style={[styles.emergencyTypeText, { 
            color: item.urgency === 'Critical' ? theme.colors.error :
                   item.urgency === 'High' ? theme.colors.warning :
                   theme.colors.primary
          }]}>
            {item.type}
          </Text>
        </View>
        
        <View style={[styles.urgencyBadge, { 
          backgroundColor: item.urgency === 'Critical' ? theme.colors.error :
                         item.urgency === 'High' ? theme.colors.warning :
                         theme.colors.primary
        }]}>
          <Text style={styles.urgencyText}>{item.urgency}</Text>
        </View>
      </View>
      
      <Text style={[styles.emergencyTitle, { color: theme.colors.text }]}>
        {item.title}
      </Text>
      
      <Text style={[styles.emergencyDescription, { color: theme.colors.textSecondary }]}>
        {item.description}
      </Text>
      
      <View style={styles.emergencyDetails}>
        <View style={styles.detailItem}>
          <Ionicons name="location" size={16} color={theme.colors.textSecondary} />
          <Text style={[styles.detailText, { color: theme.colors.textSecondary }]}>
            {item.location} ({item.distance}km)
          </Text>
        </View>
        
        <View style={styles.detailItem}>
          <Ionicons name="time" size={16} color={theme.colors.textSecondary} />
          <Text style={[styles.detailText, { color: theme.colors.textSecondary }]}>
            {item.timePosted}
          </Text>
        </View>
      </View>
      
      <View style={styles.emergencyReward}>
        <Text style={[styles.rewardText, { color: theme.colors.success }]}>
          💰 {item.reward}
        </Text>
      </View>
      
      {item.verified && (
        <View style={styles.verifiedBadge}>
          <Ionicons name="checkmark-circle" size={16} color={theme.colors.success} />
          <Text style={[styles.verifiedText, { color: theme.colors.success }]}>
            Verified
          </Text>
        </View>
      )}
    </TouchableOpacity>
  );

  const UrgentNeedCard = ({ item }: any) => (
    <View style={[styles.urgentCard, { backgroundColor: theme.colors.surface }]}>
      <View style={styles.urgentHeader}>
        <Text style={[styles.urgentTitle, { color: theme.colors.text }]}>
          {item.need}
        </Text>
        <View style={[styles.urgentBadge, { 
          backgroundColor: item.urgency === 'Critical' ? theme.colors.error :
                         item.urgency === 'High' ? theme.colors.warning :
                         theme.colors.primary
        }]}>
          <Text style={styles.urgentText}>{item.urgency}</Text>
        </View>
      </View>
      
      <Text style={[styles.urgentType, { color: theme.colors.textSecondary }]}>
        {item.type}
      </Text>
      
      <View style={styles.urgentDetails}>
        <View style={styles.detailItem}>
          <Ionicons name="location" size={16} color={theme.colors.textSecondary} />
          <Text style={[styles.detailText, { color: theme.colors.textSecondary }]}>
            {item.location}
          </Text>
        </View>
        
        <View style={styles.detailItem}>
          <Ionicons name="time" size={16} color={theme.colors.textSecondary} />
          <Text style={[styles.detailText, { color: theme.colors.textSecondary }]}>
            {item.timeNeeded}
          </Text>
        </View>
      </View>
      
      {item.bloodType && (
        <Text style={[styles.bloodType, { color: theme.colors.error }]}>
          🩸 Blood Type: {item.bloodType}
        </Text>
      )}
      
      {item.details && (
        <Text style={[styles.urgentDetails, { color: theme.colors.textSecondary }]}>
          {item.details}
        </Text>
      )}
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
          Emergency Marketplace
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
          🎤 Say: "Help needed", "Offer assistance", "Disaster relief", or "Blood donation"
        </Text>
      </View>

      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Emergency Requests */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🚨 Emergency Requests
          </Text>
          <FlatList
            data={emergencyRequests}
            renderItem={({ item }) => <EmergencyRequestCard item={item} />}
            keyExtractor={(item) => item.id}
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.emergencyList}
          />
        </View>

        {/* Urgent Needs */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            ⚡ Urgent Needs
          </Text>
          <FlatList
            data={urgentNeeds}
            renderItem={({ item }) => <UrgentNeedCard item={item} />}
            keyExtractor={(item) => item.id}
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.urgentList}
          />
        </View>

        {/* Disaster Relief */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🌪️ Disaster Relief
          </Text>
          <View style={styles.disasterContainer}>
            {disasterRelief.map((disaster) => (
              <View key={disaster.id} style={[styles.disasterCard, { backgroundColor: theme.colors.surface }]}>
                <Text style={[styles.disasterTitle, { color: theme.colors.text }]}>
                  {disaster.disaster} - {disaster.location}
                </Text>
                
                <View style={styles.disasterNeeds}>
                  <Text style={[styles.needsLabel, { color: theme.colors.textSecondary }]}>
                    Needs:
                  </Text>
                  {disaster.needs.map((need: string, index: number) => (
                    <Text key={index} style={[styles.needText, { color: theme.colors.textSecondary }]}>
                      • {need}
                    </Text>
                  ))}
                </View>
                
                <View style={styles.disasterStats}>
                  <View style={styles.statItem}>
                    <Ionicons name="people" size={16} color={theme.colors.primary} />
                    <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
                      {disaster.volunteers} volunteers
                    </Text>
                  </View>
                  
                  <View style={styles.statItem}>
                    <Ionicons name="cash" size={16} color={theme.colors.success} />
                    <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
                      ₹{disaster.donations.toLocaleString()}
                    </Text>
                  </View>
                </View>
                
                <View style={[styles.statusBadge, { backgroundColor: theme.colors.success }]}>
                  <Text style={styles.statusText}>{disaster.status}</Text>
                </View>
              </View>
            ))}
          </View>
        </View>

        {/* Emergency Actions */}
        <View style={styles.emergencyActions}>
          <TouchableOpacity
            style={[styles.emergencyActionButton, { backgroundColor: theme.colors.error }]}
            onPress={requestEmergencyHelp}
          >
            <Ionicons name="warning" size={24} color="white" />
            <Text style={styles.emergencyActionText}>Need Help</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.emergencyActionButton, { backgroundColor: theme.colors.success }]}
            onPress={offerAssistance}
          >
            <Ionicons name="heart" size={24} color="white" />
            <Text style={styles.emergencyActionText}>Offer Help</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.emergencyActionButton, { backgroundColor: theme.colors.warning }]}
            onPress={bloodDonation}
          >
            <Ionicons name="medical" size={24} color="white" />
            <Text style={styles.emergencyActionText}>Blood Donation</Text>
          </TouchableOpacity>
        </View>

        {/* Emergency Features Info */}
        <View style={[styles.emergencyFeatures, { backgroundColor: theme.colors.surface }]}>
          <Text style={[styles.featuresTitle, { color: theme.colors.text }]}>
            🚀 Emergency Features
          </Text>
          <View style={styles.featuresList}>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Real-time emergency request system
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Blood donation coordination
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Disaster relief coordination
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Medical emergency response
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Vehicle breakdown assistance
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Home emergency services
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
  section: {
    marginBottom: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginHorizontal: 20,
    marginBottom: 15,
  },
  emergencyList: {
    paddingHorizontal: 20,
  },
  emergencyCard: {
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
  selectedEmergency: {
    borderWidth: 2,
    borderColor: '#EF4444',
  },
  emergencyHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  emergencyType: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  emergencyTypeText: {
    fontSize: 14,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  urgencyBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  urgencyText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  emergencyTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  emergencyDescription: {
    fontSize: 14,
    lineHeight: 20,
    marginBottom: 12,
  },
  emergencyDetails: {
    marginBottom: 10,
  },
  detailItem: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  detailText: {
    fontSize: 12,
    marginLeft: 4,
  },
  emergencyReward: {
    marginBottom: 8,
  },
  rewardText: {
    fontSize: 14,
    fontWeight: 'bold',
  },
  verifiedBadge: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  verifiedText: {
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 4,
  },
  urgentList: {
    paddingHorizontal: 20,
  },
  urgentCard: {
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
  urgentHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  urgentTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    flex: 1,
  },
  urgentBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  urgentText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  urgentType: {
    fontSize: 12,
    marginBottom: 10,
  },
  urgentDetails: {
    marginBottom: 8,
  },
  bloodType: {
    fontSize: 14,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  disasterContainer: {
    paddingHorizontal: 20,
  },
  disasterCard: {
    marginBottom: 15,
    padding: 15,
    borderRadius: 12,
  },
  disasterTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 10,
  },
  disasterNeeds: {
    marginBottom: 10,
  },
  needsLabel: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  needText: {
    fontSize: 12,
    lineHeight: 16,
  },
  disasterStats: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 10,
  },
  statItem: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  statText: {
    fontSize: 12,
    marginLeft: 4,
  },
  statusBadge: {
    alignSelf: 'flex-start',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  statusText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  emergencyActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 20,
    backgroundColor: 'white',
  },
  emergencyActionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 15,
    paddingVertical: 10,
    borderRadius: 20,
    minWidth: 100,
  },
  emergencyActionText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  emergencyFeatures: {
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

export default EmergencyMarketplaceScreen; 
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

const SkillSharingScreen = ({ navigation }: any) => {
  const [availableSkills, setAvailableSkills] = useState<any[]>([]);
  const [skillRequests, setSkillRequests] = useState<any[]>([]);
  const [learningPrograms, setLearningPrograms] = useState<any[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [selectedSkill, setSelectedSkill] = useState<any>(null);
  const [userSkills, setUserSkills] = useState<any[]>([]);
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();

  useEffect(() => {
    loadSkillData();
  }, []);

  // 🚀 WOW FEATURE 1: Skill Sharing Marketplace
  const loadSkillData = async () => {
    try {
      const mockAvailableSkills = [
        {
          id: '1',
          skill: 'Web Development',
          category: 'Technology',
          provider: 'Rajesh Kumar',
          rating: 4.8,
          hourlyRate: 500,
          experience: '5 years',
          description: 'Full-stack web development with React, Node.js, and MongoDB',
          location: 'Mumbai',
          verified: true,
          availability: 'Weekends',
          languages: ['English', 'Hindi', 'Marathi'],
          portfolio: 'rajesh-dev.com',
        },
        {
          id: '2',
          skill: 'Cooking Classes',
          category: 'Culinary',
          provider: 'Priya Singh',
          rating: 4.9,
          hourlyRate: 300,
          experience: '8 years',
          description: 'Traditional Indian cooking, baking, and meal planning',
          location: 'Pune',
          verified: true,
          availability: 'Evenings',
          languages: ['English', 'Hindi'],
          portfolio: 'priya-cooking.com',
        },
        {
          id: '3',
          skill: 'Guitar Lessons',
          category: 'Music',
          provider: 'Amit Patel',
          rating: 4.7,
          hourlyRate: 400,
          experience: '12 years',
          description: 'Acoustic and electric guitar, music theory, songwriting',
          location: 'Bangalore',
          verified: false,
          availability: 'Weekdays',
          languages: ['English', 'Hindi', 'Kannada'],
          portfolio: 'amit-music.com',
        },
      ];
      
      setAvailableSkills(mockAvailableSkills);
      
      const mockSkillRequests = [
        {
          id: '1',
          skill: 'Python Programming',
          requester: 'Neha Sharma',
          urgency: 'High',
          budget: '₹800/hour',
          timeline: '2 weeks',
          description: 'Need help with data analysis and machine learning',
          location: 'Delhi',
          verified: true,
        },
        {
          id: '2',
          skill: 'Digital Marketing',
          requester: 'Rahul Verma',
          urgency: 'Medium',
          budget: '₹600/hour',
          timeline: '1 month',
          description: 'Learn social media marketing and SEO',
          location: 'Chennai',
          verified: true,
        },
        {
          id: '3',
          skill: 'Yoga Classes',
          requester: 'Sita Devi',
          urgency: 'Low',
          budget: '₹400/hour',
          timeline: '3 months',
          description: 'Beginner yoga for stress relief and flexibility',
          location: 'Hyderabad',
          verified: false,
        },
      ];
      
      setSkillRequests(mockSkillRequests);
      
      const mockLearningPrograms = [
        {
          id: '1',
          program: 'Coding Bootcamp',
          provider: 'Tech Academy',
          duration: '12 weeks',
          cost: '₹25,000',
          skills: ['JavaScript', 'React', 'Node.js', 'MongoDB'],
          jobPlacement: '85%',
          participants: 45,
          status: 'Active',
        },
        {
          id: '2',
          program: 'Digital Marketing Course',
          provider: 'Marketing Pro',
          duration: '8 weeks',
          cost: '₹15,000',
          skills: ['SEO', 'Social Media', 'Google Ads', 'Analytics'],
          jobPlacement: '78%',
          participants: 32,
          status: 'Active',
        },
        {
          id: '3',
          program: 'Language Exchange',
          provider: 'Language Connect',
          duration: 'Ongoing',
          cost: 'Free',
          skills: ['English', 'Spanish', 'French', 'German'],
          jobPlacement: 'N/A',
          participants: 120,
          status: 'Active',
        },
      ];
      
      setLearningPrograms(mockLearningPrograms);
      
      const mockUserSkills = [
        {
          id: '1',
          skill: 'Graphic Design',
          level: 'Advanced',
          experience: '3 years',
          hourlyRate: 600,
          verified: true,
        },
        {
          id: '2',
          skill: 'Content Writing',
          level: 'Intermediate',
          experience: '2 years',
          hourlyRate: 400,
          verified: true,
        },
      ];
      
      setUserSkills(mockUserSkills);
      
      await speakText('Skill sharing marketplace ready. Say "offer skill", "learn skill", or "find mentor".');
      
    } catch (error) {
      Alert.alert('Skill Error', 'Failed to load skill data.');
    }
  };

  // 🚀 WOW FEATURE 2: Voice-Controlled Skill Sharing
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('offer') || lowerCommand.includes('teach')) {
      await offerSkill();
    } else if (lowerCommand.includes('learn') || lowerCommand.includes('find')) {
      await learnSkill();
    } else if (lowerCommand.includes('mentor') || lowerCommand.includes('guide')) {
      await findMentor();
    } else if (lowerCommand.includes('request') || lowerCommand.includes('need')) {
      await requestSkill();
    } else if (lowerCommand.includes('program') || lowerCommand.includes('course')) {
      await joinProgram();
    } else if (lowerCommand.includes('verify') || lowerCommand.includes('certify')) {
      await verifySkills();
    } else {
      await speakText('Say "offer skill", "learn skill", "find mentor", or "request skill".');
    }
  };

  // 🚀 WOW FEATURE 3: Offer Skills
  const offerSkill = async () => {
    try {
      Alert.alert(
        '🎯 Offer Your Skills',
        'Share your expertise and earn:',
        [
          {
            text: 'Add New Skill',
            onPress: () => navigation.navigate('AddSkill'),
          },
          {
            text: 'Edit Skills',
            onPress: () => navigation.navigate('EditSkills'),
          },
          {
            text: 'Set Availability',
            onPress: () => navigation.navigate('SetAvailability'),
          },
          {
            text: 'View Earnings',
            onPress: () => navigation.navigate('SkillEarnings'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to offer skills.');
    }
  };

  // 🚀 WOW FEATURE 4: Learn Skills
  const learnSkill = async () => {
    try {
      Alert.alert(
        '📚 Learn New Skills',
        'Find skills to learn:',
        [
          {
            text: 'Browse Skills',
            onPress: () => navigation.navigate('BrowseSkills'),
          },
          {
            text: 'Find Mentor',
            onPress: () => navigation.navigate('FindMentor'),
          },
          {
            text: 'Join Program',
            onPress: () => navigation.navigate('JoinProgram'),
          },
          {
            text: 'Request Skill',
            onPress: () => navigation.navigate('RequestSkill'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access learning options.');
    }
  };

  // 🚀 WOW FEATURE 5: Find Mentor
  const findMentor = async () => {
    try {
      Alert.alert(
        '👨‍🏫 Find Mentor',
        'Connect with experienced mentors:',
        [
          {
            text: 'Career Mentoring',
            onPress: () => navigation.navigate('CareerMentoring'),
          },
          {
            text: 'Business Mentoring',
            onPress: () => navigation.navigate('BusinessMentoring'),
          },
          {
            text: 'Life Coaching',
            onPress: () => navigation.navigate('LifeCoaching'),
          },
          {
            text: 'Technical Mentoring',
            onPress: () => navigation.navigate('TechnicalMentoring'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to find mentors.');
    }
  };

  // 🚀 WOW FEATURE 6: Request Skills
  const requestSkill = async () => {
    try {
      Alert.alert(
        '📝 Request Skill',
        'Request specific skills you need:',
        [
          {
            text: 'Create Request',
            onPress: () => navigation.navigate('CreateSkillRequest'),
          },
          {
            text: 'View Requests',
            onPress: () => navigation.navigate('ViewSkillRequests'),
          },
          {
            text: 'Urgent Requests',
            onPress: () => navigation.navigate('UrgentRequests'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to request skills.');
    }
  };

  // 🚀 WOW FEATURE 7: Join Learning Programs
  const joinProgram = async () => {
    try {
      Alert.alert(
        '🎓 Join Learning Program',
        'Enroll in structured learning programs:',
        [
          {
            text: 'Coding Bootcamp',
            onPress: () => navigation.navigate('CodingBootcamp'),
          },
          {
            text: 'Digital Marketing',
            onPress: () => navigation.navigate('DigitalMarketing'),
          },
          {
            text: 'Language Exchange',
            onPress: () => navigation.navigate('LanguageExchange'),
          },
          {
            text: 'View All Programs',
            onPress: () => navigation.navigate('AllPrograms'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to join programs.');
    }
  };

  // 🚀 WOW FEATURE 8: Skill Verification
  const verifySkills = async () => {
    try {
      Alert.alert(
        '✅ Skill Verification',
        'Get your skills verified:',
        [
          {
            text: 'Submit for Verification',
            onPress: () => navigation.navigate('SubmitVerification'),
          },
          {
            text: 'Take Skill Test',
            onPress: () => navigation.navigate('SkillTest'),
          },
          {
            text: 'Upload Certificates',
            onPress: () => navigation.navigate('UploadCertificates'),
          },
          {
            text: 'View Verified Skills',
            onPress: () => navigation.navigate('VerifiedSkills'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to verify skills.');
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

  const AvailableSkillCard = ({ item }: any) => (
    <TouchableOpacity
      style={[
        styles.skillCard,
        { backgroundColor: theme.colors.surface },
        selectedSkill?.id === item.id && styles.selectedSkill
      ]}
      onPress={() => setSelectedSkill(item)}
    >
      <View style={styles.skillHeader}>
        <Text style={[styles.skillTitle, { color: theme.colors.text }]}>
          {item.skill}
        </Text>
        <View style={styles.ratingContainer}>
          <Ionicons name="star" size={16} color={theme.colors.warning} />
          <Text style={[styles.ratingText, { color: theme.colors.textSecondary }]}>
            {item.rating}
          </Text>
        </View>
      </View>
      
      <Text style={[styles.skillCategory, { color: theme.colors.textSecondary }]}>
        {item.category}
      </Text>
      
      <Text style={[styles.skillProvider, { color: theme.colors.primary }]}>
        by {item.provider}
      </Text>
      
      <Text style={[styles.skillDescription, { color: theme.colors.textSecondary }]}>
        {item.description}
      </Text>
      
      <View style={styles.skillDetails}>
        <View style={styles.detailItem}>
          <Ionicons name="cash" size={16} color={theme.colors.success} />
          <Text style={[styles.detailText, { color: theme.colors.textSecondary }]}>
            ₹{item.hourlyRate}/hour
          </Text>
        </View>
        
        <View style={styles.detailItem}>
          <Ionicons name="time" size={16} color={theme.colors.primary} />
          <Text style={[styles.detailText, { color: theme.colors.textSecondary }]}>
            {item.experience}
          </Text>
        </View>
      </View>
      
      <View style={styles.skillInfo}>
        <View style={styles.infoItem}>
          <Ionicons name="location" size={16} color={theme.colors.textSecondary} />
          <Text style={[styles.infoText, { color: theme.colors.textSecondary }]}>
            {item.location}
          </Text>
        </View>
        
        <View style={styles.infoItem}>
          <Ionicons name="calendar" size={16} color={theme.colors.textSecondary} />
          <Text style={[styles.infoText, { color: theme.colors.textSecondary }]}>
            {item.availability}
          </Text>
        </View>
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

  const SkillRequestCard = ({ item }: any) => (
    <View style={[styles.requestCard, { backgroundColor: theme.colors.surface }]}>
      <View style={styles.requestHeader}>
        <Text style={[styles.requestTitle, { color: theme.colors.text }]}>
          {item.skill}
        </Text>
        <View style={[styles.urgencyBadge, { 
          backgroundColor: item.urgency === 'High' ? theme.colors.error :
                         item.urgency === 'Medium' ? theme.colors.warning :
                         theme.colors.primary
        }]}>
          <Text style={styles.urgencyText}>{item.urgency}</Text>
        </View>
      </View>
      
      <Text style={[styles.requestRequester, { color: theme.colors.primary }]}>
        by {item.requester}
      </Text>
      
      <Text style={[styles.requestDescription, { color: theme.colors.textSecondary }]}>
        {item.description}
      </Text>
      
      <View style={styles.requestDetails}>
        <View style={styles.detailItem}>
          <Ionicons name="cash" size={16} color={theme.colors.success} />
          <Text style={[styles.detailText, { color: theme.colors.textSecondary }]}>
            Budget: {item.budget}
          </Text>
        </View>
        
        <View style={styles.detailItem}>
          <Ionicons name="time" size={16} color={theme.colors.primary} />
          <Text style={[styles.detailText, { color: theme.colors.textSecondary }]}>
            Timeline: {item.timeline}
          </Text>
        </View>
      </View>
      
      <View style={styles.requestLocation}>
        <Ionicons name="location" size={16} color={theme.colors.textSecondary} />
        <Text style={[styles.locationText, { color: theme.colors.textSecondary }]}>
          {item.location}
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
          Skill Sharing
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
          🎤 Say: "Offer skill", "Learn skill", "Find mentor", or "Request skill"
        </Text>
      </View>

      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Available Skills */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🎯 Available Skills
          </Text>
          <FlatList
            data={availableSkills}
            renderItem={({ item }) => <AvailableSkillCard item={item} />}
            keyExtractor={(item) => item.id}
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.skillsList}
          />
        </View>

        {/* Skill Requests */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            📝 Skill Requests
          </Text>
          <FlatList
            data={skillRequests}
            renderItem={({ item }) => <SkillRequestCard item={item} />}
            keyExtractor={(item) => item.id}
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.requestsList}
          />
        </View>

        {/* Learning Programs */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🎓 Learning Programs
          </Text>
          <View style={styles.programsContainer}>
            {learningPrograms.map((program) => (
              <View key={program.id} style={[styles.programCard, { backgroundColor: theme.colors.surface }]}>
                <Text style={[styles.programTitle, { color: theme.colors.text }]}>
                  {program.program}
                </Text>
                
                <Text style={[styles.programProvider, { color: theme.colors.primary }]}>
                  by {program.provider}
                </Text>
                
                <View style={styles.programDetails}>
                  <View style={styles.detailItem}>
                    <Ionicons name="time" size={16} color={theme.colors.primary} />
                    <Text style={[styles.detailText, { color: theme.colors.textSecondary }]}>
                      {program.duration}
                    </Text>
                  </View>
                  
                  <View style={styles.detailItem}>
                    <Ionicons name="cash" size={16} color={theme.colors.success} />
                    <Text style={[styles.detailText, { color: theme.colors.textSecondary }]}>
                      {program.cost}
                    </Text>
                  </View>
                </View>
                
                <View style={styles.programSkills}>
                  <Text style={[styles.skillsLabel, { color: theme.colors.textSecondary }]}>
                    Skills:
                  </Text>
                  {program.skills.map((skill: string, index: number) => (
                    <Text key={index} style={[styles.skillText, { color: theme.colors.textSecondary }]}>
                      • {skill}
                    </Text>
                  ))}
                </View>
                
                <View style={styles.programStats}>
                  <View style={styles.statItem}>
                    <Ionicons name="people" size={16} color={theme.colors.primary} />
                    <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
                      {program.participants} enrolled
                    </Text>
                  </View>
                  
                  <View style={styles.statItem}>
                    <Ionicons name="trending-up" size={16} color={theme.colors.success} />
                    <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
                      {program.jobPlacement} placement
                    </Text>
                  </View>
                </View>
                
                <View style={[styles.statusBadge, { backgroundColor: theme.colors.success }]}>
                  <Text style={styles.statusText}>{program.status}</Text>
                </View>
              </View>
            ))}
          </View>
        </View>

        {/* Skill Sharing Actions */}
        <View style={styles.skillActions}>
          <TouchableOpacity
            style={[styles.skillActionButton, { backgroundColor: theme.colors.primary }]}
            onPress={offerSkill}
          >
            <Ionicons name="add-circle" size={24} color="white" />
            <Text style={styles.skillActionText}>Offer Skill</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.skillActionButton, { backgroundColor: theme.colors.success }]}
            onPress={learnSkill}
          >
            <Ionicons name="school" size={24} color="white" />
            <Text style={styles.skillActionText}>Learn Skill</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.skillActionButton, { backgroundColor: theme.colors.warning }]}
            onPress={findMentor}
          >
            <Ionicons name="people" size={24} color="white" />
            <Text style={styles.skillActionText}>Find Mentor</Text>
          </TouchableOpacity>
        </View>

        {/* Skill Sharing Features Info */}
        <View style={[styles.skillFeatures, { backgroundColor: theme.colors.surface }]}>
          <Text style={[styles.featuresTitle, { color: theme.colors.text }]}>
            🚀 Skill Sharing Features
          </Text>
          <View style={styles.featuresList}>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Offer and monetize your skills
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Find mentors and experts
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Join structured learning programs
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Request specific skills you need
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Skill verification and certification
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Community-based learning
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
  skillsList: {
    paddingHorizontal: 20,
  },
  skillCard: {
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
  selectedSkill: {
    borderWidth: 2,
    borderColor: '#3B82F6',
  },
  skillHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  skillTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    flex: 1,
  },
  ratingContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  ratingText: {
    fontSize: 14,
    fontWeight: 'bold',
    marginLeft: 4,
  },
  skillCategory: {
    fontSize: 12,
    marginBottom: 4,
  },
  skillProvider: {
    fontSize: 14,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  skillDescription: {
    fontSize: 14,
    lineHeight: 20,
    marginBottom: 10,
  },
  skillDetails: {
    marginBottom: 8,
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
  skillInfo: {
    marginBottom: 8,
  },
  infoItem: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  infoText: {
    fontSize: 12,
    marginLeft: 4,
  },
  verifiedBadge: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  verifiedText: {
    fontSize: 10,
    fontWeight: 'bold',
    marginLeft: 4,
  },
  requestsList: {
    paddingHorizontal: 20,
  },
  requestCard: {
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
  requestHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  requestTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    flex: 1,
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
  requestRequester: {
    fontSize: 14,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  requestDescription: {
    fontSize: 14,
    lineHeight: 20,
    marginBottom: 10,
  },
  requestDetails: {
    marginBottom: 8,
  },
  requestLocation: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  locationText: {
    fontSize: 12,
    marginLeft: 4,
  },
  programsContainer: {
    paddingHorizontal: 20,
  },
  programCard: {
    marginBottom: 15,
    padding: 15,
    borderRadius: 12,
  },
  programTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  programProvider: {
    fontSize: 14,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  programDetails: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 10,
  },
  programSkills: {
    marginBottom: 10,
  },
  skillsLabel: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  skillText: {
    fontSize: 12,
    lineHeight: 16,
  },
  programStats: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  statItem: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  statText: {
    fontSize: 10,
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
  skillActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 20,
    backgroundColor: 'white',
  },
  skillActionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 15,
    paddingVertical: 10,
    borderRadius: 20,
    minWidth: 100,
  },
  skillActionText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  skillFeatures: {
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

export default SkillSharingScreen; 
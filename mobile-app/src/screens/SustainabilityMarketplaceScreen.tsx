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

const SustainabilityMarketplaceScreen = ({ navigation }: any) => {
  const [sustainableItems, setSustainableItems] = useState<any[]>([]);
  const [recyclingPrograms, setRecyclingPrograms] = useState<any[]>([]);
  const [ecoProjects, setEcoProjects] = useState<any[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [selectedItem, setSelectedItem] = useState<any>(null);
  const [carbonFootprint, setCarbonFootprint] = useState(0);
  
  const { startVoiceRecognition, stopVoiceRecognition, speakText } = useVoice();
  const { user } = useAuth();
  const { theme } = useTheme();

  useEffect(() => {
    loadSustainabilityData();
  }, []);

  // 🚀 WOW FEATURE 1: Sustainable Marketplace
  const loadSustainabilityData = async () => {
    try {
      const mockSustainableItems = [
        {
          id: '1',
          title: 'Solar Panel System',
          category: 'Renewable Energy',
          price: 45000,
          carbonSaved: 2.5, // tons per year
          description: 'Complete 5kW solar panel system with inverter',
          location: 'Mumbai',
          seller: 'Green Energy Solutions',
          verified: true,
          impact: 'High',
          features: ['5kW Capacity', '25-year warranty', 'Net metering'],
        },
        {
          id: '2',
          title: 'Electric Vehicle Charger',
          category: 'EV Infrastructure',
          price: 15000,
          carbonSaved: 1.8,
          description: 'Level 2 EV charger for home installation',
          location: 'Pune',
          seller: 'EV Charging Co.',
          verified: true,
          impact: 'Medium',
          features: ['7.4kW Output', 'Smart charging', 'App control'],
        },
        {
          id: '3',
          title: 'Composting System',
          category: 'Waste Management',
          price: 2500,
          carbonSaved: 0.3,
          description: 'Home composting system for organic waste',
          location: 'Bangalore',
          seller: 'Eco Compost',
          verified: false,
          impact: 'Medium',
          features: ['50L capacity', 'Odor-free', 'Easy maintenance'],
        },
      ];
      
      setSustainableItems(mockSustainableItems);
      
      const mockRecyclingPrograms = [
        {
          id: '1',
          program: 'E-Waste Recycling',
          location: 'Mumbai',
          items: ['Mobile Phones', 'Laptops', 'Batteries', 'Chargers'],
          reward: '₹50-₹500 per item',
          participants: 1250,
          totalRecycled: 8500,
          status: 'Active',
        },
        {
          id: '2',
          program: 'Plastic Waste Collection',
          location: 'Delhi',
          items: ['PET Bottles', 'Plastic Bags', 'Containers'],
          reward: '₹20 per kg',
          participants: 890,
          totalRecycled: 12500,
          status: 'Active',
        },
        {
          id: '3',
          program: 'Paper Recycling',
          location: 'Chennai',
          items: ['Newspapers', 'Cardboard', 'Books', 'Magazines'],
          reward: '₹15 per kg',
          participants: 650,
          totalRecycled: 8900,
          status: 'Active',
        },
      ];
      
      setRecyclingPrograms(mockRecyclingPrograms);
      
      const mockEcoProjects = [
        {
          id: '1',
          project: 'Community Garden',
          location: 'Andheri West, Mumbai',
          participants: 45,
          impact: 'High',
          description: 'Urban farming project to grow organic vegetables',
          needs: ['Seeds', 'Garden Tools', 'Volunteers', 'Water System'],
          progress: 75,
        },
        {
          id: '2',
          project: 'Tree Plantation Drive',
          location: 'Thane, Mumbai',
          participants: 120,
          impact: 'High',
          description: 'Planting 1000 trees in urban areas',
          needs: ['Saplings', 'Planting Tools', 'Volunteers', 'Water'],
          progress: 60,
        },
        {
          id: '3',
          project: 'Solar Street Lights',
          location: 'Pune',
          participants: 25,
          impact: 'Medium',
          description: 'Installing solar-powered street lights',
          needs: ['Solar Panels', 'LED Lights', 'Installers', 'Funding'],
          progress: 40,
        },
      ];
      
      setEcoProjects(mockEcoProjects);
      
      // Calculate user's carbon footprint
      setCarbonFootprint(calculateCarbonFootprint());
      
      await speakText('Sustainability marketplace ready. Say "recycle items", "join eco project", or "calculate footprint".');
      
    } catch (error) {
      Alert.alert('Sustainability Error', 'Failed to load sustainability data.');
    }
  };

  // 🚀 WOW FEATURE 2: Voice-Controlled Sustainability
  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('recycle') || lowerCommand.includes('waste')) {
      await recycleItems();
    } else if (lowerCommand.includes('eco') || lowerCommand.includes('project')) {
      await joinEcoProject();
    } else if (lowerCommand.includes('footprint') || lowerCommand.includes('carbon')) {
      await calculateCarbonFootprint();
    } else if (lowerCommand.includes('solar') || lowerCommand.includes('energy')) {
      await renewableEnergy();
    } else if (lowerCommand.includes('compost') || lowerCommand.includes('organic')) {
      await organicWaste();
    } else if (lowerCommand.includes('plant') || lowerCommand.includes('tree')) {
      await treePlantation();
    } else {
      await speakText('Say "recycle items", "join eco project", "calculate footprint", or "renewable energy".');
    }
  };

  // 🚀 WOW FEATURE 3: Recycling Program
  const recycleItems = async () => {
    try {
      Alert.alert(
        '♻️ Recycling Program',
        'Recycle your items and earn rewards:',
        [
          {
            text: 'E-Waste Recycling',
            onPress: () => navigation.navigate('EWasteRecycling'),
          },
          {
            text: 'Plastic Waste',
            onPress: () => navigation.navigate('PlasticRecycling'),
          },
          {
            text: 'Paper Recycling',
            onPress: () => navigation.navigate('PaperRecycling'),
          },
          {
            text: 'Metal Recycling',
            onPress: () => navigation.navigate('MetalRecycling'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access recycling program.');
    }
  };

  // 🚀 WOW FEATURE 4: Eco Project Participation
  const joinEcoProject = async () => {
    try {
      Alert.alert(
        '🌱 Join Eco Project',
        'Participate in environmental projects:',
        [
          {
            text: 'Community Garden',
            onPress: () => navigation.navigate('CommunityGarden'),
          },
          {
            text: 'Tree Plantation',
            onPress: () => navigation.navigate('TreePlantation'),
          },
          {
            text: 'Solar Installation',
            onPress: () => navigation.navigate('SolarInstallation'),
          },
          {
            text: 'Beach Cleanup',
            onPress: () => navigation.navigate('BeachCleanup'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access eco projects.');
    }
  };

  // 🚀 WOW FEATURE 5: Carbon Footprint Calculator
  const calculateCarbonFootprint = () => {
    try {
      // Simulate carbon footprint calculation
      const footprint = Math.floor(Math.random() * 5) + 2; // 2-7 tons
      setCarbonFootprint(footprint);
      
      Alert.alert(
        '🌍 Carbon Footprint',
        `Your current carbon footprint: ${footprint} tons CO2/year\n\nTo reduce your footprint:\n• Use public transport\n• Switch to renewable energy\n• Reduce meat consumption\n• Recycle more`,
        [
          {
            text: 'Get Tips',
            onPress: () => navigation.navigate('CarbonReductionTips'),
          },
          {
            text: 'Offset Carbon',
            onPress: () => navigation.navigate('CarbonOffset'),
          },
          {
            text: 'OK',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to calculate carbon footprint.');
    }
  };

  // 🚀 WOW FEATURE 6: Renewable Energy Solutions
  const renewableEnergy = async () => {
    try {
      Alert.alert(
        '☀️ Renewable Energy',
        'Switch to clean energy solutions:',
        [
          {
            text: 'Solar Panels',
            onPress: () => navigation.navigate('SolarPanels'),
          },
          {
            text: 'Wind Energy',
            onPress: () => navigation.navigate('WindEnergy'),
          },
          {
            text: 'EV Charging',
            onPress: () => navigation.navigate('EVCharging'),
          },
          {
            text: 'Energy Audit',
            onPress: () => navigation.navigate('EnergyAudit'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access renewable energy options.');
    }
  };

  // 🚀 WOW FEATURE 7: Organic Waste Management
  const organicWaste = async () => {
    try {
      Alert.alert(
        '🌿 Organic Waste Management',
        'Manage your organic waste sustainably:',
        [
          {
            text: 'Composting',
            onPress: () => navigation.navigate('CompostingGuide'),
          },
          {
            text: 'Vermicomposting',
            onPress: () => navigation.navigate('Vermicomposting'),
          },
          {
            text: 'Organic Fertilizer',
            onPress: () => navigation.navigate('OrganicFertilizer'),
          },
          {
            text: 'Food Waste Collection',
            onPress: () => navigation.navigate('FoodWasteCollection'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access organic waste options.');
    }
  };

  // 🚀 WOW FEATURE 8: Tree Plantation Drive
  const treePlantation = async () => {
    try {
      Alert.alert(
        '🌳 Tree Plantation Drive',
        'Join tree plantation initiatives:',
        [
          {
            text: 'Plant a Tree',
            onPress: () => navigation.navigate('PlantTree'),
          },
          {
            text: 'Adopt a Tree',
            onPress: () => navigation.navigate('AdoptTree'),
          },
          {
            text: 'Tree Care',
            onPress: () => navigation.navigate('TreeCare'),
          },
          {
            text: 'Forest Conservation',
            onPress: () => navigation.navigate('ForestConservation'),
          },
          {
            text: 'Cancel',
            style: 'cancel',
          },
        ]
      );
    } catch (error) {
      Alert.alert('Error', 'Failed to access tree plantation options.');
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

  const SustainableItemCard = ({ item }: any) => (
    <TouchableOpacity
      style={[
        styles.sustainableCard,
        { backgroundColor: theme.colors.surface },
        selectedItem?.id === item.id && styles.selectedSustainable
      ]}
      onPress={() => setSelectedItem(item)}
    >
      <View style={styles.sustainableHeader}>
        <Text style={[styles.sustainableTitle, { color: theme.colors.text }]}>
          {item.title}
        </Text>
        <View style={[styles.impactBadge, { 
          backgroundColor: item.impact === 'High' ? theme.colors.success :
                         item.impact === 'Medium' ? theme.colors.warning :
                         theme.colors.primary
        }]}>
          <Text style={styles.impactText}>{item.impact} Impact</Text>
        </View>
      </View>
      
      <Text style={[styles.sustainableCategory, { color: theme.colors.textSecondary }]}>
        {item.category}
      </Text>
      
      <Text style={[styles.sustainablePrice, { color: theme.colors.primary }]}>
        ₹{item.price.toLocaleString()}
      </Text>
      
      <View style={styles.carbonInfo}>
        <Ionicons name="leaf" size={16} color={theme.colors.success} />
        <Text style={[styles.carbonText, { color: theme.colors.success }]}>
          Saves {item.carbonSaved} tons CO2/year
        </Text>
      </View>
      
      <Text style={[styles.sustainableDescription, { color: theme.colors.textSecondary }]}>
        {item.description}
      </Text>
      
      <View style={styles.sustainableFeatures}>
        {item.features.map((feature: string, index: number) => (
          <Text key={index} style={[styles.featureText, { color: theme.colors.textSecondary }]}>
            • {feature}
          </Text>
        ))}
      </View>
      
      <View style={styles.sellerInfo}>
        <Text style={[styles.sellerText, { color: theme.colors.textSecondary }]}>
          Seller: {item.seller}
        </Text>
        {item.verified && (
          <View style={styles.verifiedBadge}>
            <Ionicons name="checkmark-circle" size={12} color={theme.colors.success} />
            <Text style={[styles.verifiedText, { color: theme.colors.success }]}>
              Verified
            </Text>
          </View>
        )}
      </View>
    </TouchableOpacity>
  );

  const RecyclingProgramCard = ({ item }: any) => (
    <View style={[styles.recyclingCard, { backgroundColor: theme.colors.surface }]}>
      <View style={styles.recyclingHeader}>
        <Text style={[styles.recyclingTitle, { color: theme.colors.text }]}>
          {item.program}
        </Text>
        <View style={[styles.statusBadge, { backgroundColor: theme.colors.success }]}>
          <Text style={styles.statusText}>{item.status}</Text>
        </View>
      </View>
      
      <Text style={[styles.recyclingLocation, { color: theme.colors.textSecondary }]}>
        📍 {item.location}
      </Text>
      
      <View style={styles.recyclingItems}>
        <Text style={[styles.itemsLabel, { color: theme.colors.textSecondary }]}>
          Items Accepted:
        </Text>
        {item.items.map((item: string, index: number) => (
          <Text key={index} style={[styles.itemText, { color: theme.colors.textSecondary }]}>
            • {item}
          </Text>
        ))}
      </View>
      
      <Text style={[styles.rewardText, { color: theme.colors.success }]}>
        💰 Reward: {item.reward}
      </Text>
      
      <View style={styles.recyclingStats}>
        <View style={styles.statItem}>
          <Ionicons name="people" size={16} color={theme.colors.primary} />
          <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
            {item.participants} participants
          </Text>
        </View>
        
        <View style={styles.statItem}>
          <Ionicons name="reload" size={16} color={theme.colors.success} />
          <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
            {item.totalRecycled} items recycled
          </Text>
        </View>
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
          Sustainability Marketplace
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
          🎤 Say: "Recycle items", "Join eco project", "Calculate footprint", or "Renewable energy"
        </Text>
      </View>

      {/* Carbon Footprint Display */}
      <View style={[styles.carbonFootprint, { backgroundColor: theme.colors.surface }]}>
        <Text style={[styles.footprintLabel, { color: theme.colors.text }]}>
          Your Carbon Footprint: {carbonFootprint} tons CO2/year
        </Text>
        <View style={[styles.footprintBar, { backgroundColor: theme.colors.background }]}>
          <View 
            style={[
              styles.footprintFill, 
              { 
                backgroundColor: carbonFootprint < 3 ? theme.colors.success :
                               carbonFootprint < 5 ? theme.colors.warning :
                               theme.colors.error,
                width: `${Math.min(carbonFootprint * 10, 100)}%` 
              }
            ]} 
          />
        </View>
      </View>

      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Sustainable Items */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🌱 Sustainable Items
          </Text>
          <FlatList
            data={sustainableItems}
            renderItem={({ item }) => <SustainableItemCard item={item} />}
            keyExtractor={(item) => item.id}
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.sustainableList}
          />
        </View>

        {/* Recycling Programs */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            ♻️ Recycling Programs
          </Text>
          <FlatList
            data={recyclingPrograms}
            renderItem={({ item }) => <RecyclingProgramCard item={item} />}
            keyExtractor={(item) => item.id}
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.recyclingList}
          />
        </View>

        {/* Eco Projects */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            🌿 Eco Projects
          </Text>
          <View style={styles.projectsContainer}>
            {ecoProjects.map((project) => (
              <View key={project.id} style={[styles.projectCard, { backgroundColor: theme.colors.surface }]}>
                <Text style={[styles.projectTitle, { color: theme.colors.text }]}>
                  {project.project}
                </Text>
                
                <Text style={[styles.projectLocation, { color: theme.colors.textSecondary }]}>
                  📍 {project.location}
                </Text>
                
                <Text style={[styles.projectDescription, { color: theme.colors.textSecondary }]}>
                  {project.description}
                </Text>
                
                <View style={styles.projectNeeds}>
                  <Text style={[styles.needsLabel, { color: theme.colors.textSecondary }]}>
                    Needs:
                  </Text>
                  {project.needs.map((need: string, index: number) => (
                    <Text key={index} style={[styles.needText, { color: theme.colors.textSecondary }]}>
                      • {need}
                    </Text>
                  ))}
                </View>
                
                <View style={styles.projectStats}>
                  <View style={styles.statItem}>
                    <Ionicons name="people" size={16} color={theme.colors.primary} />
                    <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
                      {project.participants} participants
                    </Text>
                  </View>
                  
                  <View style={styles.statItem}>
                    <Ionicons name="trending-up" size={16} color={theme.colors.success} />
                    <Text style={[styles.statText, { color: theme.colors.textSecondary }]}>
                      {project.progress}% complete
                    </Text>
                  </View>
                </View>
                
                <View style={[styles.impactBadge, { 
                  backgroundColor: project.impact === 'High' ? theme.colors.success :
                                 project.impact === 'Medium' ? theme.colors.warning :
                                 theme.colors.primary
                }]}>
                  <Text style={styles.impactText}>{project.impact} Impact</Text>
                </View>
              </View>
            ))}
          </View>
        </View>

        {/* Sustainability Actions */}
        <View style={styles.sustainabilityActions}>
          <TouchableOpacity
            style={[styles.sustainabilityActionButton, { backgroundColor: theme.colors.success }]}
            onPress={recycleItems}
          >
            <Ionicons name="reload" size={24} color="white" />
            <Text style={styles.sustainabilityActionText}>Recycle</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.sustainabilityActionButton, { backgroundColor: theme.colors.primary }]}
            onPress={joinEcoProject}
          >
            <Ionicons name="leaf" size={24} color="white" />
            <Text style={styles.sustainabilityActionText}>Eco Projects</Text>
          </TouchableOpacity>
          
          <TouchableOpacity
            style={[styles.sustainabilityActionButton, { backgroundColor: theme.colors.warning }]}
            onPress={calculateCarbonFootprint}
          >
            <Ionicons name="analytics" size={24} color="white" />
            <Text style={styles.sustainabilityActionText}>Footprint</Text>
          </TouchableOpacity>
        </View>

        {/* Sustainability Features Info */}
        <View style={[styles.sustainabilityFeatures, { backgroundColor: theme.colors.surface }]}>
          <Text style={[styles.featuresTitle, { color: theme.colors.text }]}>
            🚀 Sustainability Features
          </Text>
          <View style={styles.featuresList}>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Carbon footprint tracking and reduction
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Recycling programs with rewards
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Community eco projects
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Renewable energy solutions
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Sustainable product marketplace
            </Text>
            <Text style={[styles.feature, { color: theme.colors.textSecondary }]}>
              • Organic waste management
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
  carbonFootprint: {
    margin: 20,
    padding: 15,
    borderRadius: 10,
  },
  footprintLabel: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 10,
  },
  footprintBar: {
    height: 8,
    borderRadius: 4,
    overflow: 'hidden',
  },
  footprintFill: {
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
  sustainableList: {
    paddingHorizontal: 20,
  },
  sustainableCard: {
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
  selectedSustainable: {
    borderWidth: 2,
    borderColor: '#10B981',
  },
  sustainableHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  sustainableTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    flex: 1,
  },
  impactBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  impactText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  sustainableCategory: {
    fontSize: 12,
    marginBottom: 8,
  },
  sustainablePrice: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  carbonInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
  },
  carbonText: {
    fontSize: 14,
    fontWeight: 'bold',
    marginLeft: 4,
  },
  sustainableDescription: {
    fontSize: 14,
    lineHeight: 20,
    marginBottom: 10,
  },
  sustainableFeatures: {
    marginBottom: 10,
  },
  featureText: {
    fontSize: 12,
    lineHeight: 16,
  },
  sellerInfo: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  sellerText: {
    fontSize: 12,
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
  recyclingList: {
    paddingHorizontal: 20,
  },
  recyclingCard: {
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
  recyclingHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  recyclingTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    flex: 1,
  },
  statusBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  statusText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  recyclingLocation: {
    fontSize: 12,
    marginBottom: 8,
  },
  recyclingItems: {
    marginBottom: 8,
  },
  itemsLabel: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  itemText: {
    fontSize: 10,
    lineHeight: 14,
  },
  rewardText: {
    fontSize: 14,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  recyclingStats: {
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
  projectsContainer: {
    paddingHorizontal: 20,
  },
  projectCard: {
    marginBottom: 15,
    padding: 15,
    borderRadius: 12,
  },
  projectTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  projectLocation: {
    fontSize: 12,
    marginBottom: 8,
  },
  projectDescription: {
    fontSize: 14,
    lineHeight: 20,
    marginBottom: 10,
  },
  projectNeeds: {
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
  projectStats: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  sustainabilityActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 20,
    backgroundColor: 'white',
  },
  sustainabilityActionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 15,
    paddingVertical: 10,
    borderRadius: 20,
    minWidth: 100,
  },
  sustainabilityActionText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
    marginLeft: 5,
  },
  sustainabilityFeatures: {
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

export default SustainabilityMarketplaceScreen; 
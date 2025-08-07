import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Button,
  useToast,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Badge,
  Avatar,
  Spinner,
  Progress,
  useColorModeValue,
  Flex,
  Icon,
  Divider,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  SimpleGrid,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  useDisclosure,
  List,
  ListItem,
  ListIcon,
  Input,
  Textarea,
  Select,
  Radio,
  RadioGroup,
  Stack,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
  Container,
  Checkbox,
  CheckboxGroup,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Slider,
  SliderTrack,
  SliderFilledTrack,
  SliderThumb,
  SliderMark,
  Tooltip,
} from '@chakra-ui/react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  FaHeartbeat,
  FaUserMd,
  FaBrain,
  FaCheck,
  FaArrowRight,
  FaArrowLeft,
  FaMicrophone,
  FaMicrophoneSlash,
  FaCamera,
  FaImage,
  FaClock,
  FaThermometerHalf,
  FaExclamationTriangle,
  FaInfoCircle,
  FaStar,
  FaCrown,
  FaGift,
  FaVrCardboard,
  FaRobot,
  FaShieldAlt,
  FaChartLine,
  FaUser,
  FaPhone,
  FaCalendar,
  FaMapMarkerAlt,
  FaLanguage,
  FaFileAlt,
  FaCheckCircle,
} from 'react-icons/fa';
import { FiGlobe } from 'react-icons/fi';
import { SymptomAnalysis } from '../types';
import { VoiceService } from '../services/voiceService';
import { useLanguage } from './LanguageContext';
import InteractiveBodyDiagram from './InteractiveBodyDiagram';
import SeveritySlider from './SeveritySlider';
import './EnhancedSymptomAnalysis.css';

interface EnhancedSymptomAnalysisProps {
  onBack?: () => void;
  onSymptomAnalyzed?: (analysis: SymptomAnalysis) => void;
}

interface Doctor {
  id: string;
  name: string;
  specialty: string;
  avatar: string;
  expertise: string[];
  rating: number;
  experience: string;
  availability: 'online' | 'offline' | 'busy';
  languages: string[];
  consultationFee: number;
  isVerified: boolean;
  isPremium: boolean;
}

const MotionBox = motion(Box);

const EnhancedSymptomAnalysis: React.FC<EnhancedSymptomAnalysisProps> = ({ onBack, onSymptomAnalyzed }) => {
  const { language } = useLanguage();
  const [currentStep, setCurrentStep] = useState(1);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisComplete, setAnalysisComplete] = useState(false);
  const [symptomAnalysis, setSymptomAnalysis] = useState<SymptomAnalysis | null>(null);
  const [recommendedDoctors, setRecommendedDoctors] = useState<Doctor[]>([]);
  const [showPremiumPrompt, setShowPremiumPrompt] = useState(false);
  
  const toast = useToast();
  const voiceService = new VoiceService();
  const { isOpen: isPremiumModalOpen, onOpen: onPremiumModalOpen, onClose: onPremiumModalClose } = useDisclosure();

  const bgGradient = useColorModeValue(
    'linear(to-br, blue.50, purple.50, pink.50, orange.50)',
    'linear(to-br, gray.900, blue.900, purple.900, orange.900)'
  );
  const cardBg = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedText = useColorModeValue('gray.600', 'gray.400');
  const primaryGradient = useColorModeValue(
    'linear(135deg, blue.500, purple.600, pink.500)',
    'linear(135deg, blue.400, purple.500, pink.400)'
  );
  const accentGradient = useColorModeValue(
    'linear(135deg, teal.500, cyan.400)',
    'linear(135deg, teal.400, cyan.300)'
  );

  // Form data
  const [formData, setFormData] = useState({
    symptoms: '',
    duration: '',
    severity: '',
    age: '',
    gender: '',
    medicalHistory: '',
    currentMedications: '',
    allergies: '',
    lifestyle: '',
    stressLevel: '',
    painLevel: 0,
    sleepQuality: '',
    exerciseFrequency: '',
    dietaryHabits: '',
    smokingStatus: '',
    alcoholConsumption: '',
    familyHistory: '',
    recentTravel: '',
    occupationalHazards: '',
    mentalHealthStatus: '',
  });

  // Interactive elements state
  const [selectedBodyParts, setSelectedBodyParts] = useState<string[]>([]);
  const [symptomSeverities, setSymptomSeverities] = useState<Record<string, number>>({
    pain: 0,
    discomfort: 0,
    fatigue: 0,
    nausea: 0,
    anxiety: 0,
  });
  const [progressTracking, setProgressTracking] = useState<{
    timeline: Array<{ date: Date; severity: number; notes: string }>;
    triggers: string[];
    relievingFactors: string[];
  }>({
    timeline: [],
    triggers: [],
    relievingFactors: [],
  });

  // AI Response Customization Settings
  const [aiPersonality, setAiPersonality] = useState<'professional' | 'empathetic' | 'detailed' | 'concise'>('empathetic');
  const [medicalExpertiseLevel, setMedicalExpertiseLevel] = useState<'basic' | 'intermediate' | 'advanced'>('intermediate');
  const [responseStyle, setResponseStyle] = useState<'conversational' | 'clinical' | 'educational'>('conversational');
  const [urgencyThreshold, setUrgencyThreshold] = useState<'low' | 'medium' | 'high'>('medium');

  const steps = [
    { id: 1, title: 'Symptom Assessment', description: 'Describe your symptoms in detail', icon: FaThermometerHalf, color: 'red' },
    { id: 2, title: 'Health Profile', description: 'Complete your health background', icon: FaUser, color: 'blue' },
    { id: 3, title: 'AI Analysis', description: 'Advanced AI medical analysis', icon: FaBrain, color: 'purple' },
    { id: 4, title: 'Results & Insights', description: 'View comprehensive analysis', icon: FaChartLine, color: 'green' },
    { id: 5, title: 'Expert Matching', description: 'Connect with specialists', icon: FaUserMd, color: 'orange' },
  ];

  const availableDoctors: Doctor[] = [
    {
      id: '1',
      name: 'Dr. Sarah Chen',
      specialty: 'Cardiovascular Surgery',
      avatar: '👩‍⚕️',
      expertise: ['Heart Surgery', 'Cardiac Imaging', 'Minimally Invasive Procedures', 'Robotic Surgery'],
      rating: 4.9,
      experience: '15 years',
      availability: 'online',
      languages: ['English', 'Mandarin', 'Spanish'],
      consultationFee: 250,
      isVerified: true,
      isPremium: true
    },
    {
      id: '2',
      name: 'Dr. Marcus Rodriguez',
      specialty: 'Neurology',
      avatar: '👨‍⚕️',
      expertise: ['Brain Surgery', 'Neurological Disorders', 'AI-Assisted Diagnostics', 'Deep Brain Stimulation'],
      rating: 4.8,
      experience: '12 years',
      availability: 'online',
      languages: ['English', 'Spanish', 'Portuguese'],
      consultationFee: 200,
      isVerified: true,
      isPremium: true
    },
    {
      id: '3',
      name: 'Dr. Aisha Patel',
      specialty: 'Orthopedic Surgery',
      avatar: '👩‍⚕️',
      expertise: ['Joint Replacement', 'Sports Medicine', '3D Surgical Planning', 'Arthroscopic Surgery'],
      rating: 4.9,
      experience: '18 years',
      availability: 'busy',
      languages: ['English', 'Hindi', 'Gujarati'],
      consultationFee: 220,
      isVerified: true,
      isPremium: true
    },
    {
      id: '4',
      name: 'Dr. James Wilson',
      specialty: 'Oncology',
      avatar: '👨‍⚕️',
      expertise: ['Cancer Treatment', 'Radiation Therapy', 'Chemotherapy', 'Immunotherapy'],
      rating: 4.7,
      experience: '20 years',
      availability: 'online',
      languages: ['English', 'French'],
      consultationFee: 300,
      isVerified: true,
      isPremium: true
    }
  ];

  const handleInputChange = (field: string, value: string | number) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleBodyPartSelect = (partId: string) => {
    setSelectedBodyParts(prev => [...prev, partId]);
  };

  const handleBodyPartDeselect = (partId: string) => {
    setSelectedBodyParts(prev => prev.filter(id => id !== partId));
  };

  const handleSeverityChange = (symptomType: string, value: number) => {
    setSymptomSeverities(prev => ({ ...prev, [symptomType]: value }));
  };

  const handleNext = () => {
    if (currentStep < steps.length) {
      if (currentStep === 2) {
        // Start analysis
        setIsAnalyzing(true);
        setTimeout(() => {
          const mockAnalysis: SymptomAnalysis = {
            id: Date.now().toString(),
            symptoms: formData.symptoms.split(',').map(s => s.trim()),
            analysis: generatePersonalizedAnalysis(formData),
            recommendations: generateAdvancedRecommendations(formData),
            severity: determineSeverity(formData.symptoms),
            createdAt: new Date(),
          };
          setSymptomAnalysis(mockAnalysis);
          setRecommendedDoctors(availableDoctors);
          setIsAnalyzing(false);
          setCurrentStep(3);
        }, 3000);
      } else {
        setCurrentStep(currentStep + 1);
      }
    }
  };

  const handleBack = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const determineSeverity = (symptoms: string): 'low' | 'medium' | 'high' | 'critical' => {
    const criticalKeywords = ['emergency', 'severe', 'unbearable', 'intense', 'sharp', 'chest pain', 'difficulty breathing', 'unconscious', 'bleeding heavily'];
    const highKeywords = ['bad', 'worse', 'concerning', 'worried', 'fever', 'persistent', 'worsening', 'significant'];
    const mediumKeywords = ['moderate', 'some', 'mild', 'headache', 'occasional', 'intermittent'];
    
    const lowerSymptoms = symptoms.toLowerCase();
    
    if (criticalKeywords.some(keyword => lowerSymptoms.includes(keyword))) return 'critical';
    if (highKeywords.some(keyword => lowerSymptoms.includes(keyword))) return 'high';
    if (mediumKeywords.some(keyword => lowerSymptoms.includes(keyword))) return 'medium';
    return 'low';
  };

  const generatePersonalizedAnalysis = (formData: any): string => {
    const severity = determineSeverity(formData.symptoms);
    const symptoms = formData.symptoms.split(',').map((s: string) => s.trim()).filter(Boolean);
    
    let analysis = '';
    
    // Personality-based response
    switch (aiPersonality) {
      case 'professional':
        analysis = `Clinical Assessment: Based on the reported symptoms (${symptoms.join(', ')}) and patient history, `;
        break;
      case 'empathetic':
        analysis = `I understand you're experiencing ${symptoms.join(', ')} and I want to help you understand what might be happening. `;
        break;
      case 'detailed':
        analysis = `Comprehensive Analysis: Your symptoms include ${symptoms.join(', ')}. Considering your age (${formData.age}), medical history, and current medications, `;
        break;
      case 'concise':
        analysis = `Summary: ${symptoms.join(', ')} - ${severity} severity. `;
        break;
    }
    
    // Add severity-specific content
    switch (severity) {
      case 'critical':
        analysis += responseStyle === 'clinical' 
          ? 'These symptoms require immediate medical evaluation due to potential serious underlying conditions.'
          : 'This is concerning and requires immediate medical attention. Please don\'t delay seeking care.';
        break;
      case 'high':
        analysis += responseStyle === 'clinical'
          ? 'These symptoms warrant prompt medical evaluation within 24-48 hours.'
          : 'These symptoms are concerning and you should see a healthcare provider soon.';
        break;
      case 'medium':
        analysis += responseStyle === 'clinical'
          ? 'These symptoms should be monitored and evaluated by a healthcare provider.'
          : 'These symptoms should be watched carefully and discussed with your doctor.';
        break;
      case 'low':
        analysis += responseStyle === 'clinical'
          ? 'These symptoms are generally mild but monitoring is recommended.'
          : 'These symptoms appear mild, but it\'s good to keep track of any changes.';
        break;
    }
    
    // Add contextual information based on form data
    if (formData.medicalHistory) {
      analysis += ` Given your medical history of ${formData.medicalHistory}, this adds important context to your current symptoms.`;
    }
    
    if (formData.currentMedications) {
      analysis += ` Your current medications (${formData.currentMedications}) may be relevant to these symptoms.`;
    }
    
    return analysis;
  };

  const generateAdvancedRecommendations = (formData: any): string[] => {
    const severity = determineSeverity(formData.symptoms);
    const recommendations = [];
    
    // Base recommendations by severity
    switch (severity) {
      case 'critical':
        recommendations.push('Seek immediate emergency medical care');
        recommendations.push('Call 911 or go to the nearest emergency room');
        recommendations.push('Do not drive yourself - have someone else drive or call an ambulance');
        break;
      case 'high':
        recommendations.push('Schedule an urgent appointment with your healthcare provider');
        recommendations.push('Monitor symptoms closely and seek immediate care if they worsen');
        recommendations.push('Avoid strenuous activities until evaluated');
        break;
      case 'medium':
        recommendations.push('Schedule an appointment with your healthcare provider within a week');
        recommendations.push('Keep a symptom diary to track changes');
        recommendations.push('Monitor for any worsening of symptoms');
        break;
      case 'low':
        recommendations.push('Monitor symptoms and contact your doctor if they persist or worsen');
        recommendations.push('Maintain healthy lifestyle habits');
        recommendations.push('Consider scheduling a routine check-up');
        break;
    }
    
    // Add lifestyle-specific recommendations
    if (formData.stressLevel === 'high') {
      recommendations.push('Consider stress management techniques such as meditation or counseling');
    }
    
    if (formData.sleepQuality === 'poor') {
      recommendations.push('Focus on improving sleep hygiene and getting adequate rest');
    }
    
    if (formData.exerciseFrequency === 'never') {
      recommendations.push('Gradually incorporate light physical activity as tolerated');
    }
    
    // Add medication-specific recommendations
    if (formData.currentMedications) {
      recommendations.push('Review your current medications with your healthcare provider');
    }
    
    return recommendations.slice(0, medicalExpertiseLevel === 'advanced' ? 6 : medicalExpertiseLevel === 'intermediate' ? 4 : 3);
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'red';
      case 'high': return 'orange';
      case 'medium': return 'yellow';
      case 'low': return 'green';
      default: return 'gray';
    }
  };

  const handlePremiumUpgrade = () => {
    onPremiumModalOpen();
  };

  const renderStepContent = () => {
    switch (currentStep) {
      case 1:
        return (
          <VStack spacing={8} align="stretch">
            <Box textAlign="center">
              <Icon as={FaThermometerHalf} boxSize={12} color="red.500" mb={4} />
              <Heading size="lg" color={textColor} mb={3} bgGradient={primaryGradient} bgClip="text">
                Enhanced Symptom Assessment
              </Heading>
              <Text color={mutedText} mb={6} fontSize="lg">
                Use our interactive tools to precisely describe your symptoms. Our AI will analyze your information to provide personalized insights.
              </Text>
            </Box>
            
            <Tabs variant="enclosed" colorScheme="blue">
              <TabList>
                <Tab>📝 Description</Tab>
                <Tab>🎯 Body Map</Tab>
                <Tab>📊 Severity</Tab>
                <Tab>⏱️ Timeline</Tab>
              </TabList>
              
              <TabPanels>
                {/* Description Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Text fontWeight="bold" color={textColor} mb={3} fontSize="md">
                        What symptoms are you experiencing? *
                      </Text>
                      <Textarea
                        placeholder="Describe your symptoms in detail (e.g., headache, fever, cough, fatigue, chest pain, nausea, dizziness...)"
                        value={formData.symptoms}
                        onChange={(e) => handleInputChange('symptoms', e.target.value)}
                        size="lg"
                        rows={4}
                        borderRadius="xl"
                        bg={useColorModeValue('gray.50', 'gray.700')}
                        borderColor={useColorModeValue('blue.200', 'blue.700')}
                        _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                        _hover={{ borderColor: 'blue.300' }}
                      />
                    </Box>

                    <SimpleGrid columns={{ base: 1, md: 2 }} spacing={6}>
                      <Box>
                        <Text fontWeight="bold" color={textColor} mb={3}>
                          Duration
                        </Text>
                        <Select
                          value={formData.duration}
                          onChange={(e) => handleInputChange('duration', e.target.value)}
                          borderRadius="xl"
                          bg={useColorModeValue('gray.50', 'gray.700')}
                          borderColor={useColorModeValue('blue.200', 'blue.700')}
                          _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                        >
                          <option value="">Select duration</option>
                          <option value="less-than-1-hour">Less than 1 hour</option>
                          <option value="1-6-hours">1-6 hours</option>
                          <option value="6-24-hours">6-24 hours</option>
                          <option value="1-3-days">1-3 days</option>
                          <option value="3-7-days">3-7 days</option>
                          <option value="1-2-weeks">1-2 weeks</option>
                          <option value="2-4-weeks">2-4 weeks</option>
                          <option value="more-than-1-month">More than 1 month</option>
                        </Select>
                      </Box>
                      
                      <Box>
                        <Text fontWeight="bold" color={textColor} mb={3}>
                          Symptom Progression
                        </Text>
                        <RadioGroup value={formData.severity} onChange={(value) => handleInputChange('severity', value)}>
                          <VStack align="start" spacing={2}>
                            <Radio value="improving" colorScheme="green">Improving</Radio>
                            <Radio value="stable" colorScheme="blue">Stable</Radio>
                            <Radio value="worsening" colorScheme="orange">Worsening</Radio>
                            <Radio value="fluctuating" colorScheme="purple">Fluctuating</Radio>
                          </VStack>
                        </RadioGroup>
                      </Box>
                    </SimpleGrid>
                  </VStack>
                </TabPanel>
                
                {/* Body Map Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Text fontWeight="bold" color={textColor} mb={3} fontSize="md">
                        Where are you experiencing symptoms?
                      </Text>
                      <Text color={mutedText} mb={4} fontSize="sm">
                        Click on the body diagram to select areas where you're experiencing symptoms.
                      </Text>
                      <InteractiveBodyDiagram
                        selectedParts={selectedBodyParts}
                        onPartSelect={handleBodyPartSelect}
                        onPartDeselect={handleBodyPartDeselect}
                        size="md"
                        interactive={true}
                        showSymptoms={true}
                      />
                    </Box>
                  </VStack>
                </TabPanel>
                
                {/* Severity Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Text fontWeight="bold" color={textColor} mb={3} fontSize="md">
                        Rate Your Symptom Severity
                      </Text>
                      <Text color={mutedText} mb={4} fontSize="sm">
                        Use the sliders to rate the intensity of different symptoms you're experiencing.
                      </Text>
                      
                      <VStack spacing={6}>
                        <SeveritySlider
                          label="Overall Pain Level"
                          value={typeof formData.painLevel === 'number' ? formData.painLevel : 0}
                          onChange={(value) => handleInputChange('painLevel', value)}
                          colorScheme="red"
                        />
                        
                        <SeveritySlider
                          label="Discomfort Level"
                          value={symptomSeverities.discomfort}
                          onChange={(value) => handleSeverityChange('discomfort', value)}
                          colorScheme="orange"
                        />
                        
                        <SeveritySlider
                          label="Fatigue Level"
                          value={symptomSeverities.fatigue}
                          onChange={(value) => handleSeverityChange('fatigue', value)}
                          colorScheme="purple"
                        />
                        
                        <SeveritySlider
                          label="Nausea Level"
                          value={symptomSeverities.nausea}
                          onChange={(value) => handleSeverityChange('nausea', value)}
                          colorScheme="green"
                        />
                        
                        <SeveritySlider
                          label="Anxiety Level"
                          value={symptomSeverities.anxiety}
                          onChange={(value) => handleSeverityChange('anxiety', value)}
                          colorScheme="blue"
                        />
                      </VStack>
                    </Box>
                  </VStack>
                </TabPanel>
                
                {/* Timeline Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Text fontWeight="bold" color={textColor} mb={3} fontSize="md">
                        Symptom Timeline & Patterns
                      </Text>
                      <Text color={mutedText} mb={4} fontSize="sm">
                        Help us understand when your symptoms occur and what might trigger them.
                      </Text>
                      
                      <VStack spacing={6}>
                        <Box>
                          <Text fontWeight="bold" color={textColor} mb={3}>
                            What triggers your symptoms?
                          </Text>
                          <Textarea
                            placeholder="Describe what makes your symptoms worse (e.g., certain foods, activities, stress, weather, time of day...)"
                            rows={3}
                            borderRadius="xl"
                            bg={useColorModeValue('gray.50', 'gray.700')}
                            borderColor={useColorModeValue('blue.200', 'blue.700')}
                            _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                          />
                        </Box>
                        
                        <Box>
                          <Text fontWeight="bold" color={textColor} mb={3}>
                            What helps relieve your symptoms?
                          </Text>
                          <Textarea
                            placeholder="Describe what makes your symptoms better (e.g., rest, medication, heat/cold, position changes...)"
                            rows={3}
                            borderRadius="xl"
                            bg={useColorModeValue('gray.50', 'gray.700')}
                            borderColor={useColorModeValue('blue.200', 'blue.700')}
                            _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                          />
                        </Box>
                      </VStack>
                    </Box>
                  </VStack>
                </TabPanel>
              </TabPanels>
            </Tabs>
          </VStack>
        );

      case 2:
        return (
          <VStack spacing={8} align="stretch">
            <Box textAlign="center">
              <Icon as={FaUser} boxSize={12} color="blue.500" mb={4} />
              <Heading size="lg" color={textColor} mb={3} bgGradient={primaryGradient} bgClip="text">
                Health Profile
              </Heading>
              <Text color={mutedText} mb={6} fontSize="lg">
                Complete your health profile to help our AI provide more accurate analysis and personalized recommendations.
              </Text>
            </Box>
            
            <VStack spacing={6} align="stretch">
              <SimpleGrid columns={{ base: 1, md: 2 }} spacing={6}>
                <Box>
                  <Text fontWeight="bold" color={textColor} mb={3}>
                    Age
                  </Text>
                  <Select
                    value={formData.age}
                    onChange={(e) => handleInputChange('age', e.target.value)}
                    borderRadius="xl"
                    bg={useColorModeValue('gray.50', 'gray.700')}
                    borderColor={useColorModeValue('blue.200', 'blue.700')}
                    _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                  >
                    <option value="">Select age range</option>
                    <option value="under-18">Under 18</option>
                    <option value="18-25">18-25</option>
                    <option value="26-35">26-35</option>
                    <option value="36-45">36-45</option>
                    <option value="46-55">46-55</option>
                    <option value="56-65">56-65</option>
                    <option value="over-65">Over 65</option>
                  </Select>
                </Box>
                
                <Box>
                  <Text fontWeight="bold" color={textColor} mb={3}>
                    Gender
                  </Text>
                  <RadioGroup value={formData.gender} onChange={(value) => handleInputChange('gender', value)}>
                    <VStack align="start" spacing={3}>
                      <Radio value="male" colorScheme="blue">Male</Radio>
                      <Radio value="female" colorScheme="pink">Female</Radio>
                      <Radio value="other" colorScheme="purple">Other</Radio>
                      <Radio value="prefer-not-to-say" colorScheme="gray">Prefer not to say</Radio>
                    </VStack>
                  </RadioGroup>
                </Box>
              </SimpleGrid>

              <SimpleGrid columns={{ base: 1, md: 2 }} spacing={6}>
                <Box>
                  <Text fontWeight="bold" color={textColor} mb={3}>
                    Sleep Quality
                  </Text>
                  <Select
                    value={formData.sleepQuality}
                    onChange={(e) => handleInputChange('sleepQuality', e.target.value)}
                    borderRadius="xl"
                    bg={useColorModeValue('gray.50', 'gray.700')}
                    borderColor={useColorModeValue('blue.200', 'blue.700')}
                    _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                  >
                    <option value="">Select sleep quality</option>
                    <option value="excellent">Excellent (8+ hours, restful)</option>
                    <option value="good">Good (7-8 hours, mostly restful)</option>
                    <option value="fair">Fair (6-7 hours, some issues)</option>
                    <option value="poor">Poor (less than 6 hours, restless)</option>
                  </Select>
                </Box>

                <Box>
                  <Text fontWeight="bold" color={textColor} mb={3}>
                    Exercise Frequency
                  </Text>
                  <Select
                    value={formData.exerciseFrequency}
                    onChange={(e) => handleInputChange('exerciseFrequency', e.target.value)}
                    borderRadius="xl"
                    bg={useColorModeValue('gray.50', 'gray.700')}
                    borderColor={useColorModeValue('blue.200', 'blue.700')}
                    _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                  >
                    <option value="">Select exercise frequency</option>
                    <option value="daily">Daily (7+ days/week)</option>
                    <option value="regular">Regular (4-6 days/week)</option>
                    <option value="moderate">Moderate (2-3 days/week)</option>
                    <option value="occasional">Occasional (1-2 days/week)</option>
                    <option value="never">Never</option>
                  </Select>
                </Box>
              </SimpleGrid>

              <SimpleGrid columns={{ base: 1, md: 2 }} spacing={6}>
                <Box>
                  <Text fontWeight="bold" color={textColor} mb={3}>
                    Stress Level
                  </Text>
                  <RadioGroup value={formData.stressLevel} onChange={(value) => handleInputChange('stressLevel', value)}>
                    <VStack align="start" spacing={3}>
                      <Radio value="low" colorScheme="green">
                        <VStack align="start" spacing={1}>
                          <Text fontWeight="medium">Low</Text>
                          <Text fontSize="sm" color={mutedText}>Minimal stress, feeling calm</Text>
                        </VStack>
                      </Radio>
                      <Radio value="moderate" colorScheme="yellow">
                        <VStack align="start" spacing={1}>
                          <Text fontWeight="medium">Moderate</Text>
                          <Text fontSize="sm" color={mutedText}>Some stress, manageable</Text>
                        </VStack>
                      </Radio>
                      <Radio value="high" colorScheme="red">
                        <VStack align="start" spacing={1}>
                          <Text fontWeight="medium">High</Text>
                          <Text fontSize="sm" color={mutedText}>Significant stress, affecting daily life</Text>
                        </VStack>
                      </Radio>
                    </VStack>
                  </RadioGroup>
                </Box>

                <Box>
                  <Text fontWeight="bold" color={textColor} mb={3}>
                    Smoking Status
                  </Text>
                  <Select
                    value={formData.smokingStatus}
                    onChange={(e) => handleInputChange('smokingStatus', e.target.value)}
                    borderRadius="xl"
                    bg={useColorModeValue('gray.50', 'gray.700')}
                    borderColor={useColorModeValue('blue.200', 'blue.700')}
                    _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                  >
                    <option value="">Select smoking status</option>
                    <option value="never">Never smoked</option>
                    <option value="former">Former smoker</option>
                    <option value="current">Current smoker</option>
                    <option value="occasional">Occasional smoker</option>
                  </Select>
                </Box>
              </SimpleGrid>

              <Box>
                <Text fontWeight="bold" color={textColor} mb={3}>
                  Medical History
                </Text>
                <Textarea
                  placeholder="Please list any relevant medical conditions, surgeries, hospitalizations, or chronic conditions..."
                  value={formData.medicalHistory}
                  onChange={(e) => handleInputChange('medicalHistory', e.target.value)}
                  rows={3}
                  borderRadius="xl"
                  bg={useColorModeValue('gray.50', 'gray.700')}
                  borderColor={useColorModeValue('blue.200', 'blue.700')}
                  _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                />
              </Box>

              <SimpleGrid columns={{ base: 1, md: 2 }} spacing={6}>
                <Box>
                  <Text fontWeight="bold" color={textColor} mb={3}>
                    Current Medications
                  </Text>
                  <Textarea
                    placeholder="List medications, dosages, and frequency..."
                    value={formData.currentMedications}
                    onChange={(e) => handleInputChange('currentMedications', e.target.value)}
                    rows={2}
                    borderRadius="xl"
                    bg={useColorModeValue('gray.50', 'gray.700')}
                    borderColor={useColorModeValue('blue.200', 'blue.700')}
                    _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                  />
                </Box>

                <Box>
                  <Text fontWeight="bold" color={textColor} mb={3}>
                    Allergies
                  </Text>
                  <Textarea
                    placeholder="List any known allergies to medications, foods, or other substances..."
                    value={formData.allergies}
                    onChange={(e) => handleInputChange('allergies', e.target.value)}
                    rows={2}
                    borderRadius="xl"
                    bg={useColorModeValue('gray.50', 'gray.700')}
                    borderColor={useColorModeValue('blue.200', 'blue.700')}
                    _focus={{ borderColor: 'blue.500', boxShadow: '0 0 0 3px rgba(59, 130, 246, 0.1)' }}
                  />
                </Box>
              </SimpleGrid>
            </VStack>
          </VStack>
        );

      case 3:
        return (
          <VStack spacing={6} align="center">
            <Box textAlign="center">
              <Spinner size="xl" color="blue.500" mb={4} />
              <Heading size="md" color={textColor} mb={2}>
                Analyzing Your Symptoms
              </Heading>
              <Text color={mutedText}>
                Our AI is processing your information and matching you with the best specialists...
              </Text>
            </Box>
            
            <Progress value={80} colorScheme="blue" size="lg" borderRadius="full" w="full" />
            
            <SimpleGrid columns={{ base: 1, md: 3 }} spacing={4} w="full">
              <Card bg={cardBg} borderRadius="xl" border="1px solid" borderColor={borderColor}>
                <CardBody textAlign="center">
                  <Icon as={FaBrain} color="blue.500" boxSize={6} mb={2} />
                  <Text fontSize="sm" color={mutedText}>AI Analysis</Text>
                </CardBody>
              </Card>
              <Card bg={cardBg} borderRadius="xl" border="1px solid" borderColor={borderColor}>
                <CardBody textAlign="center">
                  <Icon as={FaUserMd} color="green.500" boxSize={6} mb={2} />
                  <Text fontSize="sm" color={mutedText}>Specialist Matching</Text>
                </CardBody>
              </Card>
              <Card bg={cardBg} borderRadius="xl" border="1px solid" borderColor={borderColor}>
                <CardBody textAlign="center">
                  <Icon as={FaVrCardboard} color="purple.500" boxSize={6} mb={2} />
                  <Text fontSize="sm" color={mutedText}>Consultation Prep</Text>
                </CardBody>
              </Card>
            </SimpleGrid>
          </VStack>
        );

      case 4:
        return (
          <VStack spacing={6} align="stretch">
            {symptomAnalysis && (
              <Card bg={cardBg} borderRadius="2xl" boxShadow="xl" border="1px solid" borderColor={borderColor}>
                <CardHeader>
                  <HStack spacing={3}>
                    <Icon as={FaShieldAlt} color="green.500" boxSize={6} />
                    <Heading size="lg" color={textColor}>Analysis Summary</Heading>
                  </HStack>
                </CardHeader>
                <CardBody>
                  <VStack spacing={6} align="stretch">
                    <SimpleGrid columns={{ base: 1, md: 3 }} spacing={6}>
                      <Stat>
                        <StatLabel color={mutedText}>Severity Level</StatLabel>
                        <StatNumber fontSize="2xl" fontWeight="bold" color={textColor}>
                          <Badge colorScheme={getSeverityColor(symptomAnalysis.severity)} size="lg">
                            {symptomAnalysis.severity.toUpperCase()}
                          </Badge>
                        </StatNumber>
                        <StatHelpText color="green.500">
                          <StatArrow type="increase" />
                          AI Analysis Complete
                        </StatHelpText>
                      </Stat>
                      
                      <Stat>
                        <StatLabel color={mutedText}>Symptoms Detected</StatLabel>
                        <StatNumber fontSize="2xl" fontWeight="bold" color={textColor}>
                          {symptomAnalysis.symptoms.length}
                        </StatNumber>
                        <StatHelpText color="blue.500">
                          Real-time analysis
                        </StatHelpText>
                      </Stat>
                      
                      <Stat>
                        <StatLabel color={mutedText}>Recommendations</StatLabel>
                        <StatNumber fontSize="2xl" fontWeight="bold" color={textColor}>
                          {symptomAnalysis.recommendations.length}
                        </StatNumber>
                        <StatHelpText color="purple.500">
                          Personalized advice
                        </StatHelpText>
                      </Stat>
                    </SimpleGrid>

                    <Box>
                      <Text fontWeight="semibold" color={textColor} mb={2}>
                        Analysis
                      </Text>
                      <Text color={mutedText}>
                        {symptomAnalysis.analysis}
                      </Text>
                    </Box>

                    <Box>
                      <Text fontWeight="semibold" color={textColor} mb={2}>
                        Recommendations
                      </Text>
                      <VStack spacing={2} align="stretch">
                        {symptomAnalysis.recommendations.map((rec, index) => (
                          <HStack key={index} spacing={2}>
                            <Icon as={FaCheck} color="green.500" boxSize={3} />
                            <Text fontSize="sm" color={mutedText}>
                              {rec}
                            </Text>
                          </HStack>
                        ))}
                      </VStack>
                    </Box>
                  </VStack>
                </CardBody>
              </Card>
            )}

            {/* Premium Upgrade Prompt */}
            <Alert status="info" borderRadius="xl" bg={useColorModeValue('blue.50', 'blue.900')} border="1px solid" borderColor="blue.200">
              <AlertIcon as={FaCrown} color="blue.500" />
              <Box>
                <AlertTitle fontSize="md" color="blue.700">
                  🏥 Ready for Holographic Consultation?
                </AlertTitle>
                <AlertDescription fontSize="sm" color="blue.600">
                  Based on your symptoms, we recommend a consultation with our AI specialists. Experience 3D holographic medical consultations.
                </AlertDescription>
                <Button
                  size="sm"
                  colorScheme="blue"
                  mt={2}
                  leftIcon={<FaGift />}
                  onClick={handlePremiumUpgrade}
                >
                  Start Free Trial
                </Button>
              </Box>
            </Alert>
          </VStack>
        );

      case 5:
        return (
          <VStack spacing={6} align="stretch">
            <Box>
              <Heading size="md" color={textColor} mb={3}>
                Recommended Specialists
              </Heading>
              <Text color={mutedText} mb={4}>
                Based on your symptoms, here are the specialists we recommend for your holographic consultation.
              </Text>
            </Box>

            <VStack spacing={4} align="stretch">
              {recommendedDoctors.map((doctor) => (
                <Card
                  key={doctor.id}
                  bg={cardBg}
                  borderRadius="xl"
                  border="1px solid"
                  borderColor={doctor.isPremium ? 'blue.300' : borderColor}
                  _hover={{
                    transform: 'translateY(-2px)',
                    boxShadow: 'lg',
                  }}
                  transition="all 0.2s"
                >
                  <CardBody>
                    <HStack spacing={4}>
                      <Avatar
                        size="lg"
                        bgGradient="linear(135deg, blue.500, purple.600)"
                        icon={<FaUserMd fontSize="1.5rem" />}
                      />
                      <Box flex={1}>
                        <HStack justify="space-between" mb={1}>
                          <Text fontWeight="semibold" color={textColor}>
                            {doctor.name}
                          </Text>
                          <Badge 
                            colorScheme={doctor.isPremium ? 'blue' : 'gray'} 
                            variant="subtle"
                            fontSize="xs"
                          >
                            {doctor.isPremium ? 'Premium' : 'Standard'}
                          </Badge>
                        </HStack>
                        <Text fontSize="sm" color={mutedText} mb={2}>
                          {doctor.specialty}
                        </Text>
                        <HStack spacing={2}>
                          <HStack spacing={1}>
                            <Icon as={FaStar} color="yellow.500" boxSize={3} />
                            <Text fontSize="xs" color={mutedText}>
                              {doctor.rating}
                            </Text>
                          </HStack>
                          <Text fontSize="xs" color={mutedText}>
                            {doctor.experience}
                          </Text>
                          <Badge 
                            colorScheme={doctor.availability === 'online' ? 'green' : 'red'} 
                            variant="subtle"
                            fontSize="xs"
                          >
                            {doctor.availability}
                          </Badge>
                        </HStack>
                      </Box>
                      <Button
                        colorScheme="blue"
                        size="sm"
                        borderRadius="xl"
                        onClick={handlePremiumUpgrade}
                        leftIcon={<FaVrCardboard />}
                      >
                        Book Consultation
                      </Button>
                    </HStack>
                  </CardBody>
                </Card>
              ))}
            </VStack>
          </VStack>
        );

      default:
        return null;
    }
  };

  return (
    <Box
      w="full"
      minH="100vh"
      bgGradient={bgGradient}
      px={[4, 6, 8]}
      py={[6, 8, 12]}
      position="relative"
      overflow="hidden"
    >
      <Container maxW="4xl" px={[4, 6, 8]} py={[6, 8, 12]} position="relative" zIndex={1}>
        {/* Header */}
        <MotionBox
          initial={{ opacity: 0, y: -30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7 }}
          bg={cardBg}
          borderRadius="3xl"
          boxShadow="xl"
          p={[6, 8]}
          mb={[8, 12]}
          border="1px solid"
          borderColor={borderColor}
          position="relative"
          overflow="hidden"
        >
          <Box
            position="absolute"
            top={0}
            right={0}
            w="200px"
            h="200px"
            bgGradient="linear(135deg, blue.100, purple.100)"
            borderRadius="full"
            transform="translate(100px, -100px)"
            opacity={0.1}
          />
          
          <Flex direction={{ base: 'column', md: 'row' }} alignItems={{ base: 'flex-start', md: 'center' }} justifyContent="space-between" gap={6}>
            <Box>
              <HStack spacing={3} mb={3}>
                <Badge colorScheme="blue" variant="solid" px={3} py={1} borderRadius="full" fontSize="sm">
                  ENHANCED VERSION
                </Badge>
                <Badge colorScheme="green" variant="subtle" px={3} py={1} borderRadius="full" fontSize="sm">
                  AI-Powered
                </Badge>
              </HStack>
              <Heading size="xl" fontWeight="bold" mb={2} bgGradient="linear(135deg, blue.600, purple.600)" bgClip="text">
                Enhanced Symptom Analysis
              </Heading>
              <Text fontSize="lg" color={mutedText} mb={4}>
                Advanced AI-powered health assessment with specialist matching and consultation preparation
              </Text>
              
              {/* Upgrade from Basic */}
              <Alert status="success" borderRadius="xl" bg={useColorModeValue('green.50', 'green.900')} border="1px solid" borderColor="green.200">
                <AlertIcon as={FaCheck} color="green.500" />
                <Box>
                  <AlertTitle fontSize="sm" color="green.700">
                    Upgraded from Basic Screening
                  </AlertTitle>
                  <AlertDescription fontSize="xs" color="green.600">
                    You now have access to advanced AI analysis, specialist matching, and consultation preparation.
                  </AlertDescription>
                </Box>
              </Alert>
            </Box>
            
            <VStack spacing={3} alignItems={{ base: 'stretch', md: 'flex-end' }}>
              <HStack spacing={2}>
                <Icon as={FaBrain} color="purple.500" boxSize={5} />
                <Text fontSize="sm" color={mutedText}>AI Analysis</Text>
              </HStack>
              <HStack spacing={2}>
                <Icon as={FaUserMd} color="blue.500" boxSize={5} />
                <Text fontSize="sm" color={mutedText}>Specialist Matching</Text>
              </HStack>
              <HStack spacing={2}>
                <Icon as={FaVrCardboard} color="cyan.500" boxSize={5} />
                <Text fontSize="sm" color={mutedText}>Consultation Prep</Text>
              </HStack>
            </VStack>
          </Flex>
        </MotionBox>

        {/* Progress Steps */}
        <MotionBox
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.2 }}
        >
          <Card bg={cardBg} borderRadius="2xl" boxShadow="xl" border="1px solid" borderColor={borderColor}>
            <CardBody p={8}>
              {renderStepContent()}
            </CardBody>
          </Card>
        </MotionBox>

        {/* Navigation */}
        {currentStep < 5 && (
          <MotionBox
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7, delay: 0.4 }}
            mt={6}
          >
            <HStack justify="space-between">
              <Button
                variant="outline"
                leftIcon={<FaArrowLeft />}
                onClick={handleBack}
                isDisabled={currentStep === 1}
                borderRadius="xl"
              >
                Previous
              </Button>
              
              <Button
                colorScheme="blue"
                rightIcon={<FaArrowRight />}
                onClick={handleNext}
                isLoading={currentStep === 3}
                loadingText="Analyzing..."
                isDisabled={currentStep === 1 && !formData.symptoms}
                borderRadius="xl"
              >
                {currentStep === 2 ? 'Start Analysis' : currentStep === 4 ? 'View Specialists' : 'Next'}
              </Button>
            </HStack>
          </MotionBox>
        )}
      </Container>

      {/* Premium Upgrade Modal */}
      <Modal isOpen={isPremiumModalOpen} onClose={onPremiumModalClose} size="xl" isCentered>
        <ModalOverlay bg="blackAlpha.600" backdropFilter="blur(10px)" />
        <ModalContent bg={cardBg} borderRadius="2xl" boxShadow="2xl" border="1px solid" borderColor={borderColor}>
          <ModalHeader>
            <HStack spacing={3}>
              <Box
                bgGradient="linear(135deg, blue.500, purple.600)"
                borderRadius="full"
                p={3}
                boxShadow="lg"
              >
                <Icon as={FaUserMd} color="white" boxSize={6} />
              </Box>
              <Box>
                <Heading size="lg" color={textColor}>
                  🏥 Upgrade to Premium
                </Heading>
                <Text fontSize="sm" color={mutedText}>
                  Unlock holographic doctor consultations
                </Text>
              </Box>
            </HStack>
          </ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={8}>
            <VStack spacing={6} align="stretch">
              <Alert status="success" borderRadius="xl">
                <AlertIcon as={FaCheck} />
                <Box>
                  <AlertTitle>Analysis Complete!</AlertTitle>
                  <AlertDescription>
                    Your symptom analysis is ready. Upgrade to premium for holographic consultations with AI specialists.
                  </AlertDescription>
                </Box>
              </Alert>

              <Box>
                <Heading size="md" color={textColor} mb={4}>
                  Premium Features Include:
                </Heading>
                <List spacing={3}>
                  <ListItem>
                    <HStack spacing={3}>
                      <Box
                        bgGradient="linear(135deg, blue.500, purple.600)"
                        borderRadius="full"
                        p={2}
                        boxShadow="md"
                      >
                        <Icon as={FaUserMd} color="white" boxSize={4} />
                      </Box>
                      <Box>
                        <Text fontWeight="semibold" color={textColor}>
                          Holographic Doctor Consultations
                        </Text>
                        <Text fontSize="sm" color={mutedText}>
                          3D immersive consultations with AI medical specialists
                        </Text>
                      </Box>
                    </HStack>
                  </ListItem>
                  <ListItem>
                    <HStack spacing={3}>
                      <Box
                        bgGradient="linear(135deg, green.500, blue.600)"
                        borderRadius="full"
                        p={2}
                        boxShadow="md"
                      >
                        <Icon as={FaBrain} color="white" boxSize={4} />
                      </Box>
                      <Box>
                        <Text fontWeight="semibold" color={textColor}>
                          Advanced AI Health Predictions
                        </Text>
                        <Text fontSize="sm" color={mutedText}>
                          Predictive analytics and proactive health recommendations
                        </Text>
                      </Box>
                    </HStack>
                  </ListItem>
                  <ListItem>
                    <HStack spacing={3}>
                      <Box
                        bgGradient="linear(135deg, purple.500, pink.600)"
                        borderRadius="full"
                        p={2}
                        boxShadow="md"
                      >
                        <Icon as={FaFileAlt} color="white" boxSize={4} />
                      </Box>
                      <Box>
                        <Text fontWeight="semibold" color={textColor}>
                          Unlimited Medical Report Analysis
                        </Text>
                        <Text fontSize="sm" color={mutedText}>
                          AI-powered analysis of all your medical documents
                        </Text>
                      </Box>
                    </HStack>
                  </ListItem>
                </List>
              </Box>

              <Card bg={useColorModeValue('blue.50', 'blue.900')} borderRadius="xl" border="1px solid" borderColor="blue.200">
                <CardBody>
                  <VStack spacing={3}>
                    <HStack spacing={2}>
                      <Text fontSize="2xl" fontWeight="bold" color="blue.600">
                        $29.99
                      </Text>
                      <Text color={mutedText}>/month</Text>
                    </HStack>
                    <Text fontSize="sm" color={mutedText} textAlign="center">
                      Cancel anytime • 7-day free trial
                    </Text>
                  </VStack>
                </CardBody>
              </Card>

              <VStack spacing={3}>
                <Button
                  bgGradient="linear(135deg, blue.500, purple.600)"
                  color="white"
                  size="lg"
                  w="full"
                  borderRadius="xl"
                  fontWeight="bold"
                  _hover={{
                    transform: 'translateY(-2px)',
                    boxShadow: 'xl',
                  }}
                  onClick={() => {
                    onPremiumModalClose();
                    toast({
                      title: 'Welcome to Premium!',
                      description: 'You now have access to holographic doctor consultations.',
                      status: 'success',
                      duration: 5000,
                      isClosable: true,
                    });
                  }}
                >
                  Start Free Trial
                </Button>
                <Button
                  variant="outline"
                  colorScheme="blue"
                  size="md"
                  w="full"
                  borderRadius="xl"
                  onClick={onPremiumModalClose}
                >
                  Maybe Later
                </Button>
              </VStack>
            </VStack>
          </ModalBody>
        </ModalContent>
      </Modal>
    </Box>
  );
};

export default EnhancedSymptomAnalysis; 
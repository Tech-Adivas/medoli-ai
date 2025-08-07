import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  Grid,
  GridItem,
  Card,
  CardBody,
  VStack,
  HStack,
  Text,
  Badge,
  Progress,
  Icon,
  Button,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  SimpleGrid,
  Avatar,
  Divider,
  useColorModeValue,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Tooltip,
  Flex,
  Spinner,
  Image,
  Link,
  Circle,
  Square,
  Heading,
  Select,
  Menu,
  MenuButton,
  MenuList,
  MenuItem,
  IconButton,
  CircularProgress,
  CircularProgressLabel,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Tag,
  TagLabel,
  TagLeftIcon,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
} from '@chakra-ui/react';
import { AIService } from '../services/aiService';
import { keyframes } from '@emotion/react';
import {
  FiActivity,
  FiHeart,
  FiCalendar,
  FiTrendingUp,
  FiTrendingDown,
  FiPlus,
  FiMessageSquare,
  FiClock,
  FiCheckCircle,
  FiAlertCircle,
  FiUser,
  FiFileText,
  FiShield,
  FiBell,
  FiSettings,
  FiHelpCircle,
  FiBarChart,
  FiGlobe,
  FiChevronDown,
  FiTarget,
  FiTrendingUp as FiTrendUp,
  FiZap,
  FiCpu,
  FiDatabase,
  FiKey,
  FiEye,
  FiHome,
  FiLogOut,
  FiMenu,
  FiX,
  FiSearch,
  FiFilter,
  FiDownload,
  FiShare,
  FiEdit,
  FiTrash,
  FiEyeOff,
} from 'react-icons/fi';
import {
  FaUserMd,
  FaBrain,
  FaHeartbeat,
  FaFileAlt,
  FaCrown,
  FaRocket,
  FaShieldAlt,
  FaDna,
  FaAtom,
  FaMicrochip,
  FaSatellite,
  FaShieldVirus,
  FaLungs,
  FaEye,
  FaTooth,
  FaBone,
  FaHospital,
  FaStar,
  FaComments,
  FaChartLine,
  FaExclamationTriangle,
  FaCheckCircle,
  FaClock,
  FaCalculator,
  FaFlask,
  FaCube,
  FaMicrophone,
  FaFileUpload,
  FaUserFriends,
  FaVideo,
  FaHeart,
  FaRobot,
  FaStethoscope,
  FaAmbulance,
  FaImage,
  FaPills,
  FaSearch,
  FaBookMedical,
  FaVrCardboard,
  FaUsers,
  FaTrophy,
  FaMedal,
  FaKey,
  FaGlobe,
  FaVirus,
} from 'react-icons/fa';
import Layout from './Layout';
import { SUPPORTED_LANGUAGES } from '../utils/languages';
import { MedicalTools } from './MedicalTools';

interface DashboardProps {
  setView: React.Dispatch<React.SetStateAction<'dashboard' | 'symptom' | 'medicalReports' | 'medicalTools' | 'aiPredictor' | 'holographicDoctor' | 'humanAgentConversation' | 'aiVoiceDoctor' | 'digitalTwin' | 'genomicsAI' | 'aiMentalHealthTherapist' | 'arVrMedicalTraining' | 'blockchainHealthRecords' | 'familyHealthManagement' | 'healthGamification' | 'globalHealthIntelligence' | 'autonomousDiagnosticAI' | 'enhancedMultimodalAI' | 'iotDashboard'>>;
  user?: { name?: string; avatar?: string; fullName?: string; email?: string } | null;
  onSymptomAnalysisClick?: () => void;
  useEnhancedSymptomAnalysis?: boolean;
  onLogout?: () => void;
  currentView?: 'dashboard' | 'symptom' | 'medicalReports' | 'medicalTools' | 'aiPredictor' | 'holographicDoctor' | 'humanAgentConversation' | 'aiVoiceDoctor' | 'digitalTwin' | 'genomicsAI' | 'aiMentalHealthTherapist' | 'arVrMedicalTraining' | 'blockchainHealthRecords' | 'familyHealthManagement' | 'healthGamification' | 'globalHealthIntelligence' | 'autonomousDiagnosticAI' | 'enhancedMultimodalAI' | 'iotDashboard';
}

// Revolutionary Animations
const holographicFloat = keyframes`
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  25% { transform: translateY(-10px) rotate(1deg); }
  50% { transform: translateY(-5px) rotate(-1deg); }
  75% { transform: translateY(-15px) rotate(0.5deg); }
`;

const biometricPulse = keyframes`
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.1); opacity: 0.8; }
`;

const spatialRotate = keyframes`
  0% { transform: rotate(0deg) scale(1); }
  50% { transform: rotate(180deg) scale(1.05); }
  100% { transform: rotate(360deg) scale(1); }
`;

const dnaHelix = keyframes`
  0% { transform: translateY(0px) rotate(0deg); }
  100% { transform: translateY(-20px) rotate(360deg); }
`;

const quantumGlow = keyframes`
  0%, 100% { box-shadow: 0 0 20px rgba(99, 102, 241, 0.3); }
  50% { box-shadow: 0 0 40px rgba(99, 102, 241, 0.6); }
`;

const aiGlow = keyframes`
  0%, 100% { box-shadow: 0 0 20px rgba(99, 102, 241, 0.3); }
  50% { box-shadow: 0 0 40px rgba(99, 102, 241, 0.6); }
`;

const Dashboard: React.FC<DashboardProps> = ({ setView, user, onSymptomAnalysisClick, useEnhancedSymptomAnalysis = true, onLogout, currentView = 'dashboard' }) => {
  const [holographicElements, setHolographicElements] = useState<Array<{id: number, x: number, y: number, type: string}>>([]);
  const [biometricData, setBiometricData] = useState({
    heartRate: 72,
    oxygen: 98,
    temperature: 98.6,
    pressure: 120,
    glucose: 95,
    bmi: 22.5,
  });
  const [activeOrgans, setActiveOrgans] = useState<Array<{name: string, status: string, value: number}>>([]);
  const [selectedLanguage, setSelectedLanguage] = useState('en');
  
  // Enhanced: Predictive Analytics State
  const [predictiveAnalytics, setPredictiveAnalytics] = useState({
    diseaseRisk: null as any,
    deteriorationRisk: null as any,
    treatmentOutcome: null as any,
    medicationOptimization: null as any,
    loading: false,
    error: null as string | null
  });
  const [aiService] = useState(() => AIService.getInstance());
  const [analyticsEnabled, setAnalyticsEnabled] = useState(true);

  // Color scheme using blue and green theme with vitality red accents
  const headingColor = useColorModeValue('blue.800', 'blue.200');
  const subHeadingColor = useColorModeValue('green.700', 'green.300');
  const bodyTextColor = useColorModeValue('gray.700', 'gray.200');
  const mutedTextColor = useColorModeValue('gray.600', 'gray.400');
  const cardBgColor = useColorModeValue('white', 'gray.800');
  const cardBorderColor = useColorModeValue('blue.200', 'blue.700');
  const primaryColor = useColorModeValue('blue.600', 'blue.400');
  const accentColor = useColorModeValue('green.600', 'green.400');
  const vitalityRed = useColorModeValue('red.600', 'red.400');
  const successGreen = useColorModeValue('green.600', 'green.400');
  const infoBlue = useColorModeValue('blue.500', 'blue.300');
  
  // Enhanced color scheme for better visibility
  const welcomeTextColor = useColorModeValue('gray.800', 'white');
  const aiScoreColor = useColorModeValue('blue.700', 'blue.200');
  const statusTextColor = useColorModeValue('gray.700', 'gray.100');

  // Generate holographic elements
  useEffect(() => {
    const elements = Array.from({ length: 15 }, (_, i) => ({
      id: i,
      x: Math.random() * 100,
      y: Math.random() * 100,
      type: ['dna', 'atom', 'microchip', 'satellite', 'shield'][Math.floor(Math.random() * 5)],
    }));
    setHolographicElements(elements);
  }, []);

  // Simulate biometric data updates
  useEffect(() => {
    const interval = setInterval(() => {
      setBiometricData(prev => ({
        heartRate: prev.heartRate + (Math.random() - 0.5) * 4,
        oxygen: prev.oxygen + (Math.random() - 0.5) * 2,
        temperature: prev.temperature + (Math.random() - 0.5) * 0.2,
        pressure: prev.pressure + (Math.random() - 0.5) * 4,
        glucose: prev.glucose + (Math.random() - 0.5) * 3,
        bmi: prev.bmi + (Math.random() - 0.5) * 0.1,
      }));
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  // Simulate organ monitoring
  useEffect(() => {
    const organs = [
      { name: 'Heart', status: 'normal', value: 72 },
      { name: 'Lungs', status: 'normal', value: 98 },
      { name: 'Brain', status: 'optimal', value: 95 },
      { name: 'Liver', status: 'normal', value: 88 },
      { name: 'Kidneys', status: 'normal', value: 92 },
    ];
    setActiveOrgans(organs);
  }, []);

  // Enhanced: Load predictive analytics
  useEffect(() => {
    if (analyticsEnabled && aiService.isMCPEnhanced && aiService.isMCPEnhanced()) {
      loadPredictiveAnalytics();
    }
  }, [analyticsEnabled]);

  // Enhanced: Load predictive analytics data
  const loadPredictiveAnalytics = async () => {
    setPredictiveAnalytics(prev => ({ ...prev, loading: true, error: null }));
    
    try {
      // Prepare patient data from biometric data
      const patientData = {
        age: 35, // Mock data
        gender: 'unknown',
        bmi: biometricData.bmi,
        vital_signs: {
          systolic_bp: biometricData.pressure,
          diastolic_bp: 80,
          heart_rate: biometricData.heartRate
        },
        lab_results: {
          fasting_glucose: biometricData.glucose,
          hba1c: 5.5,
          ldl_cholesterol: 120
        },
        lifestyle: {
          smoking: false,
          physical_activity_hours_per_week: 3,
          sleep_hours_per_night: 7
        }
      };

      // Load multiple analytics in parallel
      const [diseaseRisk, deteriorationRisk] = await Promise.all([
        aiService.predictHealthRisk({
          patientData,
          riskFactors: ['diabetes'],
          timeframe: '1 year'
        }).catch(err => {
          console.warn('Disease risk prediction failed:', err);
          return null;
        }),
        aiService.predictPatientDeterioration(
          patientData,
          [{
            timestamp: new Date().toISOString(),
            heartRate: 75,
            bloodPressure: { systolic: 120, diastolic: 80 },
            temperature: 98.6,
            oxygenSaturation: 98
          }]
        ).catch(err => {
          console.warn('Deterioration prediction failed:', err);
          return null;
        }),
      ]);

      setPredictiveAnalytics({
        diseaseRisk,
        deteriorationRisk,
        treatmentOutcome: null,
        medicationOptimization: null,
        loading: false,
        error: null
      });

    } catch (error) {
      console.error('Failed to load predictive analytics:', error);
      setPredictiveAnalytics(prev => ({
        ...prev,
        loading: false,
        error: 'Failed to load predictive analytics'
      }));
    }
  };

  // Get user display name
  const getUserDisplayName = () => {
    if (user?.fullName) return user.fullName;
    if (user?.name) return user.name;
    if (user?.email) return user.email.split('@')[0];
    return 'User';
  };

  const getHolographicIcon = (type: string) => {
    switch (type) {
      case 'dna': return FaDna;
      case 'atom': return FaAtom;
      case 'microchip': return FaMicrochip;
      case 'satellite': return FaSatellite;
      case 'shield': return FaShieldVirus;
      default: return FaAtom;
    }
  };

  const stats = [
    {
      label: 'AI Health Score',
      value: '94.2%',
      change: '+2.1%',
      trend: 'up',
      icon: FaBrain,
      color: 'purple',
      description: 'AI-calculated wellness index',
      animation: holographicFloat,
    },
    {
      label: 'Active Sessions',
      value: '3',
      change: '+1',
      trend: 'up',
      icon: FiActivity,
      color: 'green',
      description: 'Current AI consultations',
      animation: biometricPulse,
    },
    {
      label: 'Medical Reports',
      value: '12',
      change: '+3',
      trend: 'up',
      icon: FiFileText,
      color: 'blue',
      description: 'Encrypted medical documents',
      animation: spatialRotate,
    },
    {
      label: 'Predictive Alerts',
      value: '2',
      change: '0',
      trend: 'stable',
      icon: FiBell,
      color: 'orange',
      description: 'AI health predictions',
      animation: holographicFloat,
    },
  ];

  const recentActivities = [
    {
      id: 1,
      type: 'holographic',
      title: 'Holographic AI Consultation',
      time: '2 hours ago',
      status: 'completed',
      icon: FaUserMd,
      color: 'blue',
      priority: 'high',
      description: '3D spatial medical consultation'
    },
    {
      id: 2,
      type: 'ai',
      title: 'AI Report Analysis',
      time: '4 hours ago',
      status: 'processed',
      icon: FaFileAlt,
      color: 'green',
      priority: 'medium',
      description: 'AI-powered report interpretation'
    },
    {
      id: 3,
      type: 'neural',
      title: 'Neural Health Prediction',
      time: '6 hours ago',
      status: 'active',
      icon: FaBrain,
      color: 'purple',
      priority: 'high',
      description: 'Predictive health analytics'
    },
    {
      id: 4,
      type: 'biometric',
      title: 'Biometric Anomaly Detected',
      time: '1 day ago',
      status: 'monitoring',
      icon: FaHeartbeat,
      color: 'red',
      priority: 'critical',
      description: 'Heart rate variability alert'
    },
  ];

  const quickActions = [
    { 
      label: 'AI Doctor', 
      icon: FaUserMd, 
      color: 'blue', 
      action: () => setView('holographicDoctor'),
      description: 'Experience 3D holographic medical consultations with spatial interaction and real-time AI analysis.',
      badge: 'Holographic',
      gradient: 'linear(135deg, blue.500, cyan.400)',
      animation: holographicFloat,
      features: [
        { icon: FaUserMd, text: '3D Spatial Consultation', color: 'blue' },
        { icon: FaBrain, text: 'Real-time AI Analysis', color: 'purple' },
        { icon: FaShieldAlt, text: 'HIPAA Compliant', color: 'green' }
      ]
    },
    { 
      label: 'AI Doctor with MedGemma', 
      icon: FaFlask, 
      color: 'purple', 
      action: () => onSymptomAnalysisClick && onSymptomAnalysisClick(),
      description: 'Advanced AI chat with MedGemma AI integration for symptom and image analysis.',
      badge: 'MedGemma',
      gradient: 'linear(135deg, purple.500, pink.400)',
      animation: holographicFloat,
      features: [
        { icon: FaFlask, text: 'MedGemma AI', color: 'purple' },
        { icon: FaBrain, text: 'Symptom Analysis', color: 'blue' },
        { icon: FaImage, text: 'Image Analysis', color: 'green' }
      ]
    },
    { 
      label: 'AI Voice Doctor', 
      icon: FaStethoscope, 
      color: 'cyan', 
      action: () => setView('aiVoiceDoctor'),
      description: 'Professional medical-grade voice consultation with AI doctor avatar, real-time symptom analysis, and emergency detection.',
      badge: 'PROFESSIONAL',
      gradient: 'linear(135deg, cyan.500, blue.400)',
      animation: biometricPulse,
      features: [
        { icon: FaStethoscope, text: 'Medical-Grade Voice AI', color: 'cyan' },
        { icon: FaHeartbeat, text: 'Vital Signs Monitor', color: 'red' },
        { icon: FaAmbulance, text: 'Emergency Detection', color: 'orange' }
      ]
    },
    { 
      label: 'Detailed Health Assessment', 
      icon: FaBrain, 
      color: 'blue', 
      action: () => setView('symptom'),
      description: 'Comprehensive form-based symptom analysis with specialist matching',
      badge: 'Advanced',
      gradient: 'linear(135deg, blue.500, teal.400)',
      animation: spatialRotate,
      features: [
        { icon: FaBrain, text: 'AI Health Analysis', color: 'blue' },
        { icon: FaUserMd, text: 'Specialist Matching', color: 'teal' },
        { icon: FaChartLine, text: 'Detailed Reports', color: 'green' }
      ]
    },
    { 
      label: 'Medical Report Upload', 
      icon: FaFileAlt, 
      color: 'green', 
      action: () => setView('medicalReports'),
      description: 'Secure encrypted document storage with AI-powered medical report analysis.',
      badge: 'Secure',
      gradient: 'linear(135deg, green.500, teal.400)',
      animation: spatialRotate,
      features: [
        { icon: FaFileAlt, text: 'Document Upload', color: 'green' },
        { icon: FaShieldAlt, text: 'End-to-End Encryption', color: 'blue' },
        { icon: FaBrain, text: 'AI Analysis', color: 'purple' }
      ]
    },
    { 
      label: 'Predictive Health AI', 
      icon: FiTrendingUp, 
      color: 'orange', 
      action: () => setView('aiPredictor'),
      description: 'Advanced predictive analytics for health forecasting and preventive care recommendations.',
      badge: 'Predictive',
      gradient: 'linear(135deg, orange.500, yellow.400)',
      animation: holographicFloat,
      features: [
        { icon: FiTrendingUp, text: 'Health Forecasting', color: 'orange' },
        { icon: FaHeartbeat, text: 'Preventive Care', color: 'red' },
        { icon: FaBrain, text: 'AI Predictions', color: 'purple' }
      ]
    },
    { 
      label: 'Medical Tools', 
      icon: FaCalculator, 
      color: 'purple', 
      action: () => setView('medicalTools'),
      description: 'Advanced medical calculators and analysis tools',
      badge: 'Tools',
      gradient: 'linear(135deg, purple.500, pink.400)',
      animation: holographicFloat,
      features: [
        { icon: FaCalculator, text: 'BMI & GFR Calculators', color: 'purple' },
        { icon: FaPills, text: 'Drug Interaction Checker', color: 'blue' },
        { icon: FaStethoscope, text: 'Symptom Analysis', color: 'green' },
        { icon: FaBookMedical, text: 'Medical Knowledge Search', color: 'orange' }
      ]
    },
    { 
      label: 'Human Agent Chat', 
      icon: FaUserFriends, 
      color: 'indigo', 
      action: () => setView('humanAgentConversation'),
      description: 'Connect with real healthcare professionals for personalized medical consultations.',
      badge: 'Human',
      gradient: 'linear(135deg, indigo.500, purple.400)',
      animation: holographicFloat,
      features: [
        { icon: FaUserFriends, text: 'Live Human Agents', color: 'indigo' },
        { icon: FaVideo, text: 'Audio/Video Calls', color: 'red' },
        { icon: FaShieldAlt, text: 'Escalation Support', color: 'orange' }
      ]
    },
    {
      label: 'Digital Health Twin',
      icon: FaDna,
      color: 'teal',
      action: () => setView('digitalTwin'),
      description: 'Create and simulate a virtual patient twin for advanced outcome prediction.',
      badge: 'Twin',
      gradient: 'linear(135deg, teal.500, blue.400)',
      animation: holographicFloat,
      features: [
        { icon: FaDna, text: 'Virtual Patient', color: 'teal' },
        { icon: FaBrain, text: 'Outcome Prediction', color: 'purple' },
        { icon: FaUserMd, text: 'Treatment Simulation', color: 'blue' }
      ]
    },
    {
      label: 'Genomics AI',
      icon: FaDna,
      color: 'purple',
      action: () => setView('genomicsAI'),
      description: 'Genetic analysis, pharmacogenomics, and personalized medicine.',
      badge: 'Genomics',
      gradient: 'linear(135deg, purple.500, pink.400)',
      animation: holographicFloat,
      features: [
        { icon: FaDna, text: 'Genetic Analysis', color: 'purple' },
        { icon: FaPills, text: 'Pharmacogenomics', color: 'blue' },
        { icon: FaUserMd, text: 'Personalized Medicine', color: 'green' }
      ]
    },
    {
      label: 'AI Mental Health Therapist',
      icon: FaBrain,
      color: 'pink',
      action: () => setView('aiMentalHealthTherapist'),
      description: 'Evidence-based therapy, crisis detection, and mental health support.',
      badge: 'Therapist',
      gradient: 'linear(135deg, pink.500, purple.400)',
      animation: holographicFloat,
      features: [
        { icon: FaBrain, text: 'Therapy Sessions', color: 'pink' },
        { icon: FaExclamationTriangle, text: 'Crisis Detection', color: 'red' },
        { icon: FaUserMd, text: 'Mental Health Support', color: 'purple' }
      ]
    },
    {
      label: 'AR/VR Medical Training',
      icon: FaVrCardboard,
      color: 'purple',
      action: () => setView('arVrMedicalTraining'),
      description: 'Immersive 3D training and surgical planning with VR/AR technology.',
      badge: 'VR/AR',
      gradient: 'linear(135deg, purple.500, pink.400)',
      animation: holographicFloat,
      features: [
        { icon: FaVrCardboard, text: 'VR Training', color: 'purple' },
        { icon: FaUserMd, text: 'Surgery Planning', color: 'blue' },
        { icon: FaEye, text: 'AR Guidance', color: 'green' }
      ]
    },
    {
      label: 'Blockchain Health Records',
      icon: FaShieldAlt,
      color: 'blue',
      action: () => setView('blockchainHealthRecords'),
      description: 'Secure, decentralized health record management with encryption and smart contracts.',
      badge: 'Blockchain',
      gradient: 'linear(135deg, blue.500, cyan.400)',
      animation: holographicFloat,
      features: [
        { icon: FaShieldAlt, text: 'Encrypted Records', color: 'blue' },
        { icon: FaKey, text: 'Smart Contracts', color: 'purple' },
        { icon: FaGlobe, text: 'Digital Passports', color: 'green' }
      ]
    },
    {
      label: 'Family Health Management',
      icon: FaUsers,
      color: 'green',
      action: () => setView('familyHealthManagement'),
      description: 'Family health trees, genetic counseling, and coordinated care plans.',
      badge: 'Family',
      gradient: 'linear(135deg, green.500, teal.400)',
      animation: holographicFloat,
      features: [
        { icon: FaUsers, text: 'Family Trees', color: 'green' },
        { icon: FaDna, text: 'Genetic Counseling', color: 'purple' },
        { icon: FaUserMd, text: 'Coordinated Care', color: 'blue' }
      ]
    },
    {
      label: 'Health Gamification',
      icon: FaTrophy,
      color: 'yellow',
      action: () => setView('healthGamification'),
      description: 'Achievements, challenges, leaderboards, and health quests for motivation.',
      badge: 'Gamified',
      gradient: 'linear(135deg, yellow.500, orange.400)',
      animation: holographicFloat,
      features: [
        { icon: FaTrophy, text: 'Achievements', color: 'yellow' },
        { icon: FaMedal, text: 'Challenges', color: 'orange' },
        { icon: FaUsers, text: 'Leaderboards', color: 'blue' }
      ]
    },
    {
      label: 'Global Health Intelligence',
      icon: FaGlobe,
      color: 'red',
      action: () => setView('globalHealthIntelligence'),
      description: 'Disease outbreak prediction, epidemiological surveillance, and global health alerts.',
      badge: 'Global',
      gradient: 'linear(135deg, red.500, orange.400)',
      animation: holographicFloat,
      features: [
        { icon: FaGlobe, text: 'Outbreak Prediction', color: 'red' },
        { icon: FaVirus, text: 'Epidemiological Data', color: 'orange' },
        { icon: FaExclamationTriangle, text: 'Health Alerts', color: 'yellow' }
      ]
    },
    {
      label: 'Autonomous Diagnostic AI',
      icon: FaRobot,
      color: 'purple',
      action: () => setView('autonomousDiagnosticAI'),
      description: 'Self-learning, multi-modal clinical reasoning and autonomous medical consultation.',
      badge: 'Autonomous',
      gradient: 'linear(135deg, purple.500, pink.400)',
      animation: holographicFloat,
      features: [
        { icon: FaRobot, text: 'Self-Learning', color: 'purple' },
        { icon: FaBrain, text: 'Clinical Reasoning', color: 'blue' },
        { icon: FaStethoscope, text: 'Autonomous Consultation', color: 'green' }
      ]
    },
    {
      label: 'Enhanced Multimodal AI',
      icon: FaBrain,
      color: 'cyan',
      action: () => setView('enhancedMultimodalAI'),
      description: 'Advanced multimodal fusion, explainability, clinical decision support, and edge AI.',
      badge: 'Enhanced',
      gradient: 'linear(135deg, cyan.500, blue.400)',
      animation: holographicFloat,
      features: [
        { icon: FaBrain, text: 'Multimodal Fusion', color: 'cyan' },
        { icon: FiEye, text: 'Explainability', color: 'blue' },
        { icon: FiActivity, text: 'Clinical Support', color: 'green' },
        { icon: FiZap, text: 'Edge AI', color: 'yellow' }
      ]
    },
    {
      label: 'IoT Health Dashboard',
      icon: FiDatabase,
      color: 'teal',
      action: () => setView('iotDashboard'),
      description: 'Real-time health monitoring from wearable devices and IoT sensors.',
      badge: 'IoT',
      gradient: 'linear(135deg, teal.500, blue.400)',
      animation: holographicFloat,
      features: [
        { icon: FiDatabase, text: 'Wearable Integration', color: 'teal' },
        { icon: FaHeartbeat, text: 'Real-time Monitoring', color: 'red' },
        { icon: FaChartLine, text: 'Health Analytics', color: 'blue' }
      ]
    },
  ];

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'up': return FiTrendingUp;
      case 'down': return FiTrendingDown;
      default: return FiActivity;
    }
  };

  return (
    <Layout user={user} onLogout={onLogout}>
      <Box position="relative" minH="100vh">
        {/* Revolutionary Holographic Background Elements */}
        {holographicElements.map((element) => (
          <Box
            key={element.id}
            position="absolute"
            left={`${element.x}%`}
            top={`${element.y}%`}
            opacity={0.05}
            zIndex={0}
            animation={`${holographicFloat} ${5 + Math.random() * 5}s infinite ease-in-out`}
          >
            <Icon
              as={getHolographicIcon(element.type)}
              boxSize={6}
              color="spatial.primary"
              filter="blur(1px)"
            />
          </Box>
        ))}

        {/* Main Content */}
        <Box position="relative" zIndex={1}>
          {/* Welcome Section - Professional, Sleek, and Minimal */}
          <Box
            as="section"
            position="relative"
            borderRadius="xl"
            p={{ base: 3, md: 5 }}
            mb={6}
            bgGradient="linear(90deg, rgba(102,126,234,0.97) 0%, rgba(118,75,162,0.95) 100%)"
            boxShadow="0 2px 12px rgba(76, 110, 245, 0.10)"
            display="flex"
            flexDirection={{ base: 'column', md: 'row' }}
            alignItems={{ base: 'flex-start', md: 'center' }}
            justifyContent="space-between"
            gap={4}
            overflow="visible"
          >
            {/* Left: Welcome Message and Controls */}
            <Box flex="1" minW={0}>
              <Text
                fontSize={{ base: 'lg', md: '2xl' }}
                fontWeight="bold"
                color="gray.100"
                mb={1}
                letterSpacing="tight"
                lineHeight={1.1}
                as="h1"
              >
                Welcome back,{' '}
                <Box as="span" color="#fcb69f" fontWeight="extrabold" display="inline">
                  {getUserDisplayName().replace(/\b\w/g, l => l.toUpperCase())}
                </Box>!
                <Box as="span" ml={1} fontSize="lg">👋</Box>
              </Text>
              <Text
                fontSize={{ base: 'xs', md: 'sm' }}
                color="whiteAlpha.900"
                opacity={0.98}
                mb={2}
                fontWeight="medium"
                letterSpacing="tight"
              >
                Your AI health companion is ready to assist you
              </Text>
              <Flex gap={1} flexWrap="wrap" mb={2}>
                <Badge colorScheme="green" variant="solid" fontSize="xs" px={1} py={0.5} borderRadius="full">
                  <Icon as={FiCheckCircle} mr={0.5} fontSize="xs" /> Verified
                </Badge>
                <Badge colorScheme="purple" variant="solid" fontSize="xs" px={1} py={0.5} borderRadius="full">
                  <Icon as={FaCrown} mr={0.5} fontSize="xs" /> Premium
                </Badge>
                <Badge colorScheme="blue" variant="solid" fontSize="xs" px={1} py={0.5} borderRadius="full">
                  <Icon as={FaUserMd} mr={0.5} fontSize="xs" />
                  {user?.email?.includes('doctor') || user?.fullName?.includes('Dr') ? 'Cardiologist' : user?.email?.includes('nurse') || user?.fullName?.includes('Nurse') ? 'Nurse' : 'Patient'}
                </Badge>
              </Flex>
              <Menu>
                <MenuButton
                  as={Button}
                  variant="ghost"
                  size="xs"
                  color="gray.100"
                  _hover={{ bg: 'rgba(255,255,255,0.1)' }}
                  _active={{ bg: 'rgba(255,255,255,0.2)' }}
                  rightIcon={<Icon as={FiGlobe} fontSize="xs" />}
                  fontSize="xs"
                  px={1}
                  py={0.5}
                >
                  {selectedLanguage}
                </MenuButton>
                <MenuList
                  bg="black"
                  border="none"
                  boxShadow="0 4px 12px rgba(0,0,0,0.10)"
                  borderRadius="md"
                  py={0.5}
                >
                  {SUPPORTED_LANGUAGES.map((lang) => (
                    <MenuItem
                      key={lang.code}
                      onClick={() => setSelectedLanguage(lang.label)}
                      fontSize="xs"
                      py={1}
                      px={1.5}
                      _hover={{ bg: 'blue.50' }}
                      _focus={{ bg: 'blue.50' }}
                    >
                      <Flex align="center" gap={1}>
                        <Text fontSize="xs">{lang.code}</Text>
                        <Text color="gray.700" fontSize="xs">{lang.label}</Text>
                      </Flex>
                    </MenuItem>
                  ))}
                </MenuList>
              </Menu>
            </Box>
            {/* Right: Health Score & Status - Horizontal, Integrated */}
            <Flex gap={3} align="center" minW={0}>
              <Box
                bgGradient="linear(90deg, rgba(255,255,255,0.18) 0%, rgba(162,210,255,0.13) 100%)"
                borderRadius="lg"
                px={4}
                py={2}
                minW="120px"
                boxShadow="0 1px 6px rgba(76,110,245,0.08)"
                display="flex"
                alignItems="center"
                gap={2}
              >
                <Icon as={FaBrain} color="green.300" fontSize="lg" />
                <Box>
                  <Text fontSize="xs" color="gray.100" fontWeight="bold">
                    AI Health
                  </Text>
                  <Text fontSize="md" color="green.300" fontWeight="extrabold">
                    {stats[0].value}
                  </Text>
                </Box>
              </Box>
              <Box
                bgGradient="linear(90deg, rgba(255,255,255,0.18) 0%, rgba(162,210,255,0.13) 100%)"
                borderRadius="lg"
                px={4}
                py={2}
                minW="120px"
                boxShadow="0 1px 6px rgba(76,110,245,0.08)"
                display="flex"
                alignItems="center"
                gap={2}
              >
                <Icon as={FiActivity} color="blue.200" fontSize="lg" />
                <Box>
                  <Text fontSize="xs" color="gray.100" fontWeight="bold">
                    Status
                  </Text>
                  <Text fontSize="md" color="blue.200" fontWeight="bold">
                    {parseFloat(stats[0].value) > 90 ? "Stable" : "Monitor"}
                  </Text>
                </Box>
              </Box>
            </Flex>
          </Box>

          {/* Main Dashboard Content - Sectioned, Less Boxy */}
          <Grid templateColumns={{ base: '1fr', lg: '2fr 1fr' }} gap={8} mt={2}>
            {/* Left Column - Sectioned */}
            <Box as="section" display="flex" flexDirection="column" gap={6}>
              {/* Premium Spatial Navigation Section */}
              <Card
                bg={cardBgColor}
                borderRadius="2xl"
                boxShadow="0 8px 32px rgba(59, 130, 246, 0.10)"
                border="none"
                overflow="visible"
                position="relative"
                _hover={{ boxShadow: '0 12px 40px rgba(59, 130, 246, 0.13)' }}
                transition="box-shadow 0.3s"
              >
                {/* Enhanced Background Patterns */}
                <Box
                  position="absolute"
                  top={0}
                  right={0}
                  w="350px"
                  h="350px"
                  bg="linear(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(16, 185, 129, 0.15) 50%, rgba(139, 92, 246, 0.15) 100%)"
                  borderRadius="50%"
                  transform="translate(50%, -50%)"
                  zIndex={0}
                  animation={`${spatialRotate} 20s infinite linear`}
                />
                <Box
                  position="absolute"
                  bottom={0}
                  left={0}
                  w="250px"
                  h="250px"
                  bg="linear(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(59, 130, 246, 0.15) 50%, rgba(245, 158, 11, 0.15) 100%)"
                  borderRadius="50%"
                  transform="translate(-50%, 50%)"
                  zIndex={0}
                  animation={`${spatialRotate} 25s infinite linear reverse`}
                />
                <Box
                  position="absolute"
                  top="50%"
                  left="50%"
                  w="150px"
                  h="150px"
                  bg="linear(135deg, rgba(139, 92, 246, 0.1) 0%, rgba(239, 68, 68, 0.1) 100%)"
                  borderRadius="50%"
                  transform="translate(-50%, -50%)"
                  zIndex={0}
                  animation={`${holographicFloat} 8s infinite ease-in-out`}
                />
                
                {/* Enhanced Importance Indicators */}
                <Box
                  position="absolute"
                  top={4}
                  right={4}
                  zIndex={3}
                  animation={`${holographicFloat} 3s infinite ease-in-out`}
                >
                  <Badge 
                    colorScheme="red" 
                    variant="solid" 
                    fontSize="xs" 
                    px={4} 
                    py={2} 
                    borderRadius="full" 
                    fontWeight="bold"
                    boxShadow="0 6px 16px rgba(239, 68, 68, 0.4)"
                    border="2px solid rgba(255,255,255,0.4)"
                    backdropFilter="blur(10px)"
                    _hover={{
                      transform: 'scale(1.05)',
                      boxShadow: '0 8px 20px rgba(239, 68, 68, 0.5)'
                    }}
                    transition="all 0.3s"
                  >
                    <Icon as={FaStar} mr={1} boxSize={3} />
                    FEATURED
                  </Badge>
                </Box>
                
                {/* Corner Accent Elements */}
                <Box
                  position="absolute"
                  top={0}
                  left={0}
                  w="60px"
                  h="60px"
                  bg="linear(135deg, rgba(59, 130, 246, 0.2) 0%, transparent 100%)"
                  borderRadius="0 0 100% 0"
                  zIndex={1}
                />
                <Box
                  position="absolute"
                  bottom={0}
                  right={0}
                  w="60px"
                  h="60px"
                  bg="linear(135deg, transparent 0%, rgba(16, 185, 129, 0.2) 100%)"
                  borderRadius="100% 0 0 0"
                  zIndex={1}
                />
                
                {/* Floating Particles */}
                <Box
                  position="absolute"
                  top="20%"
                  left="10%"
                  w="4px"
                  h="4px"
                  bg="blue.400"
                  borderRadius="full"
                  zIndex={1}
                  animation={`${holographicFloat} 4s infinite ease-in-out`}
                  opacity={0.6}
                />
                <Box
                  position="absolute"
                  top="30%"
                  right="15%"
                  w="3px"
                  h="3px"
                  bg="green.400"
                  borderRadius="full"
                  zIndex={1}
                  animation={`${holographicFloat} 5s infinite ease-in-out`}
                  opacity={0.7}
                />
                <Box
                  position="absolute"
                  bottom="25%"
                  left="20%"
                  w="2px"
                  h="2px"
                  bg="purple.400"
                  borderRadius="full"
                  zIndex={1}
                  animation={`${holographicFloat} 6s infinite ease-in-out`}
                  opacity={0.8}
                />
                
                {/* Interactive Holographic Grid */}
                <Box
                  position="absolute"
                  top="10%"
                  right="10%"
                  w="80px"
                  h="80px"
                  opacity={0.1}
                  zIndex={1}
                  _before={{
                    content: '""',
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    right: 0,
                    bottom: 0,
                    background: `
                      linear-gradient(90deg, transparent 49%, rgba(59, 130, 246, 0.3) 50%, transparent 51%),
                      linear-gradient(0deg, transparent 49%, rgba(59, 130, 246, 0.3) 50%, transparent 51%)
                    `,
                    backgroundSize: '20px 20px',
                    animation: `${spatialRotate} 30s infinite linear`
                  }}
                />
                
                {/* Advanced Particle System */}
                <Box position="absolute" top="20%" left="15%" zIndex={1}>
                  {Array.from({ length: 5 }, (_, i) => (
                    <Box
                      key={i}
                      position="absolute"
                      w={`${2 + i}px`}
                      h={`${2 + i}px`}
                      bg={`hsl(${200 + i * 30}, 70%, 60%)`}
                      borderRadius="full"
                      animation={`${holographicFloat} ${3 + i}s infinite ease-in-out`}
                      opacity={0.6 - i * 0.1}
                      left={`${i * 10}px`}
                      top={`${i * 8}px`}
                    />
                  ))}
                </Box>
                
                {/* DNA Helix Animation */}
                <Box position="absolute" bottom="20%" right="20%" zIndex={1} opacity={0.3}>
                  <VStack spacing={1}>
                    {Array.from({ length: 6 }, (_, i) => (
                      <Box
                        key={i}
                        w="2px"
                        h="8px"
                        bg={`hsl(${240 + i * 20}, 70%, 60%)`}
                        borderRadius="full"
                        animation={`${dnaHelix} ${4 + i * 0.5}s infinite ease-in-out`}
                        transform={`rotate(${i * 60}deg)`}
                      />
                    ))}
                  </VStack>
                </Box>
                
                {/* AI Energy Field */}
                <Box
                  position="absolute"
                  top="30%"
                  left="50%"
                  transform="translate(-50%, -50%)"
                  w="150px"
                  h="150px"
                  zIndex={1}
                  opacity={0.2}
                  _before={{
                    content: '""',
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    right: 0,
                    bottom: 0,
                    border: '1px solid rgba(59, 130, 246, 0.3)',
                    borderRadius: 'full',
                    animation: `${biometricPulse} 6s infinite ease-in-out`
                  }}
                  _after={{
                    content: '""',
                    position: 'absolute',
                    top: '25%',
                    left: '25%',
                    right: '25%',
                    bottom: '25%',
                    border: '1px solid rgba(16, 185, 129, 0.3)',
                    borderRadius: 'full',
                    animation: `${biometricPulse} 6s infinite ease-in-out 2s`
                  }}
                />
                
                {/* Holographic Data Stream */}
                <Box
                  position="absolute"
                  top="60%"
                  left="10%"
                  w="100px"
                  h="2px"
                  zIndex={1}
                  opacity={0.4}
                  _before={{
                    content: '""',
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    width: '100%',
                    height: '100%',
                    background: 'linear(90deg, transparent, rgba(59, 130, 246, 0.8), transparent)',
                    animation: `${holographicFloat} 2s infinite ease-in-out`
                  }}
                />
                
                {/* Neural Network Nodes */}
                <Box position="absolute" top="40%" right="25%" zIndex={1}>
                  {Array.from({ length: 4 }, (_, i) => (
                    <Box
                      key={i}
                      position="absolute"
                      w="3px"
                      h="3px"
                      bg="purple.400"
                      borderRadius="full"
                      animation={`${biometricPulse} ${2 + i}s infinite ease-in-out`}
                      left={`${i * 15}px`}
                      top={`${i * 10}px`}
                      _before={{
                        content: '""',
                        position: 'absolute',
                        top: '50%',
                        left: '50%',
                        transform: 'translate(-50%, -50%)',
                        width: '1px',
                        height: `${10 + i * 5}px`,
                        bg: 'rgba(139, 92, 246, 0.3)',
                        animation: `${holographicFloat} ${3 + i}s infinite ease-in-out`
                      }}
                    />
                  ))}
                </Box>
                
                {/* Energy Pulse Rings */}
                <Box
                  position="absolute"
                  top="50%"
                  left="50%"
                  transform="translate(-50%, -50%)"
                  zIndex={1}
                >
                  <Box
                    w="200px"
                    h="200px"
                    border="1px solid rgba(59, 130, 246, 0.2)"
                    borderRadius="full"
                    animation={`${biometricPulse} 4s infinite ease-in-out`}
                    opacity={0.3}
                  />
                  <Box
                    position="absolute"
                    top="50%"
                    left="50%"
                    transform="translate(-50%, -50%)"
                    w="150px"
                    h="150px"
                    border="1px solid rgba(16, 185, 129, 0.2)"
                    borderRadius="full"
                    animation={`${biometricPulse} 4s infinite ease-in-out 1s`}
                    opacity={0.2}
                  />
                  <Box
                    position="absolute"
                    top="50%"
                    left="50%"
                    transform="translate(-50%, -50%)"
                    w="100px"
                    h="100px"
                    border="1px solid rgba(139, 92, 246, 0.2)"
                    borderRadius="full"
                    animation={`${biometricPulse} 4s infinite ease-in-out 2s`}
                    opacity={0.1}
                  />
                </Box>
                
                <CardBody p={8} position="relative" zIndex={1}>
                  <VStack align="stretch" spacing={8}>
                    <HStack justify="space-between">
                      <VStack align="start" spacing={3}>
                        <HStack spacing={3} align="center">
                          <Box
                            p={3}
                            bg="linear(135deg, #3B82F6 0%, #10B981 100%)"
                            borderRadius="xl"
                            boxShadow="0 8px 20px rgba(59, 130, 246, 0.3)"
                            animation={`${biometricPulse} 3s infinite ease-in-out`}
                            _hover={{
                              transform: 'scale(1.1) rotate(5deg)',
                              boxShadow: '0 12px 30px rgba(59, 130, 246, 0.4)'
                            }}
                            transition="all 0.3s"
                            cursor="pointer"
                          >
                            <Icon as={FaRocket} color="blue.400" boxSize={6} />
                          </Box>
                          <VStack align="start" spacing={1}>
                            <HStack spacing={2} align="center">
                              <Heading size="lg" color={headingColor} fontWeight="black">
                                Spatial Navigation
                              </Heading>
                            </HStack>
                            <Text fontSize="sm" color={subHeadingColor} fontWeight="medium">
                              Your gateway to advanced healthcare
                            </Text>
                          </VStack>
                        </HStack>
                        <Text fontSize="md" color={subHeadingColor} fontWeight="semibold">
                          Access your AI healthcare tools
                        </Text>
                        <HStack spacing={2} flexWrap="wrap">
                            <Badge colorScheme="purple" variant="solid" fontSize="xs" px={3} py={1} borderRadius="full" fontWeight="bold">
                            <Icon as={FaCrown} mr={1} boxSize={3} />
                            Premium
                          </Badge>
                          <Badge colorScheme="red" variant="solid" fontSize="xs" px={3} py={1} borderRadius="full" fontWeight="bold">
                            <Icon as={FaStar} mr={1} boxSize={3} />
                            Essential
                          </Badge>
                          <Badge colorScheme="green" variant="solid" fontSize="xs" px={3} py={1} borderRadius="full" fontWeight="bold">
                            <Icon as={FaShieldAlt} mr={1} boxSize={3} />
                            Secure
                          </Badge>
                        </HStack>
                        
                        {/* Premium Statistics Bar */}
                        <HStack spacing={4} w="full" mt={2}>
                          <VStack spacing={1} flex={1}>
                            <HStack spacing={1}>
                              <Icon as={FaBrain} color="purple.400" boxSize={3} />
                              <Text fontSize="xs" color={mutedTextColor} fontWeight="bold">
                                AI Processing
                              </Text>
                            </HStack>
                            <Progress 
                              value={85} 
                              size="sm" 
                              colorScheme="purple" 
                              borderRadius="full"
                              bg="rgba(139, 92, 246, 0.1)"
                              sx={{
                                '& > div': {
                                  background: 'linear(135deg, #8B5CF6 0%, #A855F7 100%)',
                                  boxShadow: '0 2px 8px rgba(139, 92, 246, 0.3)'
                                }
                              }}
                            />
                            <Text fontSize="xs" color={mutedTextColor}>85% Active</Text>
                          </VStack>
                          
                          <VStack spacing={1} flex={1}>
                            <HStack spacing={1}>
                              <Icon as={FaShieldAlt} color="green.400" boxSize={3} />
                              <Text fontSize="xs" color={mutedTextColor} fontWeight="bold">
                                Security
                              </Text>
                            </HStack>
                            <Progress 
                              value={98} 
                              size="sm" 
                              colorScheme="green" 
                              borderRadius="full"
                              bg="rgba(16, 185, 129, 0.1)"
                              sx={{
                                '& > div': {
                                  background: 'linear(135deg, #10B981 0%, #059669 100%)',
                                  boxShadow: '0 2px 8px rgba(16, 185, 129, 0.3)'
                                }
                              }}
                            />
                            <Text fontSize="xs" color={mutedTextColor}>98% Secure</Text>
                          </VStack>
                          
                          <VStack spacing={1} flex={1}>
                            <HStack spacing={1}>
                              <Icon as={FaRocket} color="blue.400" boxSize={3} />
                              <Text fontSize="xs" color={mutedTextColor} fontWeight="bold">
                                Performance
                              </Text>
                            </HStack>
                            <Progress 
                              value={92} 
                              size="sm" 
                              colorScheme="blue" 
                              borderRadius="full"
                              bg="rgba(59, 130, 246, 0.1)"
                              sx={{
                                '& > div': {
                                  background: 'linear(135deg, #3B82F6 0%, #2563EB 100%)',
                                  boxShadow: '0 2px 8px rgba(59, 130, 246, 0.3)'
                                }
                              }}
                            />
                            <Text fontSize="xs" color={mutedTextColor}>92% Optimal</Text>
                          </VStack>
                        </HStack>
                      </VStack>
                      
                      {/* Predictive Alerts Bell */}
                      <VStack spacing={2}>
                        <Box
                          position="relative"
                          p={3}
                          bg="linear(135deg, #3B82F6 0%, #10B981 100%)"
                          borderRadius="xl"
                          boxShadow="0 8px 20px rgba(59, 130, 246, 0.3)"
                          cursor="pointer"
                          _hover={{ transform: 'scale(1.05)', boxShadow: '0 12px 30px rgba(59, 130, 246, 0.4)' }}
                          transition="all 0.3s"
                        >
                          <Icon as={FiBell} color="red" boxSize={6} />
                          <Box
                            position="absolute"
                            top={-2}
                            right={-2}
                            w={4}
                            h={4}
                            bg={vitalityRed}
                            borderRadius="full"
                            display="flex"
                            alignItems="center"
                            justifyContent="center"
                          >
                            <Text fontSize="xs" color="white" fontWeight="bold">2</Text>
                          </Box>
                        </Box>
                        <HStack spacing={2} align="center">
                          <Text fontSize="xs" color={mutedTextColor} fontWeight="medium">
                            Predictive Alerts
                          </Text>
                        </HStack>
                      </VStack>
                    </HStack>
                    
                    {/* Enhanced: Predictive Analytics Section */}
                    {analyticsEnabled && aiService.isMCPEnhanced && aiService.isMCPEnhanced() && (
                      <Box mb={6}>
                        <HStack justify="space-between" align="center" mb={4}>
                          <HStack spacing={2}>
                            <Icon as={FiTarget} color="purple.500" boxSize={5} />
                            <Text fontSize="lg" fontWeight="bold" color={headingColor}>
                              Predictive Health Analytics
                            </Text>
                            <Badge colorScheme="purple" variant="solid" fontSize="xs">
                              AI-Powered
                            </Badge>
                          </HStack>
                          <Button
                            size="sm"
                            variant="outline"
                            colorScheme="purple"
                            leftIcon={<Icon as={FiZap} />}
                            onClick={loadPredictiveAnalytics}
                            isLoading={predictiveAnalytics.loading}
                            loadingText="Analyzing..."
                          >
                            Refresh Analysis
                          </Button>
                        </HStack>

                        {predictiveAnalytics.error && (
                          <Alert status="warning" borderRadius="md" mb={4}>
                            <AlertIcon />
                            <AlertTitle fontSize="sm">Analytics Unavailable</AlertTitle>
                            <AlertDescription fontSize="xs">
                              {predictiveAnalytics.error}
                            </AlertDescription>
                          </Alert>
                        )}

                        <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} spacing={4} mb={6}>
                          {/* Disease Risk Prediction */}
                          <Card
                            bg={cardBgColor}
                            border="2px solid"
                            borderColor="purple.200"
                            borderRadius="xl"
                            overflow="hidden"
                            position="relative"
                            _hover={{ 
                              transform: 'translateY(-4px)',
                              boxShadow: '0 12px 30px rgba(139, 92, 246, 0.2)'
                            }}
                            transition="all 0.3s"
                          >
                            <CardBody p={4}>
                              <VStack spacing={3} align="stretch">
                                <HStack justify="space-between">
                                  <HStack spacing={2}>
                                    <Icon as={FaExclamationTriangle} color="orange.500" boxSize={4} />
                                    <Text fontSize="sm" fontWeight="semibold" color={headingColor}>
                                      Disease Risk
                                    </Text>
                                  </HStack>
                                  {predictiveAnalytics.loading ? (
                                    <Spinner size="sm" color="purple.500" />
                                  ) : (
                                    <Badge
                                      colorScheme={
                                        predictiveAnalytics.diseaseRisk?.risk_level === 'low' ? 'green' :
                                        predictiveAnalytics.diseaseRisk?.risk_level === 'moderate' ? 'yellow' :
                                        predictiveAnalytics.diseaseRisk?.risk_level === 'high' ? 'red' : 'gray'
                                      }
                                      variant="solid"
                                      fontSize="xs"
                                    >
                                      {predictiveAnalytics.diseaseRisk?.risk_level || 'Unknown'}
                                    </Badge>
                                  )}
                                </HStack>

                                {predictiveAnalytics.diseaseRisk ? (
                                  <VStack spacing={2} align="stretch">
                                    <HStack justify="space-between">
                                      <Text fontSize="xs" color={mutedTextColor}>Risk Score:</Text>
                                      <Text fontSize="sm" fontWeight="bold" color={headingColor}>
                                        {Math.round(predictiveAnalytics.diseaseRisk.risk_score * 100)}%
                                      </Text>
                                    </HStack>
                                    <Progress
                                      value={predictiveAnalytics.diseaseRisk.risk_score * 100}
                                      colorScheme={
                                        predictiveAnalytics.diseaseRisk.risk_level === 'low' ? 'green' :
                                        predictiveAnalytics.diseaseRisk.risk_level === 'moderate' ? 'yellow' : 'red'
                                      }
                                      size="sm"
                                      borderRadius="full"
                                    />
                                    <Text fontSize="xs" color={mutedTextColor}>
                                      {predictiveAnalytics.diseaseRisk.disease_type} prediction
                                    </Text>
                                  </VStack>
                                ) : (
                                  <Box textAlign="center" py={4}>
                                    <Icon as={FaFlask} color="gray.400" boxSize={8} mb={2} />
                                    <Text fontSize="xs" color={mutedTextColor}>
                                      No risk data available
                                    </Text>
                                  </Box>
                                )}
                              </VStack>
                            </CardBody>
                          </Card>

                          {/* Patient Deterioration Risk */}
                          <Card
                            bg={cardBgColor}
                            border="2px solid"
                            borderColor="red.200"
                            borderRadius="xl"
                            overflow="hidden"
                            position="relative"
                            _hover={{ 
                              transform: 'translateY(-4px)',
                              boxShadow: '0 12px 30px rgba(239, 68, 68, 0.2)'
                            }}
                            transition="all 0.3s"
                          >
                            <CardBody p={4}>
                              <VStack spacing={3} align="stretch">
                                <HStack justify="space-between">
                                  <HStack spacing={2}>
                                    <Icon as={FaClock} color="red.500" boxSize={4} />
                                    <Text fontSize="sm" fontWeight="semibold" color={headingColor}>
                                      Deterioration Risk
                                    </Text>
                                  </HStack>
                                  {predictiveAnalytics.loading ? (
                                    <Spinner size="sm" color="red.500" />
                                  ) : (
                                    <Badge
                                      colorScheme={
                                        predictiveAnalytics.deteriorationRisk?.deterioration_probability < 0.3 ? 'green' :
                                        predictiveAnalytics.deteriorationRisk?.deterioration_probability < 0.7 ? 'yellow' : 'red'
                                      }
                                      variant="solid"
                                      fontSize="xs"
                                    >
                                      {predictiveAnalytics.deteriorationRisk?.deterioration_probability < 0.3 ? 'Low' :
                                       predictiveAnalytics.deteriorationRisk?.deterioration_probability < 0.7 ? 'Medium' : 'High'}
                                    </Badge>
                                  )}
                                </HStack>

                                {predictiveAnalytics.deteriorationRisk ? (
                                  <VStack spacing={2} align="stretch">
                                    <HStack justify="space-between">
                                      <Text fontSize="xs" color={mutedTextColor}>Probability:</Text>
                                      <Text fontSize="sm" fontWeight="bold" color={headingColor}>
                                        {Math.round(predictiveAnalytics.deteriorationRisk.deterioration_probability * 100)}%
                                      </Text>
                                    </HStack>
                                    <CircularProgress
                                      value={predictiveAnalytics.deteriorationRisk.deterioration_probability * 100}
                                      color={
                                        predictiveAnalytics.deteriorationRisk.deterioration_probability < 0.3 ? 'green.400' :
                                        predictiveAnalytics.deteriorationRisk.deterioration_probability < 0.7 ? 'yellow.400' : 'red.400'
                                      }
                                      size="60px"
                                      thickness="8px"
                                    >
                                      <CircularProgressLabel fontSize="xs" fontWeight="bold">
                                        {Math.round(predictiveAnalytics.deteriorationRisk.deterioration_probability * 100)}%
                                      </CircularProgressLabel>
                                    </CircularProgress>
                                    <Text fontSize="xs" color={mutedTextColor}>
                                      Next {predictiveAnalytics.deteriorationRisk.time_to_deterioration_hours}h
                                    </Text>
                                  </VStack>
                                ) : (
                                  <Box textAlign="center" py={4}>
                                    <Icon as={FaFlask} color="gray.400" boxSize={8} mb={2} />
                                    <Text fontSize="xs" color={mutedTextColor}>
                                      No deterioration data
                                    </Text>
                                  </Box>
                                )}
                              </VStack>
                            </CardBody>
                          </Card>

                          {/* AI Recommendations */}
                          <Card
                            bg={cardBgColor}
                            border="2px solid"
                            borderColor="blue.200"
                            borderRadius="xl"
                            overflow="hidden"
                            position="relative"
                            _hover={{ 
                              transform: 'translateY(-4px)',
                              boxShadow: '0 12px 30px rgba(59, 130, 246, 0.2)'
                            }}
                            transition="all 0.3s"
                          >
                            <CardBody p={4}>
                              <VStack spacing={3} align="stretch">
                                <HStack justify="space-between">
                                  <HStack spacing={2}>
                                    <Icon as={FaBrain} color="blue.500" boxSize={4} />
                                    <Text fontSize="sm" fontWeight="semibold" color={headingColor}>
                                      AI Recommendations
                                    </Text>
                                  </HStack>
                                  <Badge colorScheme="blue" variant="solid" fontSize="xs">
                                    Smart
                                  </Badge>
                                </HStack>

                                {predictiveAnalytics.diseaseRisk?.recommendations ? (
                                  <VStack spacing={2} align="stretch">
                                    {predictiveAnalytics.diseaseRisk.recommendations.slice(0, 3).map((rec: any, index: number) => (
                                      <HStack key={index} spacing={2} align="start">
                                        <Icon
                                          as={FaCheckCircle}
                                          color={rec.priority === 'high' ? 'red.500' : rec.priority === 'medium' ? 'yellow.500' : 'green.500'}
                                          boxSize={3}
                                          mt={0.5}
                                        />
                                        <Text fontSize="xs" color={bodyTextColor} lineHeight={1.4}>
                                          {rec.recommendation}
                                        </Text>
                                      </HStack>
                                    ))}
                                  </VStack>
                                ) : (
                                  <Box textAlign="center" py={4}>
                                    <Icon as={FaBrain} color="gray.400" boxSize={8} mb={2} />
                                    <Text fontSize="xs" color={mutedTextColor}>
                                      No recommendations available
                                    </Text>
                                  </Box>
                                )}
                              </VStack>
                            </CardBody>
                          </Card>
                        </SimpleGrid>
                      </Box>
                    )}

                    <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                      {quickActions.map((action, index) => (
                        <Card
                          key={index}
                          cursor="pointer"
                          onClick={action.action}
                          _hover={{ 
                            transform: 'translateY(-8px) scale(1.03)',
                            boxShadow: '0 25px 60px rgba(0,0,0,0.25), 0 0 0 2px rgba(59, 130, 246, 0.3)',
                            borderColor: 'blue.300'
                          }}
                          transition="all 0.5s cubic-bezier(0.4, 0, 0.2, 1)"
                          overflow="hidden"
                          bg={cardBgColor}
                          border="2px solid"
                          borderColor={cardBorderColor}
                          borderRadius="2xl"
                          boxShadow="0 10px 30px rgba(0,0,0,0.12)"
                          position="relative"
                          _before={{
                            content: '""',
                            position: 'absolute',
                            top: 0,
                            left: 0,
                            right: 0,
                            height: '4px',
                            background: action.gradient,
                            zIndex: 1
                          }}
                          _after={{
                            content: '""',
                            position: 'absolute',
                            top: '4px',
                            left: '50%',
                            transform: 'translateX(-50%)',
                            width: '40px',
                            height: '2px',
                            background: 'linear(90deg, transparent 0%, rgba(59, 130, 246, 0.6) 50%, transparent 100%)',
                            borderRadius: 'full',
                            zIndex: 1,
                            animation: `${holographicFloat} 3s infinite ease-in-out`
                          }}
                        >
                          {/* Enhanced Card Background Patterns */}
                          <Box
                            position="absolute"
                            top={0}
                            right={0}
                            w="120px"
                            h="120px"
                            bg={`${action.gradient}15`}
                            borderRadius="50%"
                            transform="translate(30%, -30%)"
                            zIndex={0}
                            animation={`${holographicFloat} ${4 + index}s infinite ease-in-out`}
                          />
                          <Box
                            position="absolute"
                            bottom={0}
                            left={0}
                            w="80px"
                            h="80px"
                            bg={`${action.gradient}10`}
                            borderRadius="50%"
                            transform="translate(-30%, 30%)"
                            zIndex={0}
                            animation={`${spatialRotate} ${8 + index * 2}s infinite linear`}
                          />
                          
                          {/* Floating Icons */}
                          <Box
                            position="absolute"
                            top="15%"
                            right="10%"
                            zIndex={1}
                            opacity={0.6}
                            animation={`${holographicFloat} ${5 + index}s infinite ease-in-out`}
                          >
                            <Icon as={action.icon} boxSize={4} color={`${action.color}.400`} />
                          </Box>
                          
                          {/* Energy Lines */}
                          <Box
                            position="absolute"
                            top="50%"
                            left="0"
                            w="100%"
                            h="1px"
                            bg="linear(90deg, transparent 0%, rgba(59, 130, 246, 0.3) 50%, transparent 100%)"
                            zIndex={0}
                            animation={`${holographicFloat} 4s infinite ease-in-out`}
                          />
                          
                          {/* Corner Accents */}
                          <Box
                            position="absolute"
                            top={0}
                            left={0}
                            w="20px"
                            h="20px"
                            bg={`${action.gradient}20`}
                            borderRadius="0 0 100% 0"
                            zIndex={1}
                          />
                          <Box
                            position="absolute"
                            bottom={0}
                            right={0}
                            w="20px"
                            h="20px"
                            bg={`${action.gradient}20`}
                            borderRadius="100% 0 0 0"
                            zIndex={1}
                          />
                          
                          {/* Compact Card Body */}
                          <CardBody p={6} position="relative" zIndex={2}>
                            <VStack spacing={4} align="start">
                              {/* Enhanced Header */}
                              <HStack spacing={3} w="full">
                                <Box
                                  p={2}
                                  bg={action.gradient}
                                  borderRadius="lg"
                                  boxShadow={`0 4px 12px ${action.color}.40030`}
                                  _hover={{
                                    transform: 'scale(1.1) rotate(10deg)',
                                    boxShadow: `0 6px 16px ${action.color}.40040`
                                  }}
                                  transition="all 0.3s"
                                >
                                  <Icon as={action.icon} color="'blue.800" boxSize={5} />
                                </Box>
                                <VStack align="start" spacing={1} flex={1}>
                                  <Text fontSize="md" color={headingColor} fontWeight="bold">
                                    {action.label}
                                  </Text>
                                  <Badge 
                                    colorScheme={action.color} 
                                    variant="solid" 
                                    fontSize="xs" 
                                    px={2} 
                                    py={1} 
                                    borderRadius="full" 
                                    fontWeight="bold"
                                    boxShadow={`0 2px 6px ${action.color}.40030`}
                                  >
                                    {action.badge}
                                  </Badge>
                                </VStack>
                              </HStack>
                              
                              {/* Enhanced Description */}
                              <Text fontSize="sm" color={bodyTextColor} lineHeight="1.6" fontWeight="medium">
                                {action.description}
                              </Text>
                              
                              {/* Enhanced Features with Icons */}
                              <VStack spacing={2} align="start" w="full">
                                {action.features.map((feature, featureIndex) => (
                                  <HStack key={featureIndex} spacing={3} w="full">
                                    <Box
                                      w="3px"
                                      h="3px"
                                      bg={`${feature.color}.400`}
                                      borderRadius="full"
                                      flexShrink={0}
                                      mt={1}
                                      boxShadow={`0 0 6px ${feature.color}.400`}
                                      animation={`${biometricPulse} ${2 + featureIndex}s infinite ease-in-out`}
                                    />
                                    <Text fontSize="xs" color={mutedTextColor} fontWeight="medium">
                                      {feature.text}
                                    </Text>
                                  </HStack>
                                ))}
                              </VStack>
                              
                              {/* Enhanced Action Button */}
                              <Button
                                size="md"
                                bg={action.gradient}
                                color="black"
                                variant="solid"
                                w="full"
                                borderRadius="lg"
                                _hover={{ 
                                  transform: 'translateY(-2px)', 
                                  boxShadow: `0 8px 20px ${action.color}.40040`,
                                  filter: 'brightness(1.1)',
                                  _before: {
                                    left: '100%'
                                  }
                                }}
                                _active={{
                                  transform: 'translateY(0px)',
                                  boxShadow: `0 4px 12px ${action.color}.40030`
                                }}
                                transition="all 0.3s cubic-bezier(0.4, 0, 0.2, 1)"
                                fontWeight="bold"
                                fontSize="sm"
                                py={4}
                                position="relative"
                                overflow="hidden"
                                _before={{
                                  content: '""',
                                  position: 'absolute',
                                  top: 0,
                                  left: '-100%',
                                  width: '100%',
                                  height: '100%',
                                  background: 'linear(90deg, transparent, rgba(255,255,255,0.2), transparent)',
                                  transition: 'left 0.5s',
                                  zIndex: 1
                                }}
                              >
                                <Box position="relative" zIndex={2}>
                                  <Icon as={action.icon} mr={2} boxSize={4} />
                                  Access {action.label}
                                </Box>
                              </Button>
                              
                              {/* Status Indicator */}
                              <HStack spacing={2} w="full" justify="center">
                                <Box
                                  w="2px"
                                  h="2px"
                                  bg="green.400"
                                  borderRadius="full"
                                  animation={`${biometricPulse} 2s infinite ease-in-out`}
                                />
                                <Box
                                  w="2px"
                                  h="2px"
                                  bg="green.400"
                                  borderRadius="full"
                                  animation={`${biometricPulse} 2s infinite ease-in-out 1s`}
                                />
                              </HStack>
                            </VStack>
                          </CardBody>
                        </Card>
                      ))}
                    </SimpleGrid>
                  </VStack>
                </CardBody>
              </Card>

              {/* Live Conversation Hub */}
              <Box as="section" mt={6}>
                <Card
                  bg={cardBgColor}
                  borderRadius="2xl"
                  boxShadow="0 8px 32px rgba(59, 130, 246, 0.10)"
                  border="2px solid"
                  borderColor="teal.200"
                  overflow="visible"
                  position="relative"
                  _hover={{ 
                    boxShadow: '0 12px 40px rgba(59, 130, 246, 0.15)',
                    borderColor: 'teal.300'
                  }}
                  transition="all 0.3s"
                >
                  {/* Animated Border */}
                  <Box
                    position="absolute"
                    top={0}
                    left={0}
                    right={0}
                    bottom={0}
                    borderRadius="2xl"
                    bg="linear(90deg, transparent, rgba(20, 184, 166, 0.1), transparent)"
                    animation={`${holographicFloat} 3s infinite ease-in-out`}
                    zIndex={0}
                  />
                  
                  <CardBody p={6} position="relative" zIndex={1}>
                    <VStack align="stretch" spacing={6}>
                      <HStack justify="space-between">
                        <VStack align="start" spacing={1}>
                          <HStack spacing={3} align="center">
                            <Box
                              p={3}
                              bg="linear(135deg, #14B8A6 0%, #0D9488 100%)"
                              borderRadius="xl"
                              boxShadow="0 8px 20px rgba(20, 184, 166, 0.3)"
                              animation={`${biometricPulse} 3s infinite ease-in-out`}
                            >
                              <Icon as={FaComments} color="white" boxSize={6} />
                            </Box>
                            <VStack align="start" spacing={1}>
                              <Text fontSize="xl" fontWeight="bold" color={headingColor}>
                                Live Conversation Hub
                              </Text>
                              <Text fontSize="sm" color={subHeadingColor}>
                                Connect with AI or human healthcare professionals
                              </Text>
                            </VStack>
                          </HStack>
                        </VStack>
                        <Badge colorScheme="teal" variant="solid" fontSize="xs" px={3} py={1} borderRadius="full" fontWeight="bold">
                          <Icon as={FaComments} mr={1} boxSize={3} />
                          Live
                        </Badge>
                      </HStack>

                      <SimpleGrid columns={{ base: 1, md: 3 }} spacing={4}>


                        {/* Human Agent Chat */}
                        <Card
                          cursor="pointer"
                          onClick={() => setView('humanAgentConversation')}
                          _hover={{ 
                            transform: 'translateY(-4px)',
                            boxShadow: '0 15px 35px rgba(245, 101, 101, 0.25)',
                            borderColor: 'red.300'
                          }}
                          transition="all 0.3s"
                          bg="rgba(245, 101, 101, 0.05)"
                          border="2px solid"
                          borderColor="red.200"
                          borderRadius="xl"
                        >
                          <CardBody p={5}>
                            <VStack spacing={4} align="start">
                              <HStack spacing={3}>
                                <Box
                                  p={2}
                                  bg="linear(135deg, #F56565 0%, #E53E3E 100%)"
                                  borderRadius="lg"
                                  boxShadow="0 4px 12px rgba(245, 101, 101, 0.3)"
                                >
                                  <Icon as={FaUserFriends} color="white" boxSize={5} />
                                </Box>
                                <VStack align="start" spacing={1}>
                                  <Text fontSize="lg" fontWeight="bold" color={headingColor}>
                                    Human Agent Chat
                                  </Text>
                                  <Badge colorScheme="red" variant="solid" fontSize="xs">
                                    Live
                                  </Badge>
                                </VStack>
                              </HStack>
                              <Text fontSize="sm" color={bodyTextColor}>
                                Connect with real healthcare professionals for personalized care
                              </Text>
                              <HStack spacing={2} flexWrap="wrap">
                                <Badge colorScheme="red" variant="outline" fontSize="xs">
                                  <Icon as={FaVideo} mr={1} boxSize={3} />
                                  Video
                                </Badge>
                                <Badge colorScheme="orange" variant="outline" fontSize="xs">
                                  <Icon as={FaShieldAlt} mr={1} boxSize={3} />
                                  Escalate
                                </Badge>
                                <Badge colorScheme="purple" variant="outline" fontSize="xs">
                                  <Icon as={FaUserFriends} mr={1} boxSize={3} />
                                  Human
                                </Badge>
                              </HStack>
                            </VStack>
                          </CardBody>
                        </Card>

                        {/* Demo & Test */}
                        <Card
                          cursor="pointer"
                          onClick={() => setView('aiVoiceDoctor')}
                          _hover={{ 
                            transform: 'translateY(-4px)',
                            boxShadow: '0 15px 35px rgba(147, 51, 234, 0.25)',
                            borderColor: 'purple.300'
                          }}
                          transition="all 0.3s"
                          bg="rgba(147, 51, 234, 0.05)"
                          border="2px solid"
                          borderColor="purple.200"
                          borderRadius="xl"
                        >
                          <CardBody p={5}>
                            <VStack spacing={4} align="start">
                              <HStack spacing={3}>
                                <Box
                                  p={2}
                                  bg="linear(135deg, #9333EA 0%, #7C3AED 100%)"
                                  borderRadius="lg"
                                  boxShadow="0 4px 12px rgba(147, 51, 234, 0.3)"
                                >
                                  <Icon as={FaRocket} color="white" boxSize={5} />
                                </Box>
                                <VStack align="start" spacing={1}>
                                  <Text fontSize="lg" fontWeight="bold" color={headingColor}>
                                    Demo & Test
                                  </Text>
                                  <Badge colorScheme="purple" variant="solid" fontSize="xs">
                                    New
                                  </Badge>
                                </VStack>
                              </HStack>
                              <Text fontSize="sm" color={bodyTextColor}>
                                Test advanced AI features with comprehensive demo scenarios
                              </Text>
                              <HStack spacing={2} flexWrap="wrap">
                                <Badge colorScheme="purple" variant="outline" fontSize="xs">
                                  <Icon as={FaRocket} mr={1} boxSize={3} />
                                  Demo
                                </Badge>
                                <Badge colorScheme="blue" variant="outline" fontSize="xs">
                                  <Icon as={FiGlobe} mr={1} boxSize={3} />
                                  Multi-Lang
                                </Badge>
                                <Badge colorScheme="green" variant="outline" fontSize="xs">
                                  <Icon as={FaBrain} mr={1} boxSize={3} />
                                  AI Logic
                                </Badge>
                              </HStack>
                            </VStack>
                          </CardBody>
                        </Card>
                      </SimpleGrid>

                      {/* Status Indicators */}
                      <HStack spacing={4} justify="center">
                        <HStack spacing={2}>
                          <Box
                            w="2px"
                            h="2px"
                            bg="green.400"
                            borderRadius="full"
                            animation={`${biometricPulse} 2s infinite ease-in-out`}
                          />
                          <Text fontSize="xs" color={mutedTextColor}>
                            AI Available
                          </Text>
                        </HStack>
                        <HStack spacing={2}>
                          <Box
                            w="2px"
                            h="2px"
                            bg="red.400"
                            borderRadius="full"
                            animation={`${biometricPulse} 2s infinite ease-in-out 1s`}
                          />
                          <Text fontSize="xs" color={mutedTextColor}>
                            Agents Online
                          </Text>
                        </HStack>
                      </HStack>
                    </VStack>
                  </CardBody>
                </Card>
              </Box>

              {/* Revolutionary Activity Feed */}
              <Box as="section" mt={2}>
                <Card variant="holographic">
                  <CardBody p={5}>
                    <VStack align="stretch" spacing={5}>
                      <HStack justify="space-between">
                        <VStack align="start" spacing={1}>
                          <Text fontSize="xl" fontWeight="bold" color={headingColor}>
                            AI Activity Feed
                          </Text>
                          <Text fontSize="sm" color={subHeadingColor}>
                            Your latest healthcare interactions
                          </Text>
                        </VStack>
                        <Button size="sm" variant="holographic">
                          View All
                        </Button>
                      </HStack>
                      
                      <VStack spacing={3} align="stretch">
                        {recentActivities.map((activity) => (
                          <Card
                            key={activity.id}
                            variant="holographic"
                            size="sm"
                            _hover={{ bg: 'rgba(255,255,255,0.1)' }}
                            transition="all 0.3s"
                          >
                            <CardBody p={4}>
                              <HStack spacing={4}>
                                <Box
                                  p={2}
                                  bg={`${activity.color}.500`}
                                  color="black"
                                  borderRadius="lg"
                                  animation={`${biometricPulse} 3s infinite ease-in-out`}
                                >
                                  <Icon as={activity.icon} boxSize={4} />
                                </Box>
                                <VStack align="start" spacing={1} flex={1}>
                                  <HStack justify="space-between" w="full">
                                    <Text fontSize="sm" fontWeight="bold" color={headingColor}>
                                      {activity.title}
                                    </Text>
                                    <Badge 
                                      variant="holographic"
                                      colorScheme={activity.color}
                                      fontSize="xs"
                                    >
                                      {activity.priority}
                                    </Badge>
                                  </HStack>
                                  <Text fontSize="xs" color={mutedTextColor}>
                                    {activity.description}
                                  </Text>
                                  <Text fontSize="xs" color={mutedTextColor}>
                                    {activity.time}
                                  </Text>
                                </VStack>
                                <Badge variant="holographic" colorScheme={activity.color}>
                                  {activity.status}
                                </Badge>
                              </HStack>
                            </CardBody>
                          </Card>
                        ))}
                      </VStack>
                    </VStack>
                  </CardBody>
                </Card>
              </Box>
            </Box>

            {/* Right Column - Sectioned */}
            <Box as="section" display="flex" flexDirection="column" gap={6}>

              {/* Organ Health Monitoring */}
              <Card
                bg={cardBgColor}
                borderRadius="2xl"
                boxShadow="0 8px 32px rgba(59, 130, 246, 0.10)"
                border="none"
                overflow="visible"
                position="relative"
                _hover={{ boxShadow: '0 12px 40px rgba(59, 130, 246, 0.13)' }}
                transition="box-shadow 0.3s"
              >
                <CardBody p={6}>
                  <VStack align="stretch" spacing={5}>
                    <HStack justify="space-between">
                      <VStack align="start" spacing={1}>
                        <Text fontSize="lg" fontWeight="bold" color={headingColor}>
                          Organ Health Status
                        </Text>
                        <Text fontSize="sm" color={subHeadingColor}>
                          AI-powered organ monitoring
                        </Text>
                      </VStack>
                      <Badge colorScheme="purple" variant="solid" fontSize="xs" px={3} py={1} borderRadius="full" fontWeight="bold">
                        <Icon as={FaBrain} mr={1} boxSize={3} />
                        AI
                      </Badge>
                    </HStack>
                    
                    <VStack spacing={3} align="stretch">
                      {activeOrgans.map((organ, index) => (
                        <HStack key={index} spacing={3} p={3} bg="rgba(59, 130, 246, 0.05)" borderRadius="lg" border="1px solid rgba(59, 130, 246, 0.1)">
                          <Box
                            p={2}
                            bg={`${organ.status === 'optimal' ? 'green' : organ.status === 'normal' ? 'blue' : 'orange'}.500`}
                            color="black"
                            borderRadius="lg"
                            boxShadow={`0 4px 12px ${organ.status === 'optimal' ? 'green' : organ.status === 'normal' ? 'blue' : 'orange'}.40030`}
                          >
                            <Icon as={organ.name === 'Heart' ? FiHeart : organ.name === 'Lungs' ? FaLungs : organ.name === 'Brain' ? FaBrain : organ.name === 'Liver' ? FaHospital : FaHospital} boxSize={4} />
                          </Box>
                          <VStack align="start" spacing={1} flex={1}>
                            <Text fontSize="sm" color={headingColor} fontWeight="bold">
                              {organ.name}
                            </Text>
                            <Text fontSize="xs" color={mutedTextColor}>
                              {organ.status} • {organ.value}% efficiency
                            </Text>
                          </VStack>
                          <Badge 
                            colorScheme={organ.status === 'optimal' ? 'green' : organ.status === 'normal' ? 'blue' : 'orange'} 
                            variant="solid" 
                            fontSize="xs" 
                            px={2} 
                            py={1} 
                            borderRadius="full" 
                            fontWeight="bold"
                          >
                            {organ.status}
                          </Badge>
                        </HStack>
                      ))}
                    </VStack>
                  </VStack>
                </CardBody>
              </Card>

              {/* Quick Stats */}
              <Box as="section" mt={2}>
                <Card bg={cardBgColor} border="2px solid" borderColor={cardBorderColor} boxShadow="0 20px 60px rgba(0,0,0,0.1)" borderRadius="3xl" overflow="hidden" position="relative">
                  <CardBody p={6}>
                    <VStack align="stretch" spacing={5}>
                      <HStack justify="space-between">
                        <VStack align="start" spacing={1}>
                          <Text fontSize="lg" fontWeight="bold" color={headingColor}>
                            Health Statistics
                          </Text>
                          <Text fontSize="sm" color={subHeadingColor}>
                            Your health metrics
                          </Text>
                        </VStack>
                        <Badge colorScheme="blue" variant="solid" fontSize="xs" px={3} py={1} borderRadius="full" fontWeight="bold">
                          <Icon as={FiBarChart} mr={1} boxSize={3} />
                          Stats
                        </Badge>
                      </HStack>
                      
                      <SimpleGrid columns={1} spacing={3}>
                        <HStack justify="space-between" p={3} bg="rgba(16, 185, 129, 0.05)" borderRadius="lg" border="1px solid rgba(16, 185, 129, 0.1)">
                          <HStack spacing={3}>
                            <Icon as={FiTrendingUp} color={accentColor} boxSize={4} />
                            <Text fontSize="sm" color={headingColor} fontWeight="bold">
                              BMI
                            </Text>
                          </HStack>
                          <Text fontSize="sm" color={headingColor} fontWeight="bold">
                            {biometricData.bmi.toFixed(2)}
                          </Text>
                        </HStack>
                        
                        <HStack justify="space-between" p={3} bg="rgba(59, 130, 246, 0.05)" borderRadius="lg" border="1px solid rgba(59, 130, 246, 0.1)">
                          <HStack spacing={3}>
                            <Icon as={FiActivity} color={primaryColor} boxSize={4} />
                            <Text fontSize="sm" color={headingColor} fontWeight="bold">
                              Glucose
                            </Text>
                          </HStack>
                          <Text fontSize="sm" color={headingColor} fontWeight="bold">
                            {biometricData.glucose.toFixed(2)} mg/dL
                          </Text>
                        </HStack>
                        
                        <HStack justify="space-between" p={3} bg="rgba(139, 92, 246, 0.05)" borderRadius="lg" border="1px solid rgba(139, 92, 246, 0.1)">
                          <HStack spacing={3}>
                            <Icon as={FaBrain} color="purple.400" boxSize={4} />
                            <Text fontSize="sm" color={headingColor} fontWeight="bold">
                              Sleep Quality
                            </Text>
                          </HStack>
                          <Text fontSize="sm" color={headingColor} fontWeight="bold">
                            92%
                          </Text>
                        </HStack>
                      </SimpleGrid>
                    </VStack>
                  </CardBody>
                </Card>
              </Box>
            </Box>
          </Grid>
        </Box>
      </Box>
    </Layout>
  );
};

export default Dashboard;
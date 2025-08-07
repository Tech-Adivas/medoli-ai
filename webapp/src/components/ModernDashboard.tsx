import React, { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  GridItem,
  VStack,
  HStack,
  Text,
  Heading,
  SimpleGrid,
  useColorModeValue,
  Flex,
  Spinner,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Container,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  Progress,
  Badge,
  Button,
  Icon,
  useToast,
  Card,
  CardBody,
  CardHeader,
  IconButton,
  Tooltip,
  Divider,
  Avatar,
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
  useDisclosure,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
} from '@chakra-ui/react';
import { motion } from 'framer-motion';
import {
  FiActivity,
  FiHeart,
  FiTrendingUp,
  FiTrendingDown,
  FiCheckCircle,
  FiAlertCircle,
  FiUser,
  FiFileText,
  FiShield,
  FiBell,
  FiBarChart,
  FiGlobe,
  FiTarget,
  FiZap,
  FiCpu,
  FiDatabase,
  FiEye,
  FiCalendar,
  FiClock,
  FiUsers,
  FiBookOpen,
  FiAward,
  FiMapPin,
  FiMail,
  FiPhone,
  FiSettings,
  FiMic,
  FiVideo,
  FiImage,
  FiFile,
  FiWifi,
  FiSmartphone,
  FiMonitor,
  FiServer,
  FiCloud,
  FiLock,
  FiUnlock,
  FiLogOut,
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
  FaMicrophone,
  FaFileUpload,
  FaUserFriends,
  FaVideo,
  FaChartLine,
  FaHeart,
  FaRobot,
  FaStethoscope,
  FaAmbulance,
  FaImage,
  FaFlask,
  FaCalculator,
  FaPills,
  FaExclamationTriangle,
  FaSearch,
  FaBookMedical,
  FaHandshake,
  FaThermometerHalf,
  FaLanguage,
  FaGlobe,
  FaVrCardboard,
  FaGamepad,
  FaDumbbell,
  FaDna as FaDnaAlt,
  FaClone,
  FaChartBar,
  FaCogs,
} from 'react-icons/fa';

import unifiedServiceManager from '../services/unifiedServiceManager';

interface ModernDashboardProps {
  setView: React.Dispatch<React.SetStateAction<'dashboard' | 'symptom' | 'medicalReports' | 'medicalTools' | 'aiPredictor' | 'holographicDoctor' | 'humanAgentConversation' | 'aiVoiceDoctor' | 'digitalTwin' | 'genomicsAI' | 'aiMentalHealthTherapist' | 'arVrMedicalTraining' | 'blockchainHealthRecords' | 'familyHealthManagement' | 'healthGamification' | 'globalHealthIntelligence' | 'autonomousDiagnosticAI' | 'enhancedMultimodalAI' | 'iotDashboard' | 'advancedRAG' | 'multilingualDocs' | 'speakerIdentification' | 'customization' | 'langchainStatus' | 'voiceSymptomAnalysis' | 'medGemmaAnalysis' | 'professionalVoiceConsultation' | 'systemMonitoring' | 'predictiveAnalytics' | 'integrationTest' | 'ps4AdvancedRAG' | 'ps5MultilingualDocs' | 'ps6SpeakerIdentification'>>;
  user?: { name?: string; avatar?: string; fullName?: string; email?: string; role?: string } | null;
  onSymptomAnalysisClick?: () => void;
  onLogout?: () => void;
  currentView?: string;
  serviceStatus?: any;
}

const MotionBox = motion(Box);

const ModernDashboard: React.FC<ModernDashboardProps> = ({
  setView,
  user,
  onSymptomAnalysisClick,
  onLogout,
  currentView = 'dashboard',
  serviceStatus,
}) => {
  const [isLoading, setIsLoading] = useState(false);
  const [healthMetrics, setHealthMetrics] = useState<any>(null);
  const [recentActivity, setRecentActivity] = useState<any[]>([]);
  const [aiStatus, setAiStatus] = useState<any>(null);
  const { isOpen: isServiceModalOpen, onOpen: onServiceModalOpen, onClose: onServiceModalClose } = useDisclosure();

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

  const toast = useToast();

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    setIsLoading(true);
    try {
      // Load health metrics
      const metrics = await unifiedServiceManager.processMessage(
        "Get my current health metrics and recent activity",
        "en"
      );
      setHealthMetrics(metrics);

      // Load AI status
      const status = unifiedServiceManager.getStatus();
      setAiStatus(status);

      // Load recent activity
      setRecentActivity([
        { id: 1, type: 'symptom_analysis', title: 'Headache Analysis', time: '2 hours ago', status: 'completed' },
        { id: 2, type: 'voice_consultation', title: 'Voice Consultation', time: '1 day ago', status: 'completed' },
        { id: 3, type: 'medical_report', title: 'Blood Test Results', time: '3 days ago', status: 'completed' },
        { id: 4, type: 'ai_prediction', title: 'Health Risk Assessment', time: '1 week ago', status: 'completed' },
      ]);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const getServiceStatusColor = (status: boolean) => {
    return status ? 'green' : 'red';
  };

  const getServiceStatusIcon = (status: boolean) => {
    return status ? FiCheckCircle : FiAlertCircle;
  };

  const handleFeatureClick = (feature: string) => {
    setView(feature as any);
  };

  const getUserDisplayName = () => {
    return user?.fullName || user?.name || 'User';
  };

  const getUserRole = () => {
    return user?.role || 'Patient';
  };

  const getServiceStatusCount = () => {
    if (!serviceStatus) return { ready: 0, total: 0 };
    const total = Object.keys(serviceStatus).length;
    const ready = Object.values(serviceStatus).filter(Boolean).length;
    return { ready, total };
  };

  const { ready, total } = getServiceStatusCount();

  const quickActions = [
    {
      title: 'Enhanced RAG System',
      icon: FiDatabase,
      color: 'blue',
      onClick: () => handleFeatureClick('ps4AdvancedRAG'),
      description: 'Advanced Knowledge Retrieval & Analysis'
    },
    {
      title: 'PS5: Multilingual Docs',
      icon: FiGlobe,
      color: 'purple',
      onClick: () => handleFeatureClick('ps5MultilingualDocs'),
      description: 'Cross-Language Document Processing'
    },
    {
      title: 'PS6: Speaker ID',
      icon: FiUsers,
      color: 'teal',
      onClick: () => handleFeatureClick('ps6SpeakerIdentification'),
      description: 'Audio Analysis & Speaker Recognition'
    },
    {
      title: 'Symptom Analysis',
      icon: FaStethoscope,
      color: 'blue',
      onClick: () => handleFeatureClick('symptom'),
      description: 'Analyze symptoms with AI'
    },
    {
      title: 'Voice Consultation',
      icon: FaMicrophone,
      color: 'green',
      onClick: () => handleFeatureClick('voiceSymptomAnalysis'),
      description: 'Speak to AI doctor'
    },
    {
      title: 'Medical Reports',
      icon: FaFileAlt,
      color: 'purple',
      onClick: () => handleFeatureClick('medicalReports'),
      description: 'View medical reports'
    },
    {
      title: 'AI Health Predictor',
      icon: FaChartLine,
      color: 'orange',
      onClick: () => handleFeatureClick('aiPredictor'),
      description: 'Predict health risks'
    },
    {
      title: 'Holographic Doctor',
      icon: FaRobot,
      color: 'cyan',
      onClick: () => handleFeatureClick('holographicDoctor'),
      description: '3D AI consultation'
    },
    {
      title: 'Medical Tools',
      icon: FaStethoscope,
      color: 'teal',
      onClick: () => handleFeatureClick('medicalTools'),
      description: 'Advanced medical tools'
    },
    {
      title: 'Multimodal AI',
      icon: FaImage,
      color: 'pink',
      onClick: () => handleFeatureClick('enhancedMultimodalAI'),
      description: 'Image & voice analysis'
    },
    {
      title: 'IoT Dashboard',
      icon: FiWifi,
      color: 'indigo',
      onClick: () => handleFeatureClick('iotDashboard'),
      description: 'Connected devices'
    }
  ];

  const advancedFeatures: Array<{
    title: string;
    icon: any;
    color: string;
    onClick: () => void;
    description: string;
  }> = [
    // FDA Features temporarily hidden
    /*
    {
      title: 'Global Health Intelligence',
      icon: FaGlobe,
      color: 'blue',
      onClick: () => handleFeatureClick('globalHealthIntelligence'),
      description: 'Global health insights'
    },
    {
      title: 'Autonomous Diagnostic AI',
      icon: FaRobot,
      color: 'purple',
      onClick: () => handleFeatureClick('autonomousDiagnosticAI'),
      description: 'Self-diagnosing AI'
    },
    {
      title: 'AR/VR Medical Training',
      icon: FaVrCardboard,
      color: 'green',
      onClick: () => handleFeatureClick('arVrMedicalTraining'),
      description: 'Immersive training'
    },
    {
      title: 'Blockchain Health Records',
      icon: FaShieldAlt,
      color: 'orange',
      onClick: () => handleFeatureClick('blockchainHealthRecords'),
      description: 'Secure health records'
    },
    {
      title: 'Family Health Management',
      icon: FaUserFriends,
      color: 'pink',
      onClick: () => handleFeatureClick('familyHealthManagement'),
      description: 'Family health tracking'
    },
    {
      title: 'Health Gamification',
      icon: FaGamepad,
      color: 'cyan',
      onClick: () => handleFeatureClick('healthGamification'),
      description: 'Gamified health goals'
    },
    {
      title: 'AI Mental Health Therapist',
      icon: FaHeart,
      color: 'teal',
      onClick: () => handleFeatureClick('aiMentalHealthTherapist'),
      description: 'Mental health support'
    },
    {
      title: 'Genomics AI',
      icon: FaDnaAlt,
      color: 'indigo',
      onClick: () => handleFeatureClick('genomicsAI'),
      description: 'Genetic analysis'
    },
    {
      title: 'Digital Health Twin',
      icon: FaClone,
      color: 'red',
      onClick: () => handleFeatureClick('digitalTwin'),
      description: 'Digital health replica'
    },
    {
      title: 'System Monitoring',
      icon: FaCogs,
      color: 'gray',
      onClick: () => handleFeatureClick('systemMonitoring'),
      description: 'System health monitoring'
    },
    {
      title: 'Predictive Analytics',
      icon: FaChartBar,
      color: 'yellow',
      onClick: () => handleFeatureClick('predictiveAnalytics'),
      description: 'Health predictions'
    }
    */
  ];

  return (
    <Box minH="100vh" bgGradient={bgGradient} p={4}>
      {/* Header */}
      <Box mb={6}>
        <Flex justify="space-between" align="center" mb={4}>
          <HStack spacing={4}>
            <Avatar 
              size="lg" 
              name={getUserDisplayName()} 
              src={user?.avatar}
              bgGradient={primaryGradient}
            />
            <VStack align="start" spacing={1}>
              <Heading size="lg" color={textColor}>
                Welcome back, {getUserDisplayName()}!
              </Heading>
              <Text color={mutedText}>
                Your AI-powered healthcare companion
              </Text>
            </VStack>
          </HStack>
          
          <HStack spacing={4}>
            <Button
              leftIcon={<Icon as={FiSettings} />}
              variant="ghost"
              onClick={onServiceModalOpen}
            >
              Services ({ready}/{total})
            </Button>
            <Button
              leftIcon={<Icon as={FiActivity} />}
              variant="ghost"
              onClick={() => setView('integrationTest')}
            >
              Integration Test
            </Button>
            <Button
              leftIcon={<Icon as={FiLogOut} />}
              variant="ghost"
              onClick={onLogout}
            >
              Logout
            </Button>
          </HStack>
        </Flex>

        {/* Service Status Bar */}
        <Card bg={cardBg} border="1px solid" borderColor={borderColor} mb={4}>
          <CardBody p={4}>
            <Flex justify="space-between" align="center">
              <HStack spacing={4}>
                <Text fontWeight="medium" color={textColor}>
                  System Status:
                </Text>
                <Badge 
                  colorScheme={ready === total ? 'green' : 'orange'}
                  variant="subtle"
                >
                  {ready === total ? 'All Systems Operational' : `${ready}/${total} Services Ready`}
                </Badge>
              </HStack>
              <Progress 
                value={(ready / total) * 100} 
                size="sm" 
                width="200px" 
                colorScheme={ready === total ? 'green' : 'orange'}
              />
            </Flex>
          </CardBody>
        </Card>
      </Box>

      {/* Main Dashboard Grid */}
      <Grid templateColumns="repeat(12, 1fr)" gap={6}>
        {/* Quick Actions */}
        <GridItem colSpan={{ base: 12, lg: 8 }}>
          <Card bg={cardBg} border="1px solid" borderColor={borderColor} mb={6}>
            <CardBody>
              <Heading size="md" mb={4} color={textColor}>
                Quick Actions
              </Heading>
              <SimpleGrid columns={{ base: 2, md: 3, lg: 4 }} spacing={4}>
                {quickActions.map((action, index) => (
                  <MotionBox
                    key={action.title}
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <Button
                      leftIcon={<Icon as={action.icon} />}
                      bgGradient={`linear(135deg, ${action.color}.500, ${action.color}.600)`}
                      color="white"
                      _hover={{ transform: 'translateY(-2px)', boxShadow: 'lg' }}
                      onClick={action.onClick}
                      height="80px"
                      flexDirection="column"
                      gap={2}
                      width="100%"
                    >
                      <Text fontSize="sm">{action.title}</Text>
                    </Button>
                  </MotionBox>
                ))}
              </SimpleGrid>
            </CardBody>
          </Card>

          {/* Advanced Features */}
          <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
            <CardBody>
              <Heading size="md" mb={4} color={textColor}>
                Advanced Features
              </Heading>
              <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                {advancedFeatures.map((feature) => (
                  <Button
                    key={feature.title}
                    leftIcon={<Icon as={feature.icon} />}
                    variant="outline"
                    onClick={feature.onClick}
                    justifyContent="start"
                    height="60px"
                    _hover={{ bg: `${feature.color}.50` }}
                  >
                    {feature.title}
                  </Button>
                ))}
              </SimpleGrid>
            </CardBody>
          </Card>
        </GridItem>

        {/* Sidebar */}
        <GridItem colSpan={{ base: 12, lg: 4 }}>
          <VStack spacing={6}>
            {/* Health Overview */}
            <Card bg={cardBg} border="1px solid" borderColor={borderColor} width="100%">
              <CardHeader>
                <Heading size="sm" color={textColor}>
                  Health Overview
                </Heading>
              </CardHeader>
              <CardBody>
                <VStack spacing={4}>
                  <Stat>
                    <StatLabel>Heart Rate</StatLabel>
                    <StatNumber>72 BPM</StatNumber>
                    <StatHelpText>
                      <StatArrow type="increase" />
                      2.5%
                    </StatHelpText>
                  </Stat>
                  <Stat>
                    <StatLabel>Blood Pressure</StatLabel>
                    <StatNumber>120/80</StatNumber>
                    <StatHelpText>Normal</StatHelpText>
                  </Stat>
                  <Stat>
                    <StatLabel>Temperature</StatLabel>
                    <StatNumber>98.6°F</StatNumber>
                    <StatHelpText>Normal</StatHelpText>
                  </Stat>
                </VStack>
              </CardBody>
            </Card>

            {/* Recent Activity */}
            <Card bg={cardBg} border="1px solid" borderColor={borderColor} width="100%">
              <CardHeader>
                <Heading size="sm" color={textColor}>
                  Recent Activity
                </Heading>
              </CardHeader>
              <CardBody>
                <VStack spacing={3} align="start">
                  {recentActivity.map((activity) => (
                    <HStack key={activity.id} spacing={3} width="100%">
                      <Icon as={FiActivity} color="blue.500" />
                      <VStack align="start" spacing={0} flex={1}>
                        <Text fontSize="sm" fontWeight="medium" color={textColor}>
                          {activity.title}
                        </Text>
                        <Text fontSize="xs" color={mutedText}>
                          {activity.time}
                        </Text>
                      </VStack>
                      <Badge colorScheme="green" size="sm">
                        {activity.status}
                      </Badge>
                    </HStack>
                  ))}
                </VStack>
              </CardBody>
            </Card>

            {/* AI Status */}
            <Card bg={cardBg} border="1px solid" borderColor={borderColor} width="100%">
              <CardHeader>
                <Heading size="sm" color={textColor}>
                  AI Status
                </Heading>
              </CardHeader>
              <CardBody>
                <VStack spacing={3}>
                  <HStack justify="space-between" width="100%">
                    <Text fontSize="sm" color={textColor}>AI Models</Text>
                    <Badge colorScheme="green">Online</Badge>
                  </HStack>
                  <HStack justify="space-between" width="100%">
                    <Text fontSize="sm" color={textColor}>Voice Processing</Text>
                    <Badge colorScheme="green">Active</Badge>
                  </HStack>
                  <HStack justify="space-between" width="100%">
                    <Text fontSize="sm" color={textColor}>Image Analysis</Text>
                    <Badge colorScheme="green">Ready</Badge>
                  </HStack>
                  <HStack justify="space-between" width="100%">
                    <Text fontSize="sm" color={textColor}>Real-time Chat</Text>
                    <Badge colorScheme="green">Connected</Badge>
                  </HStack>
                </VStack>
              </CardBody>
            </Card>
          </VStack>
        </GridItem>
      </Grid>

      {/* Service Status Modal */}
      <Modal isOpen={isServiceModalOpen} onClose={onServiceModalClose} size="lg">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader>Service Status</ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={6}>
            <VStack spacing={4} align="start">
              {serviceStatus && Object.entries(serviceStatus).map(([service, status]) => (
                <HStack key={service} justify="space-between" width="100%">
                  <HStack spacing={3}>
                    <Icon 
                      as={getServiceStatusIcon(status as boolean)} 
                      color={`${getServiceStatusColor(status as boolean)}.500`} 
                    />
                    <Text fontSize="sm" textTransform="capitalize">
                      {service.replace(/([A-Z])/g, ' $1').trim()}
                    </Text>
                  </HStack>
                  <Badge colorScheme={getServiceStatusColor(status as boolean)}>
                    {status ? 'Ready' : 'Offline'}
                  </Badge>
                </HStack>
              ))}
            </VStack>
          </ModalBody>
        </ModalContent>
      </Modal>
    </Box>
  );
};

export default ModernDashboard; 
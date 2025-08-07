import React, { useState, useEffect } from 'react';
import {
  Box,
  Flex,
  VStack,
  HStack,
  Text,
  Heading,
  Button,
  useToast,
  useColorModeValue,
  Card,
  CardBody,
  CardHeader,
  Image,
  Container,
  Divider,
  Badge,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Icon,
  useDisclosure,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Avatar,
  Progress,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  SimpleGrid,
  Grid,
  GridItem,
} from '@chakra-ui/react';
import { motion, AnimatePresence } from 'framer-motion';
import { keyframes } from '@emotion/react';
import { 
  FaFingerprint, 
  FaCamera, 
  FaMobile, 
  FaShieldAlt,
  FaUserMd,
  FaHeartbeat,
  FaBrain,
  FaLock,
  FaEye,
  FaEyeSlash,
  FaEnvelope,
  FaUser,
  FaPhone,
  FaCheckCircle,
  FaCrown,
  FaStar,
  FaRocket,
  FaChartLine,
  FaFileAlt,
  FaStethoscope,
  FaHospital,
  FaUserShield,
  FaClock,
  FaDna,
  FaAtom,
  FaMicrochip,
  FaSatellite,
  FaShieldVirus,
  FaHeart,
  FaLungs,
  FaTooth,
  FaBone,
  FaApple,
  FaGooglePlay,
  FaComments,
  FaMicrophone,
  FaFileUpload,
  FaUsers,
  FaVideo,
  FaRobot,
  FaAmbulance,
  FaImage,
  FaFlask,
  FaCalculator,
  FaPills,
  FaExclamationTriangle,
  FaSearch,
  FaBookMedical,
  FaHandshake,
} from 'react-icons/fa';
import { FiGlobe, FiTrendingUp, FiUsers, FiAward, FiZap } from 'react-icons/fi';
import { LoginForm } from './LoginForm';
import { RegisterForm } from './RegisterForm';
import { authService } from '../services/auth';
import {
  MedicalButton,
  MedicalAlert,
  MedicalBadge,
  MedicalProgress,
} from './DesignSystem';
import { platformDetection } from '../utils/platformDetection';

const MotionBox = motion(Box);
const MotionCard = motion(Card);
const MotionVStack = motion(VStack);

interface ModernAuthScreenProps {
  onAuthSuccess: (user: any) => void;
}

// Revolutionary Holographic Animations
const holographicFloat = keyframes`
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  25% { transform: translateY(-10px) rotate(1deg); }
  50% { transform: translateY(-5px) rotate(-1deg); }
  75% { transform: translateY(-15px) rotate(0.5deg); }
`;

const pulseGlow = keyframes`
  0%, 100% { box-shadow: 0 0 20px rgba(14, 165, 233, 0.3); }
  50% { box-shadow: 0 0 40px rgba(14, 165, 233, 0.6); }
`;

const gradientShift = keyframes`
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
`;

export const ModernAuthScreen: React.FC<ModernAuthScreenProps> = ({ onAuthSuccess }) => {
  const toast = useToast();
  const { isOpen, onOpen, onClose } = useDisclosure();
  
  const bgColor = useColorModeValue('gray.50', 'gray.900');
  const cardBg = useColorModeValue('white', 'gray.800');
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedTextColor = useColorModeValue('gray.600', 'gray.400');
  
  const [activeTab, setActiveTab] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [biometricAvailable, setBiometricAvailable] = useState(false);
  const [faceIdAvailable, setFaceIdAvailable] = useState(false);
  const [platformInfo] = useState(() => platformDetection.getPlatformInfo());

  const [features] = useState([
    {
      icon: FaBrain,
      title: 'AI-Powered Diagnosis',
      description: 'Advanced machine learning for accurate health assessments',
      color: 'blue.500',
    },
    {
      icon: FaStethoscope,
      title: 'Virtual Consultations',
      description: '24/7 access to AI medical professionals',
      color: 'green.500',
    },
    {
      icon: FaShieldAlt,
      title: 'Secure Health Records',
      description: 'Blockchain-protected medical data',
      color: 'purple.500',
    },
    {
      icon: FaChartLine,
      title: 'Predictive Analytics',
      description: 'Forecast health trends and prevent issues',
      color: 'orange.500',
    },
  ]);

  const [stats] = useState([
    { label: 'Active Users', value: '2.5M+', trend: 'up', change: '+12%' },
    { label: 'AI Consultations', value: '15M+', trend: 'up', change: '+25%' },
    { label: 'Accuracy Rate', value: '98.5%', trend: 'up', change: '+2%' },
    { label: 'Countries', value: '150+', trend: 'up', change: '+5' },
  ]);

  useEffect(() => {
    checkBiometricAvailability();
    checkFaceIdAvailability();
  }, []);

  const checkBiometricAvailability = async () => {
    // Only check biometric availability on mobile platforms
    if (!platformInfo.supportsBiometric) {
      setBiometricAvailable(false);
      return;
    }

    try {
      if ('credentials' in navigator) {
        setBiometricAvailable(true);
      }
    } catch (error) {
      console.log('Biometric authentication not available');
    }
  };

  const checkFaceIdAvailability = async () => {
    // Only check Face ID availability on iOS devices
    if (!platformInfo.supportsFaceID) {
      setFaceIdAvailable(false);
      return;
    }

    try {
      if ('mediaDevices' in navigator && 'getUserMedia' in navigator.mediaDevices) {
        setFaceIdAvailable(true);
      }
    } catch (error) {
      console.log('Face ID not available');
    }
  };

  const handleLoginSuccess = (user: any) => {
    onAuthSuccess(user);
    toast({
      title: 'Welcome back!',
      description: 'Successfully logged into your Medoli AI account.',
      status: 'success',
      duration: 5000,
      isClosable: true,
    });
  };

  const handleRegisterSuccess = (user: any) => {
    onAuthSuccess(user);
    toast({
      title: 'Account created!',
      description: 'Welcome to Medoli AI. Your account has been successfully created.',
      status: 'success',
      duration: 5000,
      isClosable: true,
    });
  };

  const handleBiometricLogin = async () => {
    if (!platformInfo.supportsBiometric) {
      toast({
        title: 'Biometric Authentication Unavailable',
        description: 'Biometric authentication is only available on our mobile apps for enhanced security.',
        status: 'warning',
        duration: 5000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    try {
      // Simulate biometric authentication
      await new Promise(resolve => setTimeout(resolve, 2000));
      const demoUser = {
        id: 'bio-user-1',
        name: 'Biometric User',
        email: 'biometric@medoli.ai',
        role: 'Patient',
        avatar: '/api/placeholder/150/150',
        token: 'bio-token-123',
      };
      handleLoginSuccess(demoUser);
    } catch (error) {
      toast({
        title: 'Biometric Authentication Failed',
        description: 'Please try again or use traditional login.',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleFaceIdLogin = async () => {
    if (!platformInfo.supportsFaceID) {
      toast({
        title: 'Face ID Unavailable',
        description: 'Face ID authentication is only available on iOS devices. Please use our iOS app for Face ID support.',
        status: 'warning',
        duration: 5000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    try {
      // Simulate face ID authentication
      await new Promise(resolve => setTimeout(resolve, 2000));
      const demoUser = {
        id: 'face-user-1',
        name: 'Face ID User',
        email: 'faceid@medoli.ai',
        role: 'Patient',
        avatar: '/api/placeholder/150/150',
        token: 'face-token-123',
      };
      handleLoginSuccess(demoUser);
    } catch (error) {
      toast({
        title: 'Face ID Authentication Failed',
        description: 'Please try again or use traditional login.',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleDemoMode = () => {
    const demoUser = {
      id: 'demo-user-1',
      name: 'Demo User',
      email: 'demo@medoli.ai',
      role: 'Patient',
      avatar: '/api/placeholder/150/150',
      token: 'demo-token-123',
    };
    handleLoginSuccess(demoUser);
  };

  const getHolographicIcon = (type: string) => {
    const icons: Record<string, any> = {
      heart: FaHeart,
      brain: FaBrain,
      dna: FaDna,
      atom: FaAtom,
      microchip: FaMicrochip,
      satellite: FaSatellite,
      shield: FaShieldAlt,
      virus: FaShieldVirus,
      lungs: FaLungs,
      eye: FaEye,
      tooth: FaTooth,
      bone: FaBone,
      hospital: FaHospital,
      star: FaStar,
      comments: FaComments,
      microphone: FaMicrophone,
      upload: FaFileUpload,
      friends: FaUsers,
      video: FaVideo,
      chart: FaChartLine,
      heart2: FaHeart,
      robot: FaRobot,
      stethoscope: FaStethoscope,
      ambulance: FaAmbulance,
      image: FaImage,
      flask: FaFlask,
      calculator: FaCalculator,
      pills: FaPills,
      triangle: FaExclamationTriangle,
      search: FaSearch,
      book: FaBookMedical,
      handshake: FaHandshake,
    };
    return icons[type as keyof typeof icons] || FaHospital;
  };

  return (
    <Box minH="100vh" bg={bgColor} className="animate-fade-in">
      {/* Background Pattern */}
      <Box
        position="fixed"
        top={0}
        left={0}
        right={0}
        bottom={0}
        bgGradient="linear(to-br, brand.50, health.50, purple.50)"
        opacity={0.1}
        zIndex={-1}
        className="animate-gradient-shift"
        style={{
          backgroundSize: '400% 400%',
          animation: 'gradientShift 15s ease infinite',
        }}
      />

      <Container maxW="container.xl" py={8}>
        <Grid templateColumns={{ base: '1fr', lg: '1fr 1fr' }} gap={12} minH="90vh">
          {/* Left Side - Features & Information */}
          <MotionVStack
            spacing={8}
            align="flex-start"
            justify="center"
            initial={{ opacity: 0, x: -50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8 }}
          >
            {/* Logo and Brand */}
            <VStack align="flex-start" spacing={4}>
              <HStack spacing={4}>
                <Box
                  p={4}
                  borderRadius="xl"
                  bgGradient="linear(135deg, brand.500, health.500)"
                  color="white"
                  className="animate-medical-glow"
                  style={{
                    animation: 'pulseGlow 3s ease-in-out infinite',
                  }}
                >
                  <Icon as={FaHospital} boxSize={8} />
                </Box>
                <VStack align="flex-start" spacing={0}>
                  <Heading size="2xl" color={textColor} fontWeight="bold">
                    Medoli AI
                  </Heading>
                  <Text fontSize="lg" color={mutedTextColor}>
                    Next-Generation Healthcare Assistant
                  </Text>
                </VStack>
              </HStack>
              
              <Text fontSize="xl" color={textColor} fontWeight="medium" maxW="500px">
                Experience the future of healthcare with AI-powered diagnosis, 
                virtual consultations, and predictive health analytics.
              </Text>
            </VStack>

            {/* Features Grid */}
            <VStack align="flex-start" spacing={6} w="full">
              <Heading size="lg" color={textColor}>
                Why Choose Medoli AI?
              </Heading>
              <SimpleGrid columns={{ base: 1, md: 2 }} spacing={6} w="full">
                {features.map((feature, index) => (
                  <MotionCard
                    key={index}
                    variant="elevated"
                    className="medical-card hover-lift"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.5, delay: index * 0.1 }}
                  >
                    <CardBody>
                      <HStack spacing={4}>
                        <Box
                          p={3}
                          borderRadius="lg"
                          bg={`${feature.color}20`}
                          color={feature.color}
                        >
                          <Icon as={feature.icon} boxSize={6} />
                        </Box>
                        <VStack align="flex-start" spacing={1}>
                          <Text fontWeight="semibold" color={textColor}>
                            {feature.title}
                          </Text>
                          <Text fontSize="sm" color={mutedTextColor}>
                            {feature.description}
                          </Text>
                        </VStack>
                      </HStack>
                    </CardBody>
                  </MotionCard>
                ))}
              </SimpleGrid>
            </VStack>

            {/* Statistics */}
            <VStack align="flex-start" spacing={4} w="full">
              <Heading size="md" color={textColor}>
                Trusted by Millions
              </Heading>
              <SimpleGrid columns={{ base: 2, md: 4 }} spacing={6} w="full">
                {stats.map((stat, index) => (
                  <MotionBox
                    key={index}
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ duration: 0.5, delay: index * 0.1 }}
                  >
                    <Stat>
                      <StatNumber fontSize="2xl" fontWeight="bold" color="brand.500">
                        {stat.value}
                      </StatNumber>
                      <StatLabel fontSize="sm" color={mutedTextColor}>
                        {stat.label}
                      </StatLabel>
                      <StatHelpText>
                        <HStack>
                          <StatArrow
                            type={stat.trend === 'up' ? 'increase' : 'decrease'}
                            color={stat.trend === 'up' ? 'health.500' : 'error.500'}
                          />
                          <Text fontSize="xs">{stat.change}</Text>
                        </HStack>
                      </StatHelpText>
                    </Stat>
                  </MotionBox>
                ))}
              </SimpleGrid>
            </VStack>

            {/* Demo Mode */}
            <VStack align="flex-start" spacing={4} w="full">
              <MedicalAlert
                status="info"
                title="Try Demo Mode"
                description="Experience Medoli AI without creating an account. Click below to explore our features."
              />
              <MedicalButton
                variant="outline"
                size="lg"
                onClick={handleDemoMode}
                leftIcon={<Icon as={FaRocket} />}
              >
                Launch Demo Mode
              </MedicalButton>
            </VStack>
          </MotionVStack>

          {/* Right Side - Authentication */}
          <MotionVStack
            spacing={6}
            align="stretch"
            justify="center"
            initial={{ opacity: 0, x: 50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8, delay: 0.2 }}
          >
            <MotionCard
              variant="elevated"
              className="medical-card"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.4 }}
            >
              <CardHeader textAlign="center" pb={4}>
                <VStack spacing={3}>
                  <Heading size="lg" color={textColor}>
                    Welcome to Medoli AI
                  </Heading>
                  <Text color={mutedTextColor}>
                    Sign in to access your personalized healthcare dashboard
                  </Text>
                </VStack>
              </CardHeader>

              <CardBody>
                <Tabs
                  index={activeTab}
                  onChange={setActiveTab}
                  variant="enclosed"
                  colorScheme="brand"
                >
                  <TabList mb={6}>
                    <Tab flex={1}>Sign In</Tab>
                    <Tab flex={1}>Create Account</Tab>
                  </TabList>

                  <TabPanels>
                    <TabPanel p={0}>
                      <VStack spacing={6}>
                        {/* Biometric Authentication */}
                        {(biometricAvailable || faceIdAvailable) && platformInfo.supportsBiometric && (
                          <VStack spacing={4} w="full">
                            <Text fontSize="sm" color={mutedTextColor} textAlign="center">
                              Quick Access
                            </Text>
                            <HStack spacing={4} w="full">
                              {biometricAvailable && (
                                <Box flex={1}>
                                  <MedicalButton
                                    variant="outline"
                                    onClick={handleBiometricLogin}
                                    isLoading={isLoading}
                                    leftIcon={<Icon as={FaFingerprint} />}
                                  >
                                    Biometric
                                  </MedicalButton>
                                </Box>
                              )}
                              {faceIdAvailable && platformInfo.supportsFaceID && (
                                <Box flex={1}>
                                  <MedicalButton
                                    variant="outline"
                                    onClick={handleFaceIdLogin}
                                    isLoading={isLoading}
                                    leftIcon={<Icon as={FaCamera} />}
                                  >
                                    Face ID
                                  </MedicalButton>
                                </Box>
                              )}
                            </HStack>
                            <Divider />
                          </VStack>
                        )}

                        <LoginForm 
                          onLoginSuccess={handleLoginSuccess} 
                          onSwitchToRegister={() => setActiveTab(1)}
                        />
                      </VStack>
                    </TabPanel>

                    <TabPanel p={0}>
                      <RegisterForm 
                        onRegisterSuccess={handleRegisterSuccess} 
                        onSwitchToLogin={() => setActiveTab(0)}
                      />
                    </TabPanel>
                  </TabPanels>
                </Tabs>
              </CardBody>
            </MotionCard>

            {/* Security Badges */}
            <HStack justify="center" spacing={6}>
              <MedicalBadge variant="success" size="sm">
                <HStack spacing={1}>
                  <Icon as={FaShieldAlt} boxSize={3} />
                  <Text fontSize="xs">HIPAA Compliant</Text>
                </HStack>
              </MedicalBadge>
              <MedicalBadge variant="success" size="sm">
                <HStack spacing={1}>
                  <Icon as={FaLock} boxSize={3} />
                  <Text fontSize="xs">256-bit Encryption</Text>
                </HStack>
              </MedicalBadge>
              <MedicalBadge variant="success" size="sm">
                <HStack spacing={1}>
                  <Icon as={FaUserShield} boxSize={3} />
                  <Text fontSize="xs">GDPR Ready</Text>
                </HStack>
              </MedicalBadge>
            </HStack>

            {/* Platform-specific notice for web users */}
            {!platformInfo.supportsBiometric && (
              <Alert status="info" borderRadius="lg">
                <AlertIcon />
                <Box>
                  <AlertTitle>Enhanced Security Available</AlertTitle>
                  <AlertDescription>
                    Biometric authentication is available on our mobile apps for enhanced security.
                    <HStack mt={2} spacing={4}>
                      <Button size="sm" colorScheme="blue" variant="outline">
                        📱 iOS App
                      </Button>
                      <Button size="sm" colorScheme="green" variant="outline">
                        🤖 Android App
                      </Button>
                    </HStack>
                  </AlertDescription>
                </Box>
              </Alert>
            )}

            {/* Biometric Authentication - Only show on mobile */}
            {(biometricAvailable || faceIdAvailable) && platformInfo.supportsBiometric && (
              <VStack spacing={4} w="full" maxW="md">
                <Text fontSize="lg" fontWeight="semibold" color={textColor}>
                  Quick & Secure Access
                </Text>
                <HStack spacing={4} w="full">
                  {biometricAvailable && (
                    <Button
                      leftIcon={<Icon as={FaFingerprint} />}
                      colorScheme="blue"
                      variant="outline"
                      size="lg"
                      w="full"
                      onClick={handleBiometricLogin}
                      isLoading={isLoading}
                    >
                      Biometric
                    </Button>
                  )}
                  {faceIdAvailable && platformInfo.supportsFaceID && (
                    <Button
                      leftIcon={<Icon as={FaCamera} />}
                      colorScheme="purple"
                      variant="outline"
                      size="lg"
                      w="full"
                      onClick={handleFaceIdLogin}
                      isLoading={isLoading}
                    >
                      Face ID
                    </Button>
                  )}
                </HStack>
              </VStack>
            )}
          </MotionVStack>
        </Grid>
      </Container>
    </Box>
  );
};

export default ModernAuthScreen; 
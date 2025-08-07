import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  Button,
  VStack,
  HStack,
  Text,
  useToast,
  useColorModeValue,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Image,
  Flex,
  Center,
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
  Divider,
  Badge,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Container,
  Icon,
  SimpleGrid,
  Avatar,
  Progress,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  Grid,
  GridItem,
} from '@chakra-ui/react';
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
} from 'react-icons/fa';
import { FiGlobe } from 'react-icons/fi';
import { LoginForm } from './LoginForm';
import { RegisterForm } from './RegisterForm';
import { authService } from '../services/auth';

interface AuthScreenProps {
  onAuthSuccess: (user: any) => void;
}

// Revolutionary Holographic Animations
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

export const AuthScreen: React.FC<AuthScreenProps> = ({ onAuthSuccess }) => {
  const [activeTab, setActiveTab] = useState(0);
  const [isBiometricAvailable, setIsBiometricAvailable] = useState(false);
  const [isBiometricLoading, setIsBiometricLoading] = useState(false);
  const [isFaceIdLoading, setIsFaceIdLoading] = useState(false);
  const [isDemoMode, setIsDemoMode] = useState(false);
  const [holographicElements, setHolographicElements] = useState<Array<{id: number, x: number, y: number, type: string}>>([]);
  const [biometricData, setBiometricData] = useState({
    heartRate: 72,
    oxygen: 98,
    temperature: 98.6,
    pressure: 120,
  });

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

  const toast = useToast();
  const { isOpen, onOpen, onClose } = useDisclosure();
  const containerRef = useRef<HTMLDivElement>(null);

  // Generate holographic elements
  useEffect(() => {
    const elements = Array.from({ length: 20 }, (_, i) => ({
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
      }));
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  // Check for biometric availability
  useEffect(() => {
    checkBiometricAvailability();
  }, []);

  const checkBiometricAvailability = async () => {
    try {
      if (window.PublicKeyCredential) {
        const available = await PublicKeyCredential.isUserVerifyingPlatformAuthenticatorAvailable();
        setIsBiometricAvailable(available);
      }
    } catch (error) {
      console.log('Biometric not available:', error);
      setIsBiometricAvailable(false);
    }
  };

  const handleLoginSuccess = (user: any) => {
    onAuthSuccess(user);
  };

  const handleRegisterSuccess = (user: any) => {
    onAuthSuccess(user);
  };

  const handleBiometricLogin = async () => {
    setIsBiometricLoading(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const demoUser = {
        id: 'demo-user-123',
        email: 'demo@medoli.ai',
        fullName: 'Demo User',
        role: 'patient',
        permissions: ['view_own_reports', 'chat_with_ai']
      };
      
      // Remove duplicate toast - App.tsx will show the welcome message
      onAuthSuccess(demoUser);
    } catch (error) {
      toast({
        title: 'Biometric Authentication Failed',
        description: 'Please try again or use alternative login',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsBiometricLoading(false);
    }
  };

  const handleFaceIdLogin = async () => {
    setIsFaceIdLoading(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const demoUser = {
        id: 'demo-user-123',
        email: 'demo@medoli.ai',
        fullName: 'Demo User',
        role: 'patient',
        permissions: ['view_own_reports', 'chat_with_ai']
      };
      
      // Remove duplicate toast - App.tsx will show the welcome message
      onAuthSuccess(demoUser);
    } catch (error) {
      toast({
        title: 'Face ID Authentication Failed',
        description: 'Please try again or use alternative login',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsFaceIdLoading(false);
    }
  };

  const handleDemoMode = () => {
    setIsDemoMode(true);
    const demoUser = {
      id: 'demo-user-123',
      email: 'demo@medoli.ai',
      fullName: 'Demo User',
      role: 'patient',
      permissions: ['view_own_reports', 'chat_with_ai']
    };
    onAuthSuccess(demoUser);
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
    { label: 'Active Users', value: '50K+', change: '+12%', trend: 'up' },
    { label: 'AI Consultations', value: '1.2M+', change: '+8%', trend: 'up' },
    { label: 'Accuracy Rate', value: '98.5%', change: '+2%', trend: 'up' },
    { label: 'Response Time', value: '<2s', change: '-15%', trend: 'down' },
  ];

  const features = [
    {
      icon: FaUserMd,
      title: 'Holographic AI Doctor',
      description: '3D holographic medical consultations with spatial interaction',
      color: 'blue',
      gradient: 'linear(135deg, blue.500, cyan.400)',
      animation: holographicFloat,
    },
    {
      icon: FaBrain,
      title: 'Neural Health Analysis',
      description: 'Advanced AI-powered neural network health diagnostics',
      color: 'purple',
      gradient: 'linear(135deg, purple.500, pink.400)',
      animation: biometricPulse,
    },
    {
      icon: FaHeartbeat,
      title: 'Real-time Biometric Monitoring',
      description: 'Continuous health monitoring with predictive analytics',
      color: 'red',
      gradient: 'linear(135deg, red.500, orange.400)',
      animation: spatialRotate,
    },
    {
      icon: FaFileAlt,
              title: 'Medical Records',
        description: 'Encrypted medical document storage and analysis',
      color: 'green',
      gradient: 'linear(135deg, green.500, teal.400)',
      animation: holographicFloat,
    },
    {
      icon: FaChartLine,
      title: 'Predictive Health Analytics',
      description: 'AI-powered health prediction and preventive care',
      color: 'orange',
      gradient: 'linear(135deg, orange.500, yellow.400)',
      animation: biometricPulse,
    },
    {
      icon: FaShieldAlt,
              title: 'Advanced Security',
        description: 'End-to-end encryption for ultimate data protection',
      color: 'teal',
      gradient: 'linear(135deg, teal.500, blue.400)',
      animation: spatialRotate,
    },
  ];

  return (
    <Box minH="100vh" position="relative" overflow="hidden">
      {/* Revolutionary Holographic Background */}
      <Box
        position="absolute"
        top={0}
        left={0}
        right={0}
        bottom={0}
        bg="linear(135deg, #667eea 0%, #764ba2 100%)"
        backgroundAttachment="fixed"
        zIndex={-2}
      />
      
      {/* Enhanced Gradient Overlay */}
      <Box
        position="absolute"
        top={0}
        left={0}
        right={0}
        bottom={0}
        bg="radial-gradient(circle at 20% 80%, rgba(59, 130, 246, 0.15) 0%, transparent 50%), radial-gradient(circle at 80% 20%, rgba(16, 185, 129, 0.15) 0%, transparent 50%), radial-gradient(circle at 40% 40%, rgba(239, 68, 68, 0.1) 0%, transparent 50%)"
        zIndex={-1}
      />
      
      {/* Floating Holographic Elements */}
      {holographicElements.map((element) => (
        <Box
          key={element.id}
          position="absolute"
          left={`${element.x}%`}
          top={`${element.y}%`}
          opacity={0.1}
          zIndex={-1}
          animation={`${holographicFloat} ${5 + Math.random() * 5}s infinite ease-in-out`}
        >
          <Icon
            as={getHolographicIcon(element.type)}
            boxSize={8}
            color="white"
            filter="blur(1px)"
          />
        </Box>
      ))}

      {/* Enhanced DNA Helix Animation */}
      <Box position="absolute" right="5%" top="10%" opacity={0.1}>
        <VStack spacing={1}>
          {Array.from({ length: 10 }, (_, i) => (
            <Box
              key={i}
              w="2px"
              h="20px"
              bg="white"
              animation={`${dnaHelix} ${3 + i * 0.2}s infinite linear`}
              style={{ animationDelay: `${i * 0.1}s` }}
            />
          ))}
        </VStack>
      </Box>

      {/* Floating Particle Effects */}
      <Box position="absolute" top="20%" left="10%" opacity={0.3}>
        <Box
          w="4px"
          h="4px"
          bg="white"
          borderRadius="50%"
          animation={`${holographicFloat} 4s infinite ease-in-out`}
          boxShadow="0 0 20px rgba(255,255,255,0.8)"
        />
      </Box>
      <Box position="absolute" top="60%" left="15%" opacity={0.4}>
        <Box
          w="6px"
          h="6px"
          bg="rgba(59, 130, 246, 0.8)"
          borderRadius="50%"
          animation={`${holographicFloat} 6s infinite ease-in-out`}
          boxShadow="0 0 25px rgba(59, 130, 246, 0.6)"
        />
      </Box>
      <Box position="absolute" top="30%" left="85%" opacity={0.3}>
        <Box
          w="5px"
          h="5px"
          bg="rgba(16, 185, 129, 0.8)"
          borderRadius="50%"
          animation={`${holographicFloat} 5s infinite ease-in-out`}
          boxShadow="0 0 22px rgba(16, 185, 129, 0.6)"
        />
      </Box>

      {/* Additional Floating Particle Effects */}
      <Box position="absolute" top="70%" left="80%" opacity={0.2}>
        <Box
          w="3px"
          h="3px"
          bg="rgba(239, 68, 68, 0.8)"
          borderRadius="50%"
          animation={`${holographicFloat} 7s infinite ease-in-out`}
          boxShadow="0 0 18px rgba(239, 68, 68, 0.6)"
        />
      </Box>
      <Box position="absolute" top="15%" left="70%" opacity={0.25}>
        <Box
          w="7px"
          h="7px"
          bg="rgba(255, 255, 255, 0.9)"
          borderRadius="50%"
          animation={`${holographicFloat} 8s infinite ease-in-out`}
          boxShadow="0 0 30px rgba(255, 255, 255, 0.8)"
        />
      </Box>
      <Box position="absolute" top="80%" left="25%" opacity={0.3}>
        <Box
          w="4px"
          h="4px"
          bg="rgba(16, 185, 129, 0.7)"
          borderRadius="50%"
          animation={`${holographicFloat} 6.5s infinite ease-in-out`}
          boxShadow="0 0 20px rgba(16, 185, 129, 0.5)"
        />
      </Box>

      {/* Main Content */}
      <Container maxW="5xl" px={4} py={4} position="relative" zIndex={1}>
        {/* Revolutionary Hero Section */}
        <Grid templateColumns={{ base: '1fr', lg: '1fr 1fr' }} gap={8} mb={6}>
          <VStack align="start" spacing={6}>
            {/* Revolutionary Logo & Brand */}
            <VStack align="start" spacing={4}>
              <HStack spacing={4}>
                <Box
                  w={32}
                  h={32}
                  display="flex"
                  alignItems="center"
                  justifyContent="center"
                >
                  <Image src="/logo.png" alt="Medoli AI Logo" boxSize={28} objectFit="contain" />
                </Box>
                <VStack align="start" spacing={2}>
                  <Heading size="lg" color={headingColor} fontWeight="black">
                    Medoli AI
                  </Heading>
                  <Text fontSize="sm" color={subHeadingColor} fontWeight="semibold">
                    Innovate, Empower and Elevate
                  </Text>
                  <HStack spacing={2}>
                    <Badge colorScheme="blue" variant="solid" fontSize="xs" px={2} py={1} borderRadius="full" fontWeight="bold">
                      AI Powered
                    </Badge>
                    <Badge colorScheme="green" variant="solid" fontSize="xs" px={2} py={1} borderRadius="full" fontWeight="bold">
                      AI-Driven
                    </Badge>
                    <Badge colorScheme="purple" variant="solid" fontSize="xs" px={2} py={1} borderRadius="full" fontWeight="bold">
                      Holographic
                    </Badge>
                  </HStack>
                </VStack>
              </HStack>
            </VStack>

            {/* Powerful Value Proposition */}
            <VStack align="start" spacing={3}>
              <Text fontSize="md" color={bodyTextColor} lineHeight="1.6" fontWeight="medium" maxW="500px">
                Experience the future of healthcare where artificial intelligence meets human compassion. 
                <Text as="span" color={primaryColor} fontWeight="bold"> Medoli AI</Text> transforms medical consultations with 
                <Text as="span" color={accentColor} fontWeight="bold"> holographic AI doctors</Text>, 
                <Text as="span" color={vitalityRed} fontWeight="bold"> real-time biometric monitoring</Text>, and 
                <Text as="span" color={infoBlue} fontWeight="bold"> securely encrypted health records</Text>. 
                Join thousands of healthcare professionals and patients who trust our platform for 
                <Text as="span" color={successGreen} fontWeight="bold"> 98.5% diagnostic accuracy</Text> and 
                <Text as="span" color={primaryColor} fontWeight="bold"> instant medical insights</Text>.
              </Text>
              <HStack spacing={4}>
                <HStack spacing={2}>
                  <Icon as={FaCheckCircle} color={successGreen} boxSize={4} />
                  <Text fontSize="sm" color={bodyTextColor} fontWeight="medium">FDA Compliant</Text>
                </HStack>
                <HStack spacing={2}>
                  <Icon as={FaCheckCircle} color={successGreen} boxSize={4} />
                  <Text fontSize="sm" color={bodyTextColor} fontWeight="medium">HIPAA Secure</Text>
                </HStack>
                <HStack spacing={2}>
                  <Icon as={FaCheckCircle} color={successGreen} boxSize={4} />
                  <Text fontSize="sm" color={bodyTextColor} fontWeight="medium">24/7 Support</Text>
                </HStack>
              </HStack>
            </VStack>
            
            {/* Revolutionary Stats */}
            <VStack align="start" spacing={4} w="full">
              <Heading size="md" color={headingColor} fontWeight="bold">
                Trusted by Healthcare Professionals Worldwide
              </Heading>
              <SimpleGrid columns={{ base: 2, md: 4 }} spacing={4} w="full">
                {stats.map((stat, index) => (
                  <Box
                    key={index}
                    bg={cardBgColor}
                    border="1px solid"
                    borderColor={cardBorderColor}
                    borderRadius="lg"
                    p={4}
                    textAlign="center"
                    boxShadow="0 4px 12px rgba(0,0,0,0.08)"
                    _hover={{ transform: 'translateY(-2px)', boxShadow: '0 8px 20px rgba(0,0,0,0.12)' }}
                    transition="all 0.3s"
                    position="relative"
                    overflow="hidden"
                    _before={{
                      content: '""',
                      position: 'absolute',
                      top: 0,
                      left: 0,
                      right: 0,
                      height: '2px',
                      background: 'linear(135deg, #3B82F6 0%, #10B981 100%)',
                      zIndex: 1
                    }}
                  >
                    <Stat>
                      <StatLabel fontSize="xs" color={mutedTextColor} fontWeight="medium" mb={1}>
                        {stat.label}
                      </StatLabel>
                      <StatNumber fontSize="xl" color={headingColor} fontWeight="black" mb={1}>
                        {stat.value}
                      </StatNumber>
                      <StatHelpText fontSize="xs" color={bodyTextColor} mb={0}>
                        <StatArrow type={stat.trend === 'up' ? 'increase' : 'decrease'} />
                        {stat.change}
                      </StatHelpText>
                    </Stat>
                  </Box>
                ))}
              </SimpleGrid>
            </VStack>

            {/* Revolutionary Features Preview */}
            <VStack align="start" spacing={4} w="full">
              <Heading size="md" color={headingColor} fontWeight="bold">
                Our Features
              </Heading>
              <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4} w="full">
                <Box p={4} bg={cardBgColor} borderRadius="lg" border="1px solid" borderColor={cardBorderColor} boxShadow="0 4px 12px rgba(0,0,0,0.06)" _hover={{ transform: 'translateY(-2px)', boxShadow: '0 8px 20px rgba(0,0,0,0.1)' }} transition="all 0.3s">
                  <HStack spacing={3}>
                    <Box p={2} bg={primaryColor} color="white" borderRadius="md" boxShadow="0 3px 8px rgba(59, 130, 246, 0.3)">
                      <Icon as={FaUserMd} boxSize={5} />
                    </Box>
                    <VStack align="start" spacing={1}>
                      <Text fontSize="sm" fontWeight="bold" color={headingColor}>Holographic AI Doctor</Text>
                      <Text fontSize="xs" color={bodyTextColor} lineHeight="1.4">3D spatial medical consultations with real-time interaction</Text>
                    </VStack>
                  </HStack>
                </Box>
                <Box p={4} bg={cardBgColor} borderRadius="lg" border="1px solid" borderColor={cardBorderColor} boxShadow="0 4px 12px rgba(0,0,0,0.06)" _hover={{ transform: 'translateY(-2px)', boxShadow: '0 8px 20px rgba(0,0,0,0.1)' }} transition="all 0.3s">
                  <HStack spacing={3}>
                    <Box p={2} bg={accentColor} color="white" borderRadius="md" boxShadow="0 3px 8px rgba(16, 185, 129, 0.3)">
                      <Icon as={FaBrain} boxSize={5} />
                    </Box>
                    <VStack align="start" spacing={1}>
                      <Text fontSize="sm" fontWeight="bold" color={headingColor}>Neural Analysis</Text>
                      <Text fontSize="xs" color={bodyTextColor} lineHeight="1.4">Advanced AI-powered health diagnostics and analytics</Text>
                    </VStack>
                  </HStack>
                </Box>
                <Box p={4} bg={cardBgColor} borderRadius="lg" border="1px solid" borderColor={cardBorderColor} boxShadow="0 4px 12px rgba(0,0,0,0.06)" _hover={{ transform: 'translateY(-2px)', boxShadow: '0 8px 20px rgba(0,0,0,0.1)' }} transition="all 0.3s">
                  <HStack spacing={3}>
                    <Box p={2} bg={vitalityRed} color="white" borderRadius="md" boxShadow="0 3px 8px rgba(239, 68, 68, 0.3)">
                      <Icon as={FaHeartbeat} boxSize={5} />
                    </Box>
                    <VStack align="start" spacing={1}>
                      <Text fontSize="sm" fontWeight="bold" color={headingColor}>Real-time Monitoring</Text>
                      <Text fontSize="xs" color={bodyTextColor} lineHeight="1.4">Continuous health tracking with instant alerts</Text>
                    </VStack>
                  </HStack>
                </Box>
                <Box p={4} bg={cardBgColor} borderRadius="lg" border="1px solid" borderColor={cardBorderColor} boxShadow="0 4px 12px rgba(0,0,0,0.06)" _hover={{ transform: 'translateY(-2px)', boxShadow: '0 8px 20px rgba(0,0,0,0.1)' }} transition="all 0.3s">
                  <HStack spacing={3}>
                    <Box p={2} bg={infoBlue} color="white" borderRadius="md" boxShadow="0 3px 8px rgba(59, 130, 246, 0.3)">
                      <Icon as={FaShieldAlt} boxSize={5} />
                    </Box>
                    <VStack align="start" spacing={1}>
                      <Text fontSize="sm" fontWeight="bold" color={headingColor}>Advanced Security</Text>
                      <Text fontSize="xs" color={bodyTextColor} lineHeight="1.4">Military-grade encryption and data protection</Text>
                    </VStack>
                  </HStack>
                </Box>
              </SimpleGrid>
            </VStack>
          </VStack>

          {/* Revolutionary Auth Card */}
          <Card size="md" bg={cardBgColor} border="2px solid" borderColor={cardBorderColor} boxShadow="0 15px 35px rgba(0,0,0,0.15)" borderRadius="xl" position="relative" overflow="hidden">
            {/* Enhanced Background Pattern */}
            <Box
              position="absolute"
              top={0}
              right={0}
              w="150px"
              h="150px"
              bg="linear(135deg, rgba(59, 130, 246, 0.06) 0%, rgba(16, 185, 129, 0.06) 100%)"
              borderRadius="50%"
              transform="translate(50%, -50%)"
              zIndex={0}
            />
            <Box
              position="absolute"
              bottom={0}
              left={0}
              w="100px"
              h="100px"
              bg="linear(135deg, rgba(16, 185, 129, 0.06) 0%, rgba(59, 130, 246, 0.06) 100%)"
              borderRadius="50%"
              transform="translate(-50%, 50%)"
              zIndex={0}
            />
            
            {/* Additional Floating Elements */}
            <Box
              position="absolute"
              top="20%"
              left="10%"
              w="4px"
              h="4px"
              bg="rgba(59, 130, 246, 0.2)"
              borderRadius="50%"
              animation={`${holographicFloat} 4s infinite ease-in-out`}
              zIndex={0}
            />
            <Box
              position="absolute"
              bottom="30%"
              right="15%"
              w="3px"
              h="3px"
              bg="rgba(16, 185, 129, 0.2)"
              borderRadius="50%"
              animation={`${holographicFloat} 5s infinite ease-in-out`}
              zIndex={0}
            />
            
            <CardHeader pb={4} position="relative" zIndex={1}>
              <VStack spacing={4}>
                <Box
                  w={14}
                  h={14}
                  bg="linear(135deg, #3B82F6 0%, #10B981 100%)"
                  borderRadius="xl"
                  display="flex"
                  alignItems="center"
                  justifyContent="center"
                  boxShadow="0 8px 20px rgba(59, 130, 246, 0.4)"
                  position="relative"
                  _before={{
                    content: '""',
                    position: 'absolute',
                    top: '-2px',
                    left: '-2px',
                    right: '-2px',
                    bottom: '-2px',
                    background: 'linear(135deg, #3B82F6 0%, #10B981 100%)',
                    borderRadius: 'xl',
                    zIndex: -1,
                    opacity: 0.3,
                    filter: 'blur(6px)'
                  }}
                >
                  <Image src="/logo.png" alt="Medoli AI Logo" boxSize={10} objectFit="contain" />
                </Box>
                <VStack spacing={2}>
                  <Heading size="md" color={headingColor} fontWeight="bold">
                    Access Your Future
                  </Heading>
                  <Text fontSize="sm" color={bodyTextColor} textAlign="center" fontWeight="medium">
                    Enter the next generation of healthcare
                  </Text>
                </VStack>
              </VStack>
            </CardHeader>

            <CardBody p={6} position="relative" zIndex={1}>
              <Tabs variant="soft-rounded" colorScheme="blue" index={activeTab} onChange={setActiveTab}>
                <TabList mb={6} bg="gray.100" p={1} borderRadius="lg" boxShadow="inset 0 2px 4px rgba(0,0,0,0.1)">
                  <Tab 
                    fontSize="sm" 
                    px={6} 
                    py={3} 
                    _selected={{ 
                      bg: 'white', 
                      color: primaryColor, 
                      fontWeight: 'bold', 
                      boxShadow: '0 3px 10px rgba(0,0,0,0.15)',
                      transform: 'translateY(-1px)'
                    }}
                    _hover={{ bg: 'rgba(255,255,255,0.9)' }}
                    transition="all 0.3s"
                    borderRadius="md"
                  >
                    Sign In
                  </Tab>
                  <Tab 
                    fontSize="sm" 
                    px={6} 
                    py={3} 
                    _selected={{ 
                      bg: 'white', 
                      color: primaryColor, 
                      fontWeight: 'bold', 
                      boxShadow: '0 3px 10px rgba(0,0,0,0.15)',
                      transform: 'translateY(-1px)'
                    }}
                    _hover={{ bg: 'rgba(255,255,255,0.9)' }}
                    transition="all 0.3s"
                    borderRadius="md"
                  >
                    Sign Up
                  </Tab>
                </TabList>

                <TabPanels>
                  <TabPanel p={0}>
                    <LoginForm onLoginSuccess={handleLoginSuccess} onSwitchToRegister={() => setActiveTab(1)} />
                  </TabPanel>
                  <TabPanel p={0}>
                    <RegisterForm onRegisterSuccess={handleRegisterSuccess} onSwitchToLogin={() => setActiveTab(0)} />
                  </TabPanel>
                </TabPanels>
              </Tabs>

              <Divider my={6} borderColor={cardBorderColor} />

              {/* App Store Download Section */}
              <VStack spacing={4}>
                <Text fontSize="xs" color={mutedTextColor} fontWeight="medium" textTransform="uppercase" letterSpacing="wide">
                  Download Our App
                </Text>
                <HStack spacing={3} w="full">
                  <Button
                    size="sm"
                    bg="black"
                    color="white"
                    leftIcon={<FaApple />}
                    fontSize="xs"
                    py={2}
                    px={3}
                    _hover={{ bg: 'gray.800', transform: 'translateY(-1px)' }}
                    transition="all 0.2s"
                    fontWeight="bold"
                    borderRadius="lg"
                    flex={1}
                  >
                    App Store
                  </Button>
                  <Button
                    size="sm"
                    bg="green.500"
                    color="white"
                    leftIcon={<FaGooglePlay />}
                    fontSize="xs"
                    py={2}
                    px={3}
                    _hover={{ bg: 'green.600', transform: 'translateY(-1px)' }}
                    transition="all 0.2s"
                    fontWeight="bold"
                    borderRadius="lg"
                    flex={1}
                  >
                    Google Play
                  </Button>
                </HStack>
              </VStack>
            </CardBody>
          </Card>
        </Grid>
      </Container>
    </Box>
  );
}; 
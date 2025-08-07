import React, { useState, useEffect, useRef } from 'react';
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
  Grid,
  GridItem,
  Input,
  Textarea,
  Select,
  Tooltip,
  Image,
  Container,
} from '@chakra-ui/react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  FaUserMd,
  FaHeartbeat,
  FaBrain,
  FaBone,
  FaVideo,
  FaMicrophone,
  FaMicrophoneSlash,
  FaPlay,
  FaPause,
  FaStop,
  FaVolumeUp,
  FaVolumeMute,
  FaCamera,
  FaCog,
  FaChartLine,
  FaShieldAlt,
  FaClock,
  FaStar,
  FaCheckCircle,
  FaExclamationTriangle,
  FaInfoCircle,
  FaArrowRight,
  FaArrowLeft,
  FaExpand,
  FaCompress,
  FaDownload,
  FaShare,
  FaPhone,
  FaPhoneSlash,
  FaRobot,
  FaVrCardboard,
  FaHandPaper,
  FaEye,
  FaEyeSlash,
  FaCrown,
  FaThermometerHalf,
  FaStethoscope,
  FaHospital,
} from 'react-icons/fa';
import './HolographicDoctor.css';

interface HolographicSession {
  id: string;
  doctorName: string;
  specialty: string;
  avatar: string;
  isActive: boolean;
  sessionType: 'consultation' | 'examination' | 'surgery' | 'education';
  duration: number;
  status: 'connecting' | 'active' | 'paused' | 'ended';
  quality: 'excellent' | 'good' | 'fair' | 'poor';
  latency: number;
  bandwidth: number;
}

interface MedicalProcedure {
  id: string;
  name: string;
  description: string;
  duration: number;
  complexity: 'simple' | 'moderate' | 'complex';
  requirements: string[];
  successRate: number;
  category: 'diagnostic' | 'surgical' | 'educational' | 'therapeutic';
  icon: any;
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
}

const MotionBox = motion(Box);

interface HolographicDoctorProps {
  onBack?: () => void;
}

export const HolographicDoctor: React.FC<HolographicDoctorProps> = ({ onBack }) => {
  const [currentSession, setCurrentSession] = useState<HolographicSession | null>(null);
  const [isConnecting, setIsConnecting] = useState(false);
  const [selectedProcedure, setSelectedProcedure] = useState<MedicalProcedure | null>(null);
  const [isRecording, setIsRecording] = useState(false);
  const [sessionNotes, setSessionNotes] = useState('');
  const [showControls, setShowControls] = useState(true);
  const [sessionTimer, setSessionTimer] = useState(0);
  const [procedureProgress, setProcedureProgress] = useState(0);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [selectedDoctor, setSelectedDoctor] = useState<Doctor | null>(null);
  const [isMuted, setIsMuted] = useState(false);
  const [isVideoEnabled, setIsVideoEnabled] = useState(true);
  const [connectionQuality, setConnectionQuality] = useState<'excellent' | 'good' | 'fair' | 'poor'>('excellent');
  const [isActive, setIsActive] = useState(false);
  const [sessionTime, setSessionTime] = useState(0);
  const [isLoading, setIsLoading] = useState(false);

  const hologramRef = useRef<HTMLDivElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const { isOpen: isDoctorModalOpen, onOpen: onDoctorModalOpen, onClose: onDoctorModalClose } = useDisclosure();
  const { isOpen: isProcedureModalOpen, onOpen: onProcedureModalOpen, onClose: onProcedureModalClose } = useDisclosure();
  
  const toast = useToast();
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'gray.100');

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
      isVerified: true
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
      isVerified: true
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
      isVerified: true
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
      isVerified: true
    }
  ];

  const procedures: MedicalProcedure[] = [
    {
      id: '1',
      name: '3D Cardiac Mapping',
      description: 'Real-time 3D visualization of cardiac structures for precise surgical planning and diagnosis',
      duration: 45,
      complexity: 'complex',
      requirements: ['ECG Data', 'Cardiac MRI', 'Patient History', 'Blood Tests'],
      successRate: 96.5,
      category: 'diagnostic',
      icon: FaHeartbeat
    },
    {
      id: '2',
      name: 'Holographic Anatomy Review',
      description: 'Interactive 3D anatomy exploration with AI-guided learning and real-time annotations',
      duration: 30,
      complexity: 'simple',
      requirements: ['Anatomy Knowledge', 'VR Headset', '3D Models'],
      successRate: 98.2,
      category: 'educational',
      icon: FaVrCardboard
    },
    {
      id: '3',
      name: 'Virtual Surgery Simulation',
      description: 'Practice surgical procedures in a risk-free virtual environment with haptic feedback',
      duration: 60,
      complexity: 'moderate',
      requirements: ['Surgical Training', 'Haptic Feedback System', '3D Models'],
      successRate: 94.8,
      category: 'surgical',
      icon: FaHandPaper
    },
    {
      id: '4',
      name: 'AI-Powered Diagnosis',
      description: 'Advanced AI-assisted diagnosis using holographic imaging and machine learning',
      duration: 25,
      complexity: 'moderate',
      requirements: ['Patient Symptoms', 'Medical History', 'AI Models'],
      successRate: 92.3,
      category: 'diagnostic',
      icon: FaRobot
    }
  ];

  // Session timer effect
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (currentSession && currentSession.status === 'active') {
      interval = setInterval(() => {
        setSessionTimer(prev => prev + 1);
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [currentSession]);

  // Procedure progress effect
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (selectedProcedure && currentSession?.status === 'active') {
      interval = setInterval(() => {
        setProcedureProgress(prev => {
          if (prev >= 100) return 100;
          return prev + (100 / (selectedProcedure.duration * 60)); // Progress over duration
        });
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [selectedProcedure, currentSession]);

  // Connection quality simulation
  useEffect(() => {
    const interval = setInterval(() => {
      const qualities: ('excellent' | 'good' | 'fair' | 'poor')[] = ['excellent', 'good', 'fair', 'poor'];
      const randomQuality = qualities[Math.floor(Math.random() * qualities.length)];
      setConnectionQuality(randomQuality);
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  const connectToDoctor = async (doctor: Doctor) => {
    if (doctor.availability === 'busy') {
      toast({
        title: 'Doctor Unavailable',
        description: `${doctor.name} is currently busy. Please try again later.`,
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsConnecting(true);
    setSelectedDoctor(doctor);
    
    // Simulate connection process
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    setCurrentSession({
      id: Date.now().toString(),
      doctorName: doctor.name,
      specialty: doctor.specialty,
      avatar: doctor.avatar,
      isActive: true,
      sessionType: 'consultation',
      duration: 0,
      status: 'active',
      quality: 'excellent',
      latency: 45,
      bandwidth: 100
    });
    
    setIsConnecting(false);
    toast({
      title: 'Connected Successfully',
      description: `Connected to ${doctor.name} for holographic consultation.`,
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  const startProcedure = (procedure: MedicalProcedure) => {
    setSelectedProcedure(procedure);
    setProcedureProgress(0);
    setCurrentSession(prev => prev ? {
      ...prev,
      sessionType: 'examination',
      status: 'active'
    } : null);
    
    toast({
      title: 'Procedure Started',
      description: `${procedure.name} has been initiated.`,
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  const toggleRecording = () => {
    setIsRecording(!isRecording);
    toast({
      title: isRecording ? 'Recording Stopped' : 'Recording Started',
      description: isRecording ? 'Session recording has been stopped.' : 'Session is now being recorded.',
      status: 'info',
      duration: 2000,
      isClosable: true,
    });
  };

  const endSession = () => {
    setCurrentSession(null);
    setSelectedProcedure(null);
    setIsRecording(false);
    setSessionNotes('');
    setSessionTimer(0);
    setProcedureProgress(0);
    setSelectedDoctor(null);
    
    toast({
      title: 'Session Ended',
      description: 'Holographic session has been terminated.',
      status: 'info',
      duration: 3000,
      isClosable: true,
    });
  };

  const getQualityColor = (quality: string) => {
    switch (quality) {
      case 'excellent': return 'green';
      case 'good': return 'blue';
      case 'fair': return 'yellow';
      case 'poor': return 'red';
      default: return 'gray';
    }
  };

  const getComplexityColor = (complexity: string) => {
    switch (complexity) {
      case 'simple': return 'green';
      case 'moderate': return 'yellow';
      case 'complex': return 'red';
      default: return 'gray';
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const bgGradient = useColorModeValue(
    'linear(to-br, blue.50, purple.50, cyan.50)',
    'linear(to-br, gray.900, blue.900, purple.900)'
  );
  const mutedText = useColorModeValue('gray.600', 'gray.400');

  const startSession = () => {
    setIsActive(true);
    setIsLoading(true);
    toast({
      title: 'Holographic Session Started',
      description: 'Connecting to Dr. ' + selectedDoctor?.name,
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
    setTimeout(() => setIsLoading(false), 2000);
  };

  const stopSession = () => {
    setIsActive(false);
    setIsRecording(false);
    toast({
      title: 'Session Ended',
      description: 'Holographic consultation completed',
      status: 'info',
      duration: 3000,
      isClosable: true,
    });
  };

  return (
    <Box minH="100vh" bg="gray.50">
      {/* Premium Header */}
      <Box bg="white" borderBottom="1px solid" borderColor={borderColor} px={4} py={2}>
        <HStack justify="space-between" align="center">
          <HStack spacing={3}>
            {onBack && (
              <Button
                size="sm"
                variant="ghost"
                leftIcon={<FaArrowLeft />}
                onClick={onBack}
                fontSize="xs"
              >
                Back
              </Button>
            )}
            <HStack spacing={2}>
              <Avatar size="sm" bg="premium.500" icon={<FaUserMd />} />
              <VStack spacing={0} align="start">
                <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                  Holographic Doctor
                </Text>
                <Badge size="sm" variant="premium" fontSize="xs">
                  Premium Feature
                </Badge>
              </VStack>
            </HStack>
          </HStack>
          
          <HStack spacing={2}>
            <Icon as={FaCrown} color="premium.500" boxSize={4} />
            <Text fontSize="xs" color="premium.600" fontWeight="medium">
              Premium
            </Text>
          </HStack>
        </HStack>
      </Box>

      <Container maxW="6xl" px={4} py={3}>
        <VStack spacing={4} align="stretch">
          {/* Doctor Selection */}
          <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
            <CardBody p={3}>
              <VStack spacing={3} align="stretch">
                <HStack justify="space-between">
                  <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                    Select Specialist
                  </Text>
                  <Badge size="sm" variant="premium">
                    AI-Powered
                  </Badge>
                </HStack>
                
                <SimpleGrid columns={{ base: 2, md: 4 }} spacing={2}>
                  {availableDoctors.map((doctor) => (
                    <Card
                      key={doctor.id}
                      size="sm"
                      variant={selectedDoctor?.id === doctor.id ? 'premium' : 'outline'}
                      cursor="pointer"
                      onClick={() => connectToDoctor(doctor)}
                      _hover={{ transform: 'translateY(-1px)', boxShadow: 'md' }}
                      transition="all 0.2s"
                    >
                      <CardBody p={2}>
                        <VStack spacing={1}>
                          <Text fontSize="lg">{doctor.avatar}</Text>
                          <Text fontSize="xs" fontWeight="medium" color={textColor} textAlign="center">
                            {doctor.name}
                          </Text>
                          <Badge size="sm" colorScheme={doctor.availability === 'online' ? 'green' : 'red'} variant="subtle">
                            {doctor.availability}
                          </Badge>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </SimpleGrid>
              </VStack>
            </CardBody>
          </Card>

          {/* Main Holographic Interface */}
          <Card bg={bgColor} border="1px solid" borderColor={borderColor} h="500px">
            <CardBody p={3}>
              <VStack spacing={3} h="full">
                {/* Holographic Display */}
                <Box
                  flex={1}
                  w="full"
                  bg="linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
                  borderRadius="sm"
                  position="relative"
                  overflow="hidden"
                  display="flex"
                  alignItems="center"
                  justifyContent="center"
                >
                  {isLoading ? (
                    <VStack spacing={3}>
                      <Spinner size="lg" color="white" />
                      <Text color="white" fontSize="sm" fontWeight="medium">
                        Initializing Holographic Interface...
                      </Text>
                    </VStack>
                  ) : isActive ? (
                    <VStack spacing={3}>
                      <Box
                        w="120px"
                        h="120px"
                        bg="rgba(255,255,255,0.2)"
                        borderRadius="full"
                        display="flex"
                        alignItems="center"
                        justifyContent="center"
                        fontSize="4xl"
                        backdropFilter="blur(10px)"
                        border="2px solid rgba(255,255,255,0.3)"
                      >
                        {selectedDoctor?.avatar}
                      </Box>
                      <VStack spacing={1}>
                        <Text color="white" fontSize="lg" fontWeight="bold">
                          {selectedDoctor?.name}
                        </Text>
                        <Text color="white" fontSize="sm" opacity={0.9}>
                          {selectedDoctor?.specialty}
                        </Text>
                        <Text color="white" fontSize="xs" opacity={0.8} textAlign="center">
                          {selectedDoctor?.experience}
                        </Text>
                      </VStack>
                    </VStack>
                  ) : (
                    <VStack spacing={3}>
                      <Icon as={FaUserMd} color="white" boxSize={12} opacity={0.7} />
                      <Text color="white" fontSize="lg" fontWeight="medium">
                        Ready for Holographic Consultation
                      </Text>
                      <Text color="white" fontSize="sm" opacity={0.8} textAlign="center">
                        Select a specialist and start your 3D medical consultation
                      </Text>
                    </VStack>
                  )}
                  
                  {/* Holographic Effects */}
                  <Box
                    position="absolute"
                    top="50%"
                    left="50%"
                    transform="translate(-50%, -50%)"
                    w="200px"
                    h="200px"
                    borderRadius="full"
                    border="1px solid rgba(255,255,255,0.1)"
                    animation="pulse 2s infinite"
                  />
                </Box>

                {/* Controls */}
                <HStack spacing={2} w="full" justify="center">
                  {!isActive ? (
                    <Button
                      size="sm"
                      variant="premium"
                      leftIcon={<FaPlay />}
                      onClick={startSession}
                      disabled={isLoading}
                    >
                      Start Consultation
                    </Button>
                  ) : (
                    <>
                      <Button
                        size="sm"
                        variant="outline"
                        leftIcon={isRecording ? <FaPause /> : <FaVideo />}
                        onClick={toggleRecording}
                        colorScheme={isRecording ? 'red' : 'gray'}
                      >
                        {isRecording ? 'Stop Recording' : 'Record'}
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        leftIcon={<FaStop />}
                        onClick={stopSession}
                        colorScheme="red"
                      >
                        End Session
                      </Button>
                    </>
                  )}
                </HStack>

                {/* Session Info */}
                {isActive && (
                  <HStack spacing={4} justify="center">
                    <HStack spacing={1}>
                      <Icon as={FaClock} color="gray.500" boxSize={3} />
                      <Text fontSize="xs" color="gray.600">
                        {formatTime(sessionTime)}
                      </Text>
                    </HStack>
                    {isRecording && (
                      <HStack spacing={1}>
                        <Box w={2} h={2} bg="red.500" borderRadius="full" animation="pulse 1s infinite" />
                        <Text fontSize="xs" color="red.600" fontWeight="medium">
                          Recording
                        </Text>
                      </HStack>
                    )}
                  </HStack>
                )}
              </VStack>
            </CardBody>
          </Card>

          {/* Premium Features */}
          <SimpleGrid columns={{ base: 1, md: 3 }} spacing={3}>
            <Card variant="holographic">
              <CardBody p={3}>
                <VStack spacing={2}>
                  <Icon as={FaBrain} color="blue.600" boxSize={5} />
                  <Text fontSize="sm" fontWeight="semibold" color="blue.800">
                    AI-Powered Diagnosis
                  </Text>
                  <Text fontSize="xs" color="blue.700" textAlign="center">
                    Advanced symptom analysis with machine learning
                  </Text>
                </VStack>
              </CardBody>
            </Card>
            
            <Card variant="holographic">
              <CardBody p={3}>
                <VStack spacing={2}>
                  <Icon as={FaShieldAlt} color="green.600" boxSize={5} />
                  <Text fontSize="sm" fontWeight="semibold" color="green.800">
                    HIPAA Compliant
                  </Text>
                  <Text fontSize="xs" color="green.700" textAlign="center">
                    Your health data is secure and encrypted
                  </Text>
                </VStack>
              </CardBody>
            </Card>
            
            <Card variant="holographic">
              <CardBody p={3}>
                <VStack spacing={2}>
                  <Icon as={FaHospital} color="purple.600" boxSize={5} />
                  <Text fontSize="sm" fontWeight="semibold" color="purple.800">
                    24/7 Availability
                  </Text>
                  <Text fontSize="xs" color="purple.700" textAlign="center">
                    Access medical expertise anytime, anywhere
                  </Text>
                </VStack>
              </CardBody>
            </Card>
          </SimpleGrid>
        </VStack>
      </Container>
    </Box>
  );
};

export default HolographicDoctor;

import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Button,
  IconButton,
  useColorModeValue,
  Circle,
  useToast,
  Card,
  CardBody,
  Badge,
  Tooltip,
  Progress,
  Divider,
  Avatar,
  AvatarBadge,
  useDisclosure,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  FormControl,
  FormLabel,
  Switch,
  Slider,
  SliderTrack,
  SliderFilledTrack,
  SliderThumb,
  Select,
  Textarea,
  AlertDialog,
  AlertDialogBody,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogContent,
  AlertDialogOverlay,
  useBreakpointValue,
  Grid,
  GridItem,
  Center,
  Flex,
  Spinner,
  Link,
  Icon,
  Container,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  CircularProgress,
  CircularProgressLabel,
  Tag,
  TagLabel,
  TagLeftIcon,
  SimpleGrid,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
  FormHelperText,
} from '@chakra-ui/react';
import { AIService } from '../services/aiService';
import {
  FaMicrophone,
  FaMicrophoneSlash,
  FaUserMd,
  FaStethoscope,
  FaHeartbeat,
  FaThermometerHalf,
  FaAmbulance,
  FaPhone,
  FaVideo,
  FaVolumeUp,
  FaVolumeMute,
  FaPause,
  FaPlay,
  FaStop,
  FaRedo,
  FaCog,
  FaChartLine,
  FaFileAlt,
  FaDownload,
  FaShare,
  FaBookmark,
  FaExclamationTriangle,
  FaCheckCircle,
  FaTimesCircle,
  FaInfoCircle,
  FaBrain,
  FaEye,
  FaComments,
  FaWaveSquare,
  FaRobot,
  FaFlask,
  FaSearch,
  FaLungs,
  FaHeart,
  FaThermometerEmpty,
  FaMedkit,
  FaSignal,
  FaWifi,
  FaClock,
  FaCalendarAlt,
  FaUser,
  FaHome,
  FaArrowLeft,
} from 'react-icons/fa';

interface ProfessionalVoiceConsultationProps {
  onBack?: () => void;
  user?: any;
  mode?: string;
  onEmergencyDetected?: (symptoms: any, severity: any) => void;
  onConsultationComplete?: (summary: any) => void;
}

interface VitalSigns {
  heartRate: number;
  bloodPressure: string;
  temperature: number;
  oxygenSaturation: number;
  respiratoryRate: number;
}

interface ConsultationSession {
  id: string;
  startTime: Date;
  duration: number;
  status: 'active' | 'paused' | 'ended';
  vitalSigns: VitalSigns;
  symptoms: string[];
  aiAnalysis: any;
  recommendations: string[];
}

export const AIVoiceDoctor: React.FC<ProfessionalVoiceConsultationProps> = ({ onBack }) => {
  const [isListening, setIsListening] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [currentSession, setCurrentSession] = useState<ConsultationSession | null>(null);
  const [vitalSigns, setVitalSigns] = useState<VitalSigns>({
    heartRate: 72,
    bloodPressure: '120/80',
    temperature: 98.6,
    oxygenSaturation: 98,
    respiratoryRate: 16,
  });
  const [sessionDuration, setSessionDuration] = useState(0);
  const [transcribedText, setTranscribedText] = useState('');
  const [aiResponse, setAiResponse] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [emergencyDetected, setEmergencyDetected] = useState(false);
  
  const toast = useToast();
  const aiService = AIService.getInstance();
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'white');
  const mutedTextColor = useColorModeValue('gray.600', 'gray.400');

  // Session timer
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (currentSession?.status === 'active') {
      interval = setInterval(() => {
        setSessionDuration(prev => prev + 1);
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [currentSession?.status]);

  // Simulate vital signs monitoring
  useEffect(() => {
    const interval = setInterval(() => {
      setVitalSigns(prev => ({
        heartRate: prev.heartRate + (Math.random() - 0.5) * 4,
        bloodPressure: `${Math.round(110 + Math.random() * 20)}/${Math.round(70 + Math.random() * 20)}`,
        temperature: prev.temperature + (Math.random() - 0.5) * 0.2,
        oxygenSaturation: prev.oxygenSaturation + (Math.random() - 0.5) * 2,
        respiratoryRate: prev.respiratoryRate + (Math.random() - 0.5) * 2,
      }));
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  const startConsultation = () => {
    const session: ConsultationSession = {
      id: Date.now().toString(),
      startTime: new Date(),
      duration: 0,
      status: 'active',
      vitalSigns,
      symptoms: [],
      aiAnalysis: null,
      recommendations: [],
    };
    setCurrentSession(session);
    setSessionDuration(0);
    toast({
      title: 'Consultation Started',
      description: 'AI doctor is ready to assist you',
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  const stopConsultation = () => {
    if (currentSession) {
      setCurrentSession({ ...currentSession, status: 'ended' });
      toast({
        title: 'Consultation Ended',
        description: 'Session has been completed',
        status: 'info',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const toggleVoiceInput = async () => {
    if (!isListening) {
      setIsListening(true);
      // Simulate voice recognition
      setTimeout(() => {
        setTranscribedText('I have been experiencing chest pain and shortness of breath for the past few hours.');
        setIsListening(false);
        processVoiceInput();
      }, 3000);
    } else {
      setIsListening(false);
    }
  };

  const processVoiceInput = async () => {
    if (!transcribedText) return;
    
    setIsProcessing(true);
    try {
      const response = await aiService.analyzeSymptoms({ symptoms: [transcribedText] });
      setAiResponse(response.analysis || 'Analysis completed');
      
      // Check for emergency conditions
      if (response.urgency === 'emergency') {
        setEmergencyDetected(true);
        toast({
          title: 'Emergency Detected!',
          description: 'Please seek immediate medical attention',
          status: 'error',
          duration: 0,
          isClosable: true,
        });
      }
    } catch (error) {
      toast({
        title: 'Analysis Error',
        description: 'Failed to analyze symptoms',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsProcessing(false);
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const getVitalSignsColor = (value: number, normalRange: [number, number]) => {
    if (value < normalRange[0] || value > normalRange[1]) return 'red.500';
    return 'green.500';
  };

  return (
    <Box minH="100vh" bg="gray.50">
      {/* Header */}
      <Box bg="white" borderBottom="1px solid" borderColor={borderColor} px={4} py={3}>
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
              <Avatar size="sm" bg="blue.500" icon={<FaUserMd />} />
              <VStack spacing={0} align="start">
                <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                  AI Voice Doctor
                </Text>
                <Badge size="sm" colorScheme="blue" fontSize="xs">
                  Professional
                </Badge>
              </VStack>
            </HStack>
          </HStack>
          
          <HStack spacing={2}>
            <Icon as={FaUserMd} color="blue.500" boxSize={4} />
            <Text fontSize="xs" color="blue.600" fontWeight="medium">
              AI Physician
            </Text>
          </HStack>
        </HStack>
      </Box>

      <Container maxW="6xl" px={4} py={6}>
        <VStack spacing={6} align="stretch">
          
          {/* Emergency Alert */}
          {emergencyDetected && (
            <Alert status="error" borderRadius="md">
              <AlertIcon />
              <Box>
                <AlertTitle>Emergency Condition Detected!</AlertTitle>
                <AlertDescription>
                  Based on your symptoms, please seek immediate medical attention. 
                  Call emergency services if needed.
                </AlertDescription>
              </Box>
            </Alert>
          )}

          {/* Main Consultation Interface */}
          <Grid templateColumns={{ base: '1fr', lg: '2fr 1fr' }} gap={6}>
            
            {/* Left Panel - Voice Interface */}
            <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
              <CardBody p={6}>
                <VStack spacing={6} align="stretch">
                  
                  {/* AI Doctor Avatar */}
                  <Center>
                    <VStack spacing={3}>
                      <Circle
                        size="120px"
                        bg="linear-gradient(135deg, blue.500, purple.500)"
                        position="relative"
                      >
                        <Icon as={FaUserMd} color="white" boxSize={12} />
                        {isListening && (
                          <Circle
                            size="140px"
                            border="2px solid"
                            borderColor="blue.300"
                            position="absolute"
                            animation="pulse 1.5s infinite"
                          />
                        )}
                      </Circle>
                      <VStack spacing={1}>
                        <Text fontSize="lg" fontWeight="bold" color={textColor}>
                          Dr. AI Assistant
                        </Text>
                        <Text fontSize="sm" color={mutedTextColor}>
                          Professional Medical AI
                        </Text>
                        <Badge colorScheme={currentSession ? 'green' : 'gray'}>
                          {currentSession ? 'Active' : 'Ready'}
                        </Badge>
                      </VStack>
                    </VStack>
                  </Center>

                  {/* Voice Controls */}
                  <VStack spacing={4}>
                    <HStack spacing={4}>
                      <Button
                        size="lg"
                        colorScheme={isListening ? 'red' : 'blue'}
                        leftIcon={<Icon as={isListening ? FaMicrophoneSlash : FaMicrophone} />}
                        onClick={toggleVoiceInput}
                        disabled={!currentSession}
                        w="200px"
                      >
                        {isListening ? 'Stop Listening' : 'Start Voice Input'}
                      </Button>
                      
                      <Button
                        size="lg"
                        variant="outline"
                        leftIcon={<Icon as={isRecording ? FaStop : FaPlay} />}
                        onClick={() => setIsRecording(!isRecording)}
                        disabled={!currentSession}
                      >
                        {isRecording ? 'Stop Recording' : 'Record Session'}
                      </Button>
                    </HStack>

                    {currentSession && (
                      <HStack spacing={4}>
                        <Text fontSize="sm" color={mutedTextColor}>
                          Session Duration: {formatTime(sessionDuration)}
                        </Text>
                        <Badge colorScheme="blue">
                          {currentSession.status}
                        </Badge>
                      </HStack>
                    )}
                  </VStack>

                  {/* Transcribed Text */}
                  {transcribedText && (
                    <Card variant="outline">
                      <CardBody p={4}>
                        <VStack spacing={2} align="stretch">
                          <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                            Your Symptoms:
                          </Text>
                          <Text fontSize="sm" color={mutedTextColor}>
                            "{transcribedText}"
                          </Text>
                        </VStack>
                      </CardBody>
                    </Card>
                  )}

                  {/* AI Response */}
                  {aiResponse && (
                    <Card variant="outline" bg="blue.50">
                      <CardBody p={4}>
                        <VStack spacing={2} align="stretch">
                          <HStack>
                            <Icon as={FaBrain} color="blue.500" />
                            <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                              AI Analysis:
                            </Text>
                          </HStack>
                          <Text fontSize="sm" color={textColor}>
                            {aiResponse}
                          </Text>
                        </VStack>
                      </CardBody>
                    </Card>
                  )}

                  {/* Processing Indicator */}
                  {isProcessing && (
                    <Center>
                      <VStack spacing={2}>
                        <Spinner size="md" color="blue.500" />
                        <Text fontSize="sm" color={mutedTextColor}>
                          Analyzing symptoms...
                        </Text>
                      </VStack>
                    </Center>
                  )}
                </VStack>
              </CardBody>
            </Card>

            {/* Right Panel - Vital Signs & Controls */}
            <VStack spacing={6} align="stretch">
              
              {/* Session Controls */}
              <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                <CardBody p={4}>
                  <VStack spacing={4} align="stretch">
                    <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                      Session Controls
                    </Text>
                    
                    {!currentSession ? (
                      <Button
                        colorScheme="blue"
                        leftIcon={<Icon as={FaPlay} />}
                        onClick={startConsultation}
                        size="lg"
                      >
                        Start Consultation
                      </Button>
                    ) : (
                      <Button
                        colorScheme="red"
                        leftIcon={<Icon as={FaStop} />}
                        onClick={stopConsultation}
                        size="lg"
                      >
                        End Consultation
                      </Button>
                    )}
                  </VStack>
                </CardBody>
              </Card>

              {/* Vital Signs Monitor */}
              <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                <CardBody p={4}>
                  <VStack spacing={4} align="stretch">
                    <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                      Vital Signs Monitor
                    </Text>
                    
                    <SimpleGrid columns={2} spacing={3}>
                      <Stat>
                        <StatLabel fontSize="xs">Heart Rate</StatLabel>
                        <StatNumber 
                          fontSize="lg" 
                          color={getVitalSignsColor(vitalSigns.heartRate, [60, 100])}
                        >
                          {Math.round(vitalSigns.heartRate)} bpm
                        </StatNumber>
                        <StatHelpText fontSize="xs">Normal: 60-100</StatHelpText>
                      </Stat>
                      
                      <Stat>
                        <StatLabel fontSize="xs">Blood Pressure</StatLabel>
                        <StatNumber fontSize="lg" color="blue.500">
                          {vitalSigns.bloodPressure}
                        </StatNumber>
                        <StatHelpText fontSize="xs">mmHg</StatHelpText>
                      </Stat>
                      
                      <Stat>
                        <StatLabel fontSize="xs">Temperature</StatLabel>
                        <StatNumber fontSize="lg" color="orange.500">
                          {vitalSigns.temperature.toFixed(1)}°F
                        </StatNumber>
                        <StatHelpText fontSize="xs">Normal: 97-99°F</StatHelpText>
                      </Stat>
                      
                      <Stat>
                        <StatLabel fontSize="xs">O₂ Saturation</StatLabel>
                        <StatNumber 
                          fontSize="lg" 
                          color={getVitalSignsColor(vitalSigns.oxygenSaturation, [95, 100])}
                        >
                          {Math.round(vitalSigns.oxygenSaturation)}%
                        </StatNumber>
                        <StatHelpText fontSize="xs">Normal: 95-100%</StatHelpText>
                      </Stat>
                    </SimpleGrid>
                  </VStack>
                </CardBody>
              </Card>

              {/* Quick Actions */}
              <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                <CardBody p={4}>
                  <VStack spacing={3} align="stretch">
                    <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                      Quick Actions
                    </Text>
                    
                    <Button
                      size="sm"
                      variant="outline"
                      leftIcon={<Icon as={FaFileAlt} />}
                      onClick={() => {/* Export session */}}
                    >
                      Export Session
                    </Button>
                    
                    <Button
                      size="sm"
                      variant="outline"
                      leftIcon={<Icon as={FaShare} />}
                      onClick={() => {/* Share with doctor */}}
                    >
                      Share with Doctor
                    </Button>
                    
                    <Button
                      size="sm"
                      variant="outline"
                      leftIcon={<Icon as={FaAmbulance} />}
                      onClick={() => {/* Emergency contact */}}
                      colorScheme="red"
                    >
                      Emergency Contact
                    </Button>
                  </VStack>
                </CardBody>
              </Card>
            </VStack>
          </Grid>
        </VStack>
      </Container>
    </Box>
  );
}; 
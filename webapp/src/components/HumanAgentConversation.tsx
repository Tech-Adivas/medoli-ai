import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Button,
  IconButton,
  useColorModeValue,
  Flex,
  Avatar,
  Badge,
  Spinner,
  useToast,
  Card,
  CardBody,
  Divider,
  Textarea,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  useDisclosure,
  Progress,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Select,
  Switch,
  FormControl,
  FormLabel,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  List,
  ListItem,
  ListIcon,
  Drawer,
  DrawerBody,
  DrawerHeader,
  DrawerOverlay,
  DrawerContent,
  DrawerCloseButton,
  useBreakpointValue,
  Collapse,
  ScaleFade,
  SlideFade,
  Tooltip,
  Image,
  SimpleGrid,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
} from '@chakra-ui/react';
import {
  FaMicrophone,
  FaMicrophoneSlash,
  FaPaperPlane,
  FaCamera,
  FaImage,
  FaFileUpload,
  FaTimes,
  FaPlay,
  FaPause,
  FaVolumeUp,
  FaVolumeMute,
  FaDownload,
  FaShare,
  FaHeart,
  FaRegHeart,
  FaUser,
  FaRobot,
  FaBrain,
  FaChartLine,
  FaCog,
  FaHistory,
  FaBookmark,
  FaSearch,
  FaFilter,
  FaEllipsisV,
  FaPhone,
  FaVideo,
  FaSmile,
  FaMapMarkerAlt,
  FaClock,
  FaCheckCircle,
  FaExclamationTriangle,
  FaInfoCircle,
  FaLightbulb,
  FaShieldAlt,
  FaSync,
  FaWifi,
  FaSignal,
  FaUserMd,
  FaStar,
  FaGraduationCap,
  FaLanguage,
  FaCalendar,
  FaPhoneAlt,
  FaComments,
  FaHandshake,
  FaArrowUp,
  FaArrowDown,
  FaPauseCircle,
  FaPlayCircle,
  FaStopCircle,
  FaRecordVinyl,
  FaStop,
  FaRedo,
  FaUndo,
  FaCopy,
  FaPaste,
  FaCut,
  FaBold,
  FaItalic,
  FaUnderline,
  FaListUl,
  FaListOl,
  FaQuoteLeft,
  FaCode,
  FaLink,
  FaUnlink,
  FaImage as FaImageIcon,
  FaFile,
  FaFileAlt,
  FaFileUpload as FaFileUploadIcon,
} from 'react-icons/fa';
import { motion, AnimatePresence } from 'framer-motion';
import { ConversationService, ConversationMessage, ConversationSession, HumanAgent, EscalationRequest } from '../services/conversationService';
import { useLanguage } from './LanguageContext';

interface HumanAgentConversationProps {
  onBack?: () => void;
  sessionId?: string;
  user?: any;
  initialAgent?: HumanAgent;
  escalationReason?: string;
}

const MotionBox = motion(Box);
const MotionFlex = motion(Flex);
const MotionCard = motion(Card);

export const HumanAgentConversation: React.FC<HumanAgentConversationProps> = ({
  onBack,
  sessionId,
  user,
  initialAgent,
  escalationReason: initialEscalationReason,
}) => {
  const { language } = useLanguage();
  const [messages, setMessages] = useState<ConversationMessage[]>([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamingMessage, setStreamingMessage] = useState('');
  const [currentSession, setCurrentSession] = useState<ConversationSession | null>(null);
  const [assignedAgent, setAssignedAgent] = useState<HumanAgent | null>(initialAgent || null);
  const [availableAgents, setAvailableAgents] = useState<HumanAgent[]>([]);
  const [isAgentSelectionOpen, setIsAgentSelectionOpen] = useState(false);
  const [isEscalationOpen, setIsEscalationOpen] = useState(false);
  const [escalationReason, setEscalationReason] = useState(initialEscalationReason || '');
  const [selectedPriority, setSelectedPriority] = useState<'medium' | 'high' | 'urgent'>('medium');
  const [isVoiceOutputEnabled, setIsVoiceOutputEnabled] = useState(true);
  const [isAutoScroll, setIsAutoScroll] = useState(true);
  const [isTypingIndicator, setIsTypingIndicator] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [recordingDuration, setRecordingDuration] = useState(0);
  const [isVideoCall, setIsVideoCall] = useState(false);
  const [isAudioCall, setIsAudioCall] = useState(false);
  const [callStatus, setCallStatus] = useState<'idle' | 'connecting' | 'connected' | 'ended'>('idle');
  const [waitTime, setWaitTime] = useState<number | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isCameraOpen, setIsCameraOpen] = useState(false);
  const [capturedImage, setCapturedImage] = useState<string | null>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const streamRef = useRef<MediaStream | null>(null);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const conversationServiceRef = useRef<ConversationService | null>(null);
  const recordingIntervalRef = useRef<NodeJS.Timeout | null>(null);
  const waitTimeIntervalRef = useRef<NodeJS.Timeout | null>(null);

  const toast = useToast();
  const { isOpen: isImageModalOpen, onOpen: onImageModalOpen, onClose: onImageModalClose } = useDisclosure();
  const { isOpen: isAgentProfileOpen, onOpen: onAgentProfileOpen, onClose: onAgentProfileClose } = useDisclosure();

  // Responsive breakpoints
  const isMobile = useBreakpointValue({ base: true, md: false });
  const isTablet = useBreakpointValue({ base: false, md: true, lg: false });

  // Color scheme
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const inputBgColor = useColorModeValue('gray.50', 'gray.700');
  const messageBgColor = useColorModeValue('gray.100', 'gray.700');
  const agentMessageBgColor = useColorModeValue('blue.50', 'blue.900');
  const systemMessageBgColor = useColorModeValue('yellow.50', 'yellow.900');
  const escalationMessageBgColor = useColorModeValue('red.50', 'red.900');

  // Initialize conversation service
  useEffect(() => {
    conversationServiceRef.current = new ConversationService();
    
    if (conversationServiceRef.current) {
      // Set up event listeners
      const unsubscribeMessage = conversationServiceRef.current.onMessage((message) => {
        handleIncomingMessage(message);
      });

      const unsubscribeSession = conversationServiceRef.current.onSessionUpdate((session) => {
        setCurrentSession(session);
      });

      const unsubscribeAgent = conversationServiceRef.current.onHumanAgentAssignment((agent) => {
        setAssignedAgent(agent);
        toast({
          title: 'Agent Assigned',
          description: `${agent.name} has joined the conversation`,
          status: 'success',
          duration: 5000,
          isClosable: true,
        });
      });

      // Connect to service
      conversationServiceRef.current.connect();

      // Initialize session
      initializeSession();

      // Load available agents
      loadAvailableAgents();

      return () => {
        unsubscribeMessage();
        unsubscribeSession();
        unsubscribeAgent();
        if (conversationServiceRef.current) {
          conversationServiceRef.current.destroy();
        }
      };
    }
  }, []);

  // Auto-scroll to bottom
  useEffect(() => {
    if (isAutoScroll && messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, streamingMessage, isAutoScroll]);

  // Handle recording duration
  useEffect(() => {
    if (isRecording) {
      recordingIntervalRef.current = setInterval(() => {
        setRecordingDuration(prev => prev + 1);
      }, 1000);
    } else {
      if (recordingIntervalRef.current) {
        clearInterval(recordingIntervalRef.current);
        recordingIntervalRef.current = null;
      }
      setRecordingDuration(0);
    }

    return () => {
      if (recordingIntervalRef.current) {
        clearInterval(recordingIntervalRef.current);
      }
    };
  }, [isRecording]);

  // Handle wait time updates
  useEffect(() => {
    if (waitTime !== null && waitTime > 0) {
      waitTimeIntervalRef.current = setInterval(() => {
        setWaitTime(prev => prev !== null ? Math.max(0, prev - 1) : null);
      }, 1000);
    } else {
      if (waitTimeIntervalRef.current) {
        clearInterval(waitTimeIntervalRef.current);
        waitTimeIntervalRef.current = null;
      }
    }

    return () => {
      if (waitTimeIntervalRef.current) {
        clearInterval(waitTimeIntervalRef.current);
      }
    };
  }, [waitTime]);

  const initializeSession = () => {
    const session: ConversationSession = {
      id: sessionId || conversationServiceRef.current?.generateSessionId() || `session_${Date.now()}`,
      title: `Human Agent Consultation - ${new Date().toLocaleString()}`,
      startTime: new Date(),
      lastActivity: new Date(),
      messageCount: 0,
      category: 'human_consultation',
      status: 'active',
      participants: [user?.id || 'user', 'human_agent'],
      tags: ['human_agent', 'consultation', 'real-time'],
      priority: 'medium',
    };
    setCurrentSession(session);

    // Add welcome message
    addSystemMessage('Welcome to human agent consultation. An agent will be assigned shortly.');
    
    // Simulate agent assignment
    setTimeout(() => {
      simulateAgentAssignment();
    }, 3000);
  };

  const loadAvailableAgents = async () => {
    if (conversationServiceRef.current) {
      try {
        const agents = await conversationServiceRef.current.getAvailableHumanAgents('general', language);
        setAvailableAgents(agents);
      } catch (error) {
        console.error('Error loading available agents:', error);
      }
    }
  };

  const simulateAgentAssignment = () => {
    const mockAgent: HumanAgent = {
      id: 'agent_1',
      name: 'Dr. Sarah Chen',
      specialty: 'Cardiovascular Surgery',
      avatar: '👩‍⚕️',
      rating: 4.9,
      experience: '15 years',
      languages: ['English', 'Mandarin', 'Spanish'],
      availability: 'online',
      currentSessions: 2,
      maxSessions: 5,
      specialties: ['Heart Surgery', 'Cardiac Imaging', 'Minimally Invasive Procedures'],
      certifications: ['Board Certified Cardiothoracic Surgeon', 'Fellowship in Advanced Cardiac Surgery'],
      responseTime: 30,
    };
    
    setAssignedAgent(mockAgent);
    addSystemMessage(`${mockAgent.name} has joined the conversation. How can I help you today?`);
    
    toast({
      title: 'Agent Assigned',
      description: `${mockAgent.name} is now available for consultation`,
      status: 'success',
      duration: 5000,
      isClosable: true,
    });
  };

  const handleIncomingMessage = (message: ConversationMessage) => {
    setMessages(prev => [...prev, message]);
    
    if (currentSession) {
      setCurrentSession(prev => prev ? {
        ...prev,
        messageCount: prev.messageCount + 1,
        lastActivity: new Date(),
      } : null);
    }

    // Handle different message types
    switch (message.sender) {
      case 'human':
        handleHumanAgentMessage(message);
        break;
      case 'system':
        handleSystemMessage(message);
        break;
      default:
        break;
    }
  };

  const handleHumanAgentMessage = (message: ConversationMessage) => {
    // Handle human agent specific logic
    if (message.metadata?.humanAgent) {
      setAssignedAgent(prev => prev ? {
        ...prev,
        ...message.metadata?.humanAgent,
      } : null);
    }
  };

  const handleSystemMessage = (message: ConversationMessage) => {
    // Handle system messages (escalation, agent changes, etc.)
    if (message.text.includes('escalated')) {
      setIsEscalationOpen(true);
    }
  };

  const addMessage = (message: ConversationMessage) => {
    setMessages(prev => [...prev, message]);
  };

  const addSystemMessage = (text: string) => {
    const message: ConversationMessage = {
      id: `system_${Date.now()}`,
      text,
      sender: 'system',
      timestamp: new Date(),
      type: 'system',
    };
    addMessage(message);
  };

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isStreaming || isProcessing) return;

    const userMessage: ConversationMessage = {
      id: `user_${Date.now()}`,
      text: inputMessage.trim(),
      sender: 'user',
      timestamp: new Date(),
      type: 'text',
      context: {
        previousMessages: messages.slice(-5).map(m => m.text),
        userProfile: user,
        sessionData: currentSession,
      },
    };

    addMessage(userMessage);
    setInputMessage('');
    setIsTyping(false);

    // Send message via conversation service
    if (conversationServiceRef.current && currentSession) {
      try {
        await conversationServiceRef.current.sendMessage({
          message: userMessage.text,
          sessionId: currentSession.id,
          userId: user?.id || 'user',
          language,
          context: {
            sessionId: currentSession.id,
            agentId: assignedAgent?.id,
            userProfile: user,
          },
        });
      } catch (error) {
        console.error('Error sending message:', error);
        addSystemMessage('Failed to send message. Please try again.');
      }
    }
  };

  const handleVoiceInput = async () => {
    if (!conversationServiceRef.current) return;

    try {
      if (!isRecording) {
        setIsRecording(true);
        await conversationServiceRef.current.startVoiceRecording();
      } else {
        setIsRecording(false);
        const result = await conversationServiceRef.current.stopVoiceRecording();
        if (result.success && result.text) {
          setInputMessage(result.text);
          toast({
            title: 'Voice Input',
            description: `Recognized: "${result.text}"`,
            status: 'success',
            duration: 3000,
            isClosable: true,
          });
        }
      }
    } catch (error) {
      console.error('Voice input error:', error);
      setIsRecording(false);
      toast({
        title: 'Voice Input Error',
        description: 'Failed to process voice input',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file && conversationServiceRef.current && currentSession) {
      const message: ConversationMessage = {
        id: `file_${Date.now()}`,
        text: `Uploaded file: ${file.name}`,
        sender: 'user',
        timestamp: new Date(),
        type: 'file',
        metadata: {
          fileName: file.name,
          fileSize: `${(file.size / 1024).toFixed(1)} KB`,
        },
      };
      addMessage(message);
      
      // Upload file
      conversationServiceRef.current.uploadFile(currentSession.id, file);
    }
  };

  const handleEscalation = async () => {
    if (!conversationServiceRef.current || !currentSession) return;

    try {
      const escalationRequest: EscalationRequest = {
        sessionId: currentSession.id,
        reason: escalationReason || '',
        priority: selectedPriority,
        category: 'human_consultation',
        userId: user?.id || 'user',
        currentContext: {
          messages: messages.slice(-10).map(m => m.text),
          assignedAgent: assignedAgent,
          sessionData: currentSession,
        },
      };

      await conversationServiceRef.current.requestEscalation(escalationRequest);
      
      addSystemMessage(`Conversation escalated to ${selectedPriority} priority. Reason: ${escalationReason}`);
      
      toast({
        title: 'Escalation Requested',
        description: 'Your request has been escalated to a higher priority',
        status: 'warning',
        duration: 5000,
        isClosable: true,
      });

      setIsEscalationOpen(false);
      setEscalationReason('');
    } catch (error) {
      console.error('Error requesting escalation:', error);
      toast({
        title: 'Escalation Error',
        description: 'Failed to request escalation',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const handleCall = (type: 'audio' | 'video') => {
    if (type === 'audio') {
      setIsAudioCall(true);
      setCallStatus('connecting');
    } else {
      setIsVideoCall(true);
      setCallStatus('connecting');
    }

    // Simulate call connection
    setTimeout(() => {
      setCallStatus('connected');
      addSystemMessage(`${type === 'audio' ? 'Audio' : 'Video'} call connected`);
    }, 2000);
  };

  const handleEndCall = () => {
    setCallStatus('ended');
    setIsAudioCall(false);
    setIsVideoCall(false);
    addSystemMessage('Call ended');
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getMessageBgColor = (message: ConversationMessage) => {
    switch (message.sender) {
      case 'user':
        return messageBgColor;
      case 'human':
        return agentMessageBgColor;
      case 'system':
        return systemMessageBgColor;
      default:
        return messageBgColor;
    }
  };

  const renderMessage = (message: ConversationMessage) => {
    const isUser = message.sender === 'user';
    const isHumanAgent = message.sender === 'human';
    const isSystem = message.sender === 'system';

    return (
      <MotionFlex
        key={message.id}
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        justify={isUser ? 'flex-end' : 'flex-start'}
        mb={4}
        px={[2, 4]}
      >
        <Box
          maxW={['85%', '70%']}
          bg={getMessageBgColor(message)}
          borderRadius="xl"
          p={[3, 4]}
          position="relative"
          boxShadow="sm"
          borderLeft={isSystem ? '4px solid' : 'none'}
          borderLeftColor={isSystem ? 'yellow.400' : undefined}
        >
          {/* Message Header */}
          <HStack justify="space-between" mb={2} align="center">
            <HStack spacing={2}>
              <Avatar
                size="xs"
                name={
                  isUser ? 'You' : 
                  isHumanAgent ? assignedAgent?.name || 'Human Agent' : 
                  'System'
                }
                src={isHumanAgent ? assignedAgent?.avatar : undefined}
                bg={
                  isUser ? 'blue.500' : 
                  isHumanAgent ? 'green.500' : 
                  'yellow.500'
                }
                icon={
                  isUser ? <FaUser /> : 
                  isHumanAgent ? <FaUserMd /> : 
                  <FaInfoCircle />
                }
              />
              <VStack align="start" spacing={0}>
                <Text fontSize="sm" fontWeight="medium" color={useColorModeValue('gray.600', 'gray.300')}>
                  {isUser ? 'You' : isHumanAgent ? assignedAgent?.name || 'Human Agent' : 'System'}
                </Text>
                {isHumanAgent && assignedAgent && (
                  <Text fontSize="xs" color={useColorModeValue('gray.500', 'gray.400')}>
                    {assignedAgent.specialty}
                  </Text>
                )}
              </VStack>
              {isHumanAgent && assignedAgent && (
                <HStack spacing={1}>
                  <FaStar color="gold" size={12} />
                  <Text fontSize="xs" color={useColorModeValue('gray.500', 'gray.400')}>
                    {assignedAgent.rating}
                  </Text>
                </HStack>
              )}
            </HStack>
            <Text fontSize="xs" color={useColorModeValue('gray.500', 'gray.400')}>
              {formatTime(message.timestamp)}
            </Text>
          </HStack>

          {/* Message Content */}
          <Box>
            <Text fontSize={['sm', 'md']} lineHeight="1.6">
              {message.text}
            </Text>
          </Box>

          {/* Message Actions */}
          {isHumanAgent && (
            <HStack justify="flex-end" mt={2} spacing={1}>
              <IconButton
                icon={<FaRegHeart />}
                aria-label="Like message"
                size="xs"
                variant="ghost"
                colorScheme="red"
              />
              <IconButton
                icon={<FaShare />}
                aria-label="Share message"
                size="xs"
                variant="ghost"
              />
              <IconButton
                icon={<FaBookmark />}
                aria-label="Bookmark message"
                size="xs"
                variant="ghost"
              />
            </HStack>
          )}
        </Box>
      </MotionFlex>
    );
  };

  const openCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { 
          width: { ideal: 1280 }, 
          height: { ideal: 720 } 
        } 
      });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
      setIsCameraOpen(true);
    } catch (error) {
      console.error('Error accessing camera:', error);
      toast({
        title: 'Camera Error',
        description: 'Unable to access camera. Please check permissions.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const closeCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    setIsCameraOpen(false);
    setCapturedImage(null);
  };

  const captureImage = () => {
    if (videoRef.current && canvasRef.current) {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      const context = canvas.getContext('2d');
      
      if (context) {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        context.drawImage(video, 0, 0);
        
        const imageData = canvas.toDataURL('image/jpeg');
        setCapturedImage(imageData);
        
        // Send captured image to conversation
        if (imageData) {
          // Here you could also send the actual image data to the backend
        }
      }
    }
  };

  const retakePhoto = () => {
    setCapturedImage(null);
  };

  const sendCapturedImage = () => {
    if (capturedImage) {
      // Here you could send the actual image data to the backend
      closeCamera();
    }
  };

  return (
    <Box h="100vh" display="flex" flexDirection="column" bg={useColorModeValue('gray.50', 'gray.900')}>
      {/* Header */}
      <Box
        bg={bgColor}
        borderBottom="1px solid"
        borderColor={borderColor}
        px={[3, 6]}
        py={[3, 4]}
        position="sticky"
        top={0}
        zIndex={10}
      >
        <HStack justify="space-between" align="center">
          <HStack spacing={4}>
            {onBack && (
              <IconButton
                icon={<FaTimes />}
                aria-label="Back"
                variant="ghost"
                size="sm"
                onClick={onBack}
              />
            )}
            <VStack align="start" spacing={0}>
              <Text fontSize={['lg', 'xl']} fontWeight="bold" color={useColorModeValue('gray.800', 'white')}>
                Human Agent Consultation
              </Text>
              <Text fontSize="sm" color={useColorModeValue('gray.600', 'gray.300')}>
                {assignedAgent ? `Connected with ${assignedAgent.name}` : 'Connecting to agent...'}
              </Text>
            </VStack>
          </HStack>

          <HStack spacing={3}>
            {/* Agent Status */}
            {assignedAgent && (
              <HStack spacing={2} bg={useColorModeValue('green.100', 'green.900')} px={3} py={1} borderRadius="full">
                <Box w={2} h={2} bg="green.500" borderRadius="full" />
                <Text fontSize="xs" color={useColorModeValue('green.700', 'green.300')}>
                  {assignedAgent.availability}
                </Text>
              </HStack>
            )}

            {/* Wait Time */}
            {waitTime !== null && waitTime > 0 && (
              <HStack spacing={2} bg={useColorModeValue('yellow.100', 'yellow.900')} px={3} py={1} borderRadius="full">
                <FaClock color="orange" size={12} />
                <Text fontSize="xs" color={useColorModeValue('yellow.700', 'yellow.300')}>
                  {Math.floor(waitTime / 60)}:{(waitTime % 60).toString().padStart(2, '0')}
                </Text>
              </HStack>
            )}

            {/* Call Controls */}
            {assignedAgent && (
              <HStack spacing={2}>
                <IconButton
                  icon={<FaPhoneAlt />}
                  aria-label="Audio call"
                  size="sm"
                  variant={isAudioCall ? 'solid' : 'ghost'}
                  colorScheme={isAudioCall ? 'green' : 'blue'}
                  onClick={() => handleCall('audio')}
                  isDisabled={callStatus === 'connecting'}
                />
                <IconButton
                  icon={<FaVideo />}
                  aria-label="Video call"
                  size="sm"
                  variant={isVideoCall ? 'solid' : 'ghost'}
                  colorScheme={isVideoCall ? 'green' : 'blue'}
                  onClick={() => handleCall('video')}
                  isDisabled={callStatus === 'connecting'}
                />
                {(isAudioCall || isVideoCall) && callStatus === 'connected' && (
                  <IconButton
                    icon={<FaStop />}
                    aria-label="End call"
                    size="sm"
                    variant="solid"
                    colorScheme="red"
                    onClick={handleEndCall}
                  />
                )}
              </HStack>
            )}

            {/* Escalation Button */}
            <IconButton
              icon={<FaArrowUp />}
              aria-label="Request escalation"
              size="sm"
              variant="ghost"
              colorScheme="orange"
              onClick={() => setIsEscalationOpen(true)}
            />

            {/* Agent Profile */}
            {assignedAgent && (
              <IconButton
                icon={<FaUserMd />}
                aria-label="Agent profile"
                size="sm"
                variant="ghost"
                onClick={onAgentProfileOpen}
              />
            )}
          </HStack>
        </HStack>
      </Box>

      {/* Messages Area */}
      <Box
        flex="1"
        overflowY="auto"
        px={[2, 4]}
        py={4}
        position="relative"
      >
        <VStack spacing={0} align="stretch">
          <AnimatePresence>
            {messages.map(renderMessage)}
          </AnimatePresence>
          
          {/* Typing Indicator */}
          {isTypingIndicator && assignedAgent && (
            <MotionFlex
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              justify="flex-start"
              mb={4}
              px={[2, 4]}
            >
              <Box
                maxW={['85%', '70%']}
                bg={agentMessageBgColor}
                borderRadius="xl"
                p={[3, 4]}
                boxShadow="sm"
              >
                <HStack spacing={2}>
                  <Avatar size="xs" name={assignedAgent.name} bg="green.500" icon={<FaUserMd />} />
                  <Text fontSize="sm" fontWeight="medium" color={useColorModeValue('gray.600', 'gray.300')}>
                    {assignedAgent.name}
                  </Text>
                  <Spinner size="xs" />
                  <Text fontSize="sm" color={useColorModeValue('gray.500', 'gray.400')}>
                    is typing...
                  </Text>
                </HStack>
              </Box>
            </MotionFlex>
          )}
          
          <div ref={messagesEndRef} />
        </VStack>
      </Box>

      {/* Input Area */}
      <Box
        bg={bgColor}
        borderTop="1px solid"
        borderColor={borderColor}
        p={[3, 4]}
        position="sticky"
        bottom={0}
      >
        <VStack spacing={3}>
          {/* Voice Output Toggle */}
          <HStack justify="center" w="full">
            <FormControl display="flex" alignItems="center" maxW="150px">
              <FormLabel htmlFor="voice-output" mb="0" fontSize="xs">
                Voice Output
              </FormLabel>
              <Switch
                id="voice-output"
                isChecked={isVoiceOutputEnabled}
                onChange={(e) => setIsVoiceOutputEnabled(e.target.checked)}
                colorScheme="green"
                size="sm"
              />
            </FormControl>
          </HStack>

          {/* Main Input */}
          <HStack spacing={[2, 3]} w="full">
            {/* Voice Input */}
            <IconButton
              icon={isRecording ? <FaStop /> : <FaMicrophone />}
              aria-label="Voice input"
              colorScheme={isRecording ? 'red' : 'blue'}
              variant={isRecording ? 'solid' : 'ghost'}
              size="lg"
              onClick={handleVoiceInput}
              isLoading={isRecording}
            />

            {/* Recording Duration */}
            {isRecording && (
              <Text fontSize="sm" color="red.500" fontWeight="bold">
                {formatDuration(recordingDuration)}
              </Text>
            )}

            {/* Text Input */}
            <Box flex="1" position="relative">
              <Textarea
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Type your message to the human agent..."
                resize="none"
                rows={1}
                minH="44px"
                maxH="120px"
                bg={inputBgColor}
                border="1px solid"
                borderColor={borderColor}
                _focus={{
                  borderColor: 'blue.500',
                  boxShadow: '0 0 0 1px var(--chakra-colors-blue-500)',
                }}
                pr="80px"
              />
              
              {/* Send Button */}
              <IconButton
                icon={<FaPaperPlane />}
                aria-label="Send message"
                colorScheme="blue"
                size="sm"
                position="absolute"
                right={2}
                bottom={2}
                onClick={handleSendMessage}
                isDisabled={!inputMessage.trim() || isStreaming || isProcessing}
                isLoading={isStreaming || isProcessing}
              />
            </Box>

            {/* File Upload */}
            <IconButton
              icon={<FaFileUpload />}
              aria-label="Upload file"
              variant="ghost"
              size="lg"
              onClick={() => fileInputRef.current?.click()}
              isDisabled={isStreaming || isProcessing}
            />

            {/* Camera */}
            <IconButton
              icon={<FaCamera />}
              aria-label="Take photo"
              variant="ghost"
              size="lg"
              onClick={() => openCamera()}
              isDisabled={isStreaming || isProcessing}
            />
          </HStack>

          {/* File Input (Hidden) */}
          <input
            ref={fileInputRef}
            type="file"
            onChange={handleFileUpload}
            style={{ display: 'none' }}
            accept="image/*,.pdf,.doc,.docx,.txt"
          />
        </VStack>
      </Box>

      {/* Escalation Modal */}
      <Modal isOpen={isEscalationOpen} onClose={() => setIsEscalationOpen(false)} size="md">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader>Request Escalation</ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={6}>
            <VStack spacing={4} align="stretch">
              <FormControl>
                <FormLabel>Priority Level</FormLabel>
                <Select
                  value={selectedPriority}
                  onChange={(e) => setSelectedPriority(e.target.value as any)}
                >
                  <option value="medium">Medium Priority</option>
                  <option value="high">High Priority</option>
                  <option value="urgent">Urgent Priority</option>
                </Select>
              </FormControl>

              <FormControl>
                <FormLabel>Reason for Escalation</FormLabel>
                <Textarea
                  value={escalationReason}
                  onChange={(e) => setEscalationReason(e.target.value)}
                  placeholder="Please describe why you need escalation..."
                  rows={4}
                />
              </FormControl>

              <Button
                colorScheme="orange"
                onClick={handleEscalation}
                isDisabled={!escalationReason?.trim()}
              >
                Request Escalation
              </Button>
            </VStack>
          </ModalBody>
        </ModalContent>
      </Modal>

      {/* Agent Profile Modal */}
      <Modal isOpen={isAgentProfileOpen} onClose={onAgentProfileClose} size="lg">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader>Agent Profile</ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={6}>
            {assignedAgent && (
              <VStack spacing={6} align="stretch">
                {/* Agent Info */}
                <HStack spacing={4}>
                  <Avatar size="xl" name={assignedAgent.name} src={assignedAgent.avatar} />
                  <VStack align="start" spacing={1}>
                    <Text fontSize="xl" fontWeight="bold">
                      {assignedAgent.name}
                    </Text>
                    <Text fontSize="md" color="gray.600">
                      {assignedAgent.specialty}
                    </Text>
                    <HStack spacing={2}>
                      <FaStar color="gold" />
                      <Text fontSize="sm">{assignedAgent.rating} Rating</Text>
                    </HStack>
                  </VStack>
                </HStack>

                <Divider />

                {/* Stats */}
                <SimpleGrid columns={2} spacing={4}>
                  <Stat>
                    <StatLabel>Experience</StatLabel>
                    <StatNumber>{assignedAgent.experience}</StatNumber>
                  </Stat>
                  <Stat>
                    <StatLabel>Response Time</StatLabel>
                    <StatNumber>{assignedAgent.responseTime}s</StatNumber>
                  </Stat>
                  <Stat>
                    <StatLabel>Current Sessions</StatLabel>
                    <StatNumber>{assignedAgent.currentSessions}/{assignedAgent.maxSessions}</StatNumber>
                  </Stat>
                  <Stat>
                    <StatLabel>Availability</StatLabel>
                    <StatNumber>
                      <Badge colorScheme="green">{assignedAgent.availability}</Badge>
                    </StatNumber>
                  </Stat>
                </SimpleGrid>

                <Divider />

                {/* Specialties */}
                <Box>
                  <Text fontWeight="semibold" mb={2}>Specialties</Text>
                  <HStack spacing={2} flexWrap="wrap">
                    {assignedAgent.specialties.map((specialty, index) => (
                      <Badge key={index} colorScheme="blue" variant="subtle">
                        {specialty}
                      </Badge>
                    ))}
                  </HStack>
                </Box>

                {/* Languages */}
                <Box>
                  <Text fontWeight="semibold" mb={2}>Languages</Text>
                  <HStack spacing={2} flexWrap="wrap">
                    {assignedAgent.languages.map((language, index) => (
                      <Badge key={index} colorScheme="green" variant="subtle">
                        {language}
                      </Badge>
                    ))}
                  </HStack>
                </Box>

                {/* Certifications */}
                <Box>
                  <Text fontWeight="semibold" mb={2}>Certifications</Text>
                  <List spacing={2}>
                    {assignedAgent.certifications.map((cert, index) => (
                      <ListItem key={index} fontSize="sm">
                        <ListIcon as={FaGraduationCap} color="blue.500" />
                        {cert}
                      </ListItem>
                    ))}
                  </List>
                </Box>
              </VStack>
            )}
          </ModalBody>
        </ModalContent>
      </Modal>

      {isCameraOpen && (
        <Modal isOpen={isCameraOpen} onClose={closeCamera} size="xl">
          <ModalOverlay />
          <ModalContent>
            <ModalHeader>Camera Capture</ModalHeader>
            <ModalCloseButton />
            <ModalBody>
              <VStack spacing={4}>
                {!capturedImage ? (
                  <>
                    <Box position="relative" width="100%" maxW="600px">
                      <video
                        ref={videoRef}
                        autoPlay
                        playsInline
                        style={{ width: '100%', borderRadius: '8px' }}
                      />
                      <canvas
                        ref={canvasRef}
                        style={{ display: 'none' }}
                      />
                    </Box>
                    <HStack spacing={4}>
                      <Button colorScheme="blue" onClick={captureImage}>
                        <FaCamera /> Capture Photo
                      </Button>
                      <Button colorScheme="red" onClick={closeCamera}>
                        Cancel
                      </Button>
                    </HStack>
                  </>
                ) : (
                  <>
                    <Box position="relative" width="100%" maxW="600px">
                      <Image
                        src={capturedImage}
                        alt="Captured"
                        borderRadius="8px"
                        width="100%"
                      />
                    </Box>
                    <HStack spacing={4}>
                      <Button colorScheme="green" onClick={sendCapturedImage}>
                        <FaCheckCircle /> Send Image
                      </Button>
                      <Button colorScheme="orange" onClick={retakePhoto}>
                        <FaRedo /> Retake
                      </Button>
                      <Button colorScheme="red" onClick={closeCamera}>
                        Cancel
                      </Button>
                    </HStack>
                  </>
                )}
              </VStack>
            </ModalBody>
          </ModalContent>
        </Modal>
      )}
    </Box>
  );
}; 
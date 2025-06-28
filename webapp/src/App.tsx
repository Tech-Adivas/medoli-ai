import React, { useState, useEffect, useRef } from 'react';
import {
  ChakraProvider,
  Box,
  VStack,
  HStack,
  Text,
  Input,
  Button,
  IconButton,
  useToast,
  Container,
  Flex,
  Grid,
  GridItem,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Badge,
  Avatar,
  Divider,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  useDisclosure,
  Select,
  Textarea,
  Image,
  Spinner,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Tooltip,
  useColorMode,
  useColorModeValue,
} from '@chakra-ui/react';
import {
  FaMicrophone,
  FaMicrophoneSlash,
  FaPaperPlane,
  FaCamera,
  FaImage,
  FaHeart,
  FaUser,
  FaCog,
  FaSignOutAlt,
  FaLanguage,
  FaVolumeUp,
  FaVolumeMute,
  FaFileUpload,
  FaTimes,
  FaCheck,
  FaExclamationTriangle,
  FaWifi,
  FaUnlink,
  FaSync,
  FaSun,
  FaMoon,
  FaHeartbeat,
  FaUserMd,
  FaUtensils,
  FaCreditCard,
  FaBell,
} from 'react-icons/fa';
import { theme } from './theme';
import { ChatMessage, User, MedicalAnalysis, SymptomAnalysis, MedicalReport, ConsultationRequest, NutritionFeedback } from './types';
import { AIService } from './services/aiService';
import { VoiceService } from './services/voiceService';
import { FileService } from './services/fileService';
import { WebSocketService } from './services/websocketService';
import { MedicalReportUpload } from './components/MedicalReportUpload';
import { VoiceSymptomAnalysis } from './components/VoiceSymptomAnalysis';
import { DoctorContact } from './components/DoctorContact';
import { ErrorBoundary } from './components/ErrorBoundary';

const App: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [selectedLanguage, setSelectedLanguage] = useState('en');
  const [user, setUser] = useState<User | null>(null);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isTextToSpeechEnabled, setIsTextToSpeechEnabled] = useState(false);
  const [activeTab, setActiveTab] = useState(0);
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamingMessage, setStreamingMessage] = useState('');
  const [connectionStatus, setConnectionStatus] = useState({ isConnected: false, useWebSocket: false });
  const [medicalReports, setMedicalReports] = useState<MedicalReport[]>([]);
  const [symptomAnalysis, setSymptomAnalysis] = useState<SymptomAnalysis | null>(null);
  const [consultationRequests, setConsultationRequests] = useState<ConsultationRequest[]>([]);
  const [nutritionFeedback, setNutritionFeedback] = useState<NutritionFeedback | null>(null);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const toast = useToast();
  
  const { isOpen: isLoginOpen, onOpen: onLoginOpen, onClose: onLoginClose } = useDisclosure();
  const { isOpen: isSettingsOpen, onOpen: onSettingsOpen, onClose: onSettingsClose } = useDisclosure();
  
  const { colorMode, toggleColorMode } = useColorMode();
  
  const aiService = new AIService();
  const voiceService = new VoiceService();
  const fileService = new FileService();
  const wsService = new WebSocketService();

  const languages = [
    { code: 'en', name: 'English', native: 'English' },
    { code: 'hi', name: 'Hindi', native: 'हिंदी' },
    { code: 'ta', name: 'Tamil', native: 'தமிழ்' },
    { code: 'te', name: 'Telugu', native: 'తెలుగు' },
    { code: 'bn', name: 'Bengali', native: 'বাংলা' },
    { code: 'mr', name: 'Marathi', native: 'मराठी' },
    { code: 'gu', name: 'Gujarati', native: 'ગુજરાતી' },
    { code: 'kn', name: 'Kannada', native: 'ಕನ್ನಡ' },
    { code: 'ml', name: 'Malayalam', native: 'മലയാളം' },
    { code: 'pa', name: 'Punjabi', native: 'ਪੰਜਾਬੀ' },
    { code: 'or', name: 'Odia', native: 'ଓଡ଼ିଆ' },
    { code: 'as', name: 'Assamese', native: 'অসমীয়া' },
  ];

  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');

  useEffect(() => {
    try {
      // Check authentication status
      checkAuthStatus();
      
      // Add welcome message
      if (messages.length === 0) {
        addWelcomeMessage();
      }

      // Monitor connection status
      const interval = setInterval(() => {
        try {
          setConnectionStatus(aiService.getConnectionStatus());
        } catch (error) {
          console.error('Error updating connection status:', error);
        }
      }, 5000);

      // Initialize WebSocket connection
      try {
        wsService.connect();
      } catch (error) {
        console.error('Error connecting to WebSocket:', error);
      }
      
      wsService.onConnect(() => {
        try {
          setConnectionStatus({ isConnected: true, useWebSocket: true });
          toast({
            title: 'Connected',
            description: 'Real-time AI connection established',
            status: 'success',
            duration: 2000,
            isClosable: true,
          });
        } catch (error) {
          console.error('Error in WebSocket onConnect:', error);
        }
      });

      wsService.onDisconnect(() => {
        try {
          setConnectionStatus({ isConnected: false, useWebSocket: false });
          toast({
            title: 'Disconnected',
            description: 'Real-time connection lost. Using HTTP fallback.',
            status: 'warning',
            duration: 3000,
            isClosable: true,
          });
        } catch (error) {
          console.error('Error in WebSocket onDisconnect:', error);
        }
      });

      wsService.onMessage((message) => {
        try {
          if (message.type === 'stream_chat') {
            // Handle streaming chat response
            setMessages(prev => {
              const newMessages = [...prev];
              const lastMessage = newMessages[newMessages.length - 1];
              
              if (lastMessage && !lastMessage.isUser) {
                lastMessage.text += message.content;
              } else {
                newMessages.push({
                  id: Date.now().toString(),
                  text: message.content,
                  isUser: false,
                  timestamp: new Date(),
                  language: selectedLanguage,
                });
              }
              
              return newMessages;
            });
          }
        } catch (error) {
          console.error('Error handling WebSocket message:', error);
        }
      });

      return () => {
        try {
          clearInterval(interval);
          wsService.disconnect();
        } catch (error) {
          console.error('Error in useEffect cleanup:', error);
        }
      };
    } catch (error) {
      console.error('Error in main useEffect:', error);
    }
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, streamingMessage]);

  const checkAuthStatus = async () => {
    try {
      const token = localStorage.getItem('authToken');
      if (token) {
        try {
          const userData = await aiService.getUserProfile(token);
          setUser(userData);
          setIsAuthenticated(true);
        } catch (error) {
          console.error('Auth check failed:', error);
          localStorage.removeItem('authToken');
          setIsAuthenticated(false);
        }
      }
    } catch (error) {
      console.error('Error checking auth status:', error);
      setIsAuthenticated(false);
    }
  };

  const addWelcomeMessage = () => {
    const welcomeMessage: ChatMessage = {
      id: Date.now().toString(),
      text: 'Hello! I\'m Medora, your AI healthcare assistant. How can I help you today?',
      isUser: false,
      timestamp: new Date(),
      language: selectedLanguage,
    };
    setMessages([welcomeMessage]);
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async () => {
    try {
      if (!inputMessage.trim() || isLoading) return;

      const userMessage: ChatMessage = {
        id: Date.now().toString(),
        text: inputMessage,
        isUser: true,
        timestamp: new Date(),
        language: selectedLanguage,
      };

      setMessages(prev => [...prev, userMessage]);
      setInputMessage('');
      setIsLoading(true);

      try {
        const response = await aiService.sendMessage(inputMessage, selectedLanguage);
        
        const aiMessage: ChatMessage = {
          id: (Date.now() + 1).toString(),
          text: response,
          isUser: false,
          timestamp: new Date(),
          language: selectedLanguage,
        };

        setMessages(prev => [...prev, aiMessage]);
      } catch (error) {
        console.error('AI service error:', error);
        const errorMessage: ChatMessage = {
          id: (Date.now() + 1).toString(),
          text: 'Sorry, I encountered an error. Please try again.',
          isUser: false,
          timestamp: new Date(),
          language: selectedLanguage,
        };
        setMessages(prev => [...prev, errorMessage]);
      }
    } catch (error) {
      console.error('Send message error:', error);
      toast({
        title: 'Error',
        description: 'Failed to send message. Please try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleVoiceInput = async () => {
    try {
      if (isListening) {
        voiceService.stopListening();
        setIsListening(false);
        return;
      }

      setIsListening(true);
      const text = await voiceService.startListening(selectedLanguage);
      setInputMessage(text);
      setIsListening(false);
    } catch (error) {
      console.error('Voice input error:', error);
      setIsListening(false);
      toast({
        title: 'Voice Input Error',
        description: 'Failed to process voice input. Please try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    try {
      const file = event.target.files?.[0];
      if (!file) return;

      setIsLoading(true);
      
      const response = await fileService.uploadFile(file, 'medical_image');
      
      if (response.analysis) {
        const aiMessage: ChatMessage = {
          id: Date.now().toString(),
          text: `I've analyzed your medical image. ${response.analysis.aiExplanation}`,
          isUser: false,
          timestamp: new Date(),
          language: selectedLanguage,
          medicalAnalysis: response.analysis,
        };
        setMessages(prev => [...prev, aiMessage]);
      }

      toast({
        title: 'Upload Successful',
        description: 'Medical image has been analyzed',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      console.error('File upload error:', error);
      toast({
        title: 'Upload Failed',
        description: 'Failed to upload and analyze image',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
      // Clear the file input
      if (event.target) {
        event.target.value = '';
      }
    }
  };

  const handleLogin = async (email: string, password: string) => {
    try {
      const response = await aiService.login(email, password);
      setUser(response.user);
      setIsAuthenticated(true);
      onLoginClose();
      toast({
        title: 'Login Successful',
        description: 'Welcome back!',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Login Failed',
        description: 'Invalid credentials. Please try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const handleLogout = () => {
    aiService.logout();
    setUser(null);
    setIsAuthenticated(false);
    setMessages([]);
    addWelcomeMessage();
    toast({
      title: 'Logged Out',
      description: 'You have been logged out successfully.',
      status: 'info',
      duration: 3000,
      isClosable: true,
    });
  };

  const handleReconnect = async () => {
    try {
      await aiService.reconnectWebSocket();
      toast({
        title: 'Reconnected',
        description: 'Successfully reconnected to AI service.',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Reconnection Failed',
        description: 'Failed to reconnect. Using fallback mode.',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const handleReportAnalyzed = (report: MedicalReport) => {
    setMedicalReports(prev => [...prev, report]);
    toast({
      title: 'Report Analyzed',
      description: `${report.reportType} report has been analyzed successfully`,
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  const handleSymptomAnalyzed = (analysis: SymptomAnalysis) => {
    setSymptomAnalysis(analysis);
    toast({
      title: 'Symptoms Analyzed',
      description: 'Voice symptoms have been analyzed',
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  const handleConsultationRequested = (request: ConsultationRequest) => {
    setConsultationRequests(prev => [...prev, request]);
    toast({
      title: 'Consultation Requested',
      description: 'Your consultation request has been sent',
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  return (
    <ChakraProvider theme={theme}>
      <ErrorBoundary>
        <Box minH="100vh" bg={bgColor}>
          {/* Header */}
          <Box
            as="header"
            bg={useColorModeValue('blue.500', 'blue.600')}
            color="white"
            py={4}
            px={6}
            boxShadow="md"
          >
            <Flex align="center" justify="space-between">
              <HStack spacing={4}>
                <FaHeartbeat size={24} />
                <Heading size="lg">Medora AI</Heading>
                <Badge colorScheme={connectionStatus.isConnected ? 'green' : 'red'} variant="solid">
                  {connectionStatus.isConnected ? 'Connected' : 'Disconnected'}
                </Badge>
                {process.env.NODE_ENV === 'development' && (
                  <Badge colorScheme="orange" variant="solid">
                    DEV MODE
                  </Badge>
                )}
              </HStack>
            </Flex>
          </Box>

          <Container maxW="container.xl" py={4}>
            <ErrorBoundary>
              <Grid templateColumns="repeat(12, 1fr)" gap={6}>
                {/* Main Chat Area */}
                <GridItem colSpan={{ base: 12, lg: 8 }}>
                  <ErrorBoundary>
                    <Card>
                      <CardHeader>
                        <Flex justify="space-between" align="center">
                          <Heading size="md">Medora AI Healthcare Assistant</Heading>
                          <HStack spacing={2}>
                            <Tooltip label="Connection Status">
                              <Badge colorScheme={connectionStatus.isConnected ? 'green' : 'orange'}>
                                {connectionStatus.isConnected ? 'Online' : 'Offline'}
                              </Badge>
                            </Tooltip>
                            {!isAuthenticated && (
                              <Button size="sm" onClick={onLoginOpen}>
                                Login
                              </Button>
                            )}
                          </HStack>
                        </Flex>
                      </CardHeader>
                      <CardBody>
                        <VStack spacing={4} align="stretch">
                          {/* Language Selector */}
                          <HStack spacing={2} wrap="wrap">
                            {languages.map((lang) => (
                              <Button
                                key={lang.code}
                                size="sm"
                                variant={selectedLanguage === lang.code ? 'solid' : 'outline'}
                                onClick={() => setSelectedLanguage(lang.code)}
                              >
                                {lang.native}
                              </Button>
                            ))}
                          </HStack>

                          {/* Messages */}
                          <Box
                            h="400px"
                            overflowY="auto"
                            border="1px"
                            borderColor={borderColor}
                            borderRadius="md"
                            p={4}
                            bg={useColorModeValue('gray.50', 'gray.900')}
                          >
                            <VStack spacing={3} align="stretch">
                              {messages.map((message) => (
                                <MessageBubble key={message.id} message={message} />
                              ))}
                              {isStreaming && streamingMessage && (
                                <Box
                                  bg="blue.50"
                                  p={3}
                                  borderRadius="md"
                                  borderLeft="4px solid"
                                  borderColor="blue.500"
                                >
                                  <Text color="blue.800">{streamingMessage}</Text>
                                  <Spinner size="sm" color="blue.500" ml={2} />
                                </Box>
                              )}
                              <div ref={messagesEndRef} />
                            </VStack>
                          </Box>

                          {/* Input Area */}
                          <HStack spacing={2}>
                            <IconButton
                              aria-label="Voice input"
                              icon={isListening ? <FaMicrophoneSlash /> : <FaMicrophone />}
                              onClick={handleVoiceInput}
                              colorScheme={isListening ? 'red' : 'blue'}
                              isLoading={isListening}
                            />
                            <Input
                              placeholder="Type your message..."
                              value={inputMessage}
                              onChange={(e) => setInputMessage(e.target.value)}
                              onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                              disabled={isLoading}
                            />
                            <IconButton
                              aria-label="Send message"
                              icon={<FaPaperPlane />}
                              onClick={handleSendMessage}
                              colorScheme="blue"
                              isLoading={isLoading}
                              disabled={!inputMessage.trim()}
                            />
                            <IconButton
                              aria-label="Upload file"
                              icon={<FaFileUpload />}
                              onClick={() => fileInputRef.current?.click()}
                              colorScheme="green"
                            />
                            <input
                              ref={fileInputRef}
                              type="file"
                              accept="image/*"
                              onChange={handleFileUpload}
                              style={{ display: 'none' }}
                            />
                          </HStack>
                        </VStack>
                      </CardBody>
                    </Card>
                  </ErrorBoundary>
                </GridItem>

                {/* Sidebar */}
                <GridItem colSpan={{ base: 12, lg: 4 }}>
                  <ErrorBoundary>
                    <VStack spacing={4} align="stretch">
                      {/* User Profile */}
                      {isAuthenticated && user && (
                        <Card>
                          <CardBody>
                            <HStack spacing={3}>
                              <Avatar name={user.fullName} />
                              <VStack align="start" spacing={1}>
                                <Text fontWeight="bold">{user.fullName}</Text>
                                <Text fontSize="sm" color="gray.600">{user.email}</Text>
                                <Badge colorScheme="blue">{user.role}</Badge>
                              </VStack>
                            </HStack>
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={handleLogout}
                              leftIcon={<FaSignOutAlt />}
                              mt={3}
                              w="full"
                            >
                              Logout
                            </Button>
                          </CardBody>
                        </Card>
                      )}

                      {/* Settings */}
                      <Card>
                        <CardHeader>
                          <Heading size="sm">Settings</Heading>
                        </CardHeader>
                        <CardBody>
                          <VStack spacing={3} align="stretch">
                            <HStack justify="space-between">
                              <Text fontSize="sm">Text-to-Speech</Text>
                              <IconButton
                                aria-label="Toggle text to speech"
                                icon={isTextToSpeechEnabled ? <FaVolumeUp /> : <FaVolumeMute />}
                                size="sm"
                                variant="ghost"
                                onClick={() => setIsTextToSpeechEnabled(!isTextToSpeechEnabled)}
                              />
                            </HStack>
                            <HStack justify="space-between">
                              <Text fontSize="sm">Reconnect</Text>
                              <IconButton
                                aria-label="Reconnect"
                                icon={<FaSync />}
                                size="sm"
                                variant="ghost"
                                onClick={handleReconnect}
                                isLoading={!connectionStatus.isConnected}
                              />
                            </HStack>
                          </VStack>
                        </CardBody>
                      </Card>

                      {/* Health Dashboard */}
                      <HealthDashboard />
                    </VStack>
                  </ErrorBoundary>
                </GridItem>
              </Grid>

              {/* Tabs for different features */}
              <Box mt={6}>
                <ErrorBoundary>
                  <Tabs index={activeTab} onChange={setActiveTab} variant="enclosed">
                    <TabList>
                      <Tab>AI Chat</Tab>
                      <Tab>Medical Reports</Tab>
                      <Tab>Voice Symptoms</Tab>
                      <Tab>Doctor Contact</Tab>
                      <Tab>Nutrition</Tab>
                      <Tab>Subscription</Tab>
                    </TabList>

                    <TabPanels>
                      <TabPanel>
                        <Text>AI Chat is active in the main area above.</Text>
                      </TabPanel>
                      <TabPanel>
                        <MedicalReportUpload onReportAnalyzed={handleReportAnalyzed} />
                      </TabPanel>
                      <TabPanel>
                        <VoiceSymptomAnalysis onSymptomAnalyzed={handleSymptomAnalyzed} />
                      </TabPanel>
                      <TabPanel>
                        <DoctorContact onConsultationRequested={handleConsultationRequested} />
                      </TabPanel>
                      <TabPanel>
                        <Box>
                          <Heading size="md" mb={4}>Nutrition Feedback</Heading>
                          <Text>Nutrition analysis and meal planning features will be available here.</Text>
                        </Box>
                      </TabPanel>
                      <TabPanel>
                        <Box>
                          <Heading size="md" mb={4}>Subscription Management</Heading>
                          <Text>Subscription plans and billing features will be available here.</Text>
                        </Box>
                      </TabPanel>
                    </TabPanels>
                  </Tabs>
                </ErrorBoundary>
              </Box>
            </ErrorBoundary>
          </Container>

          {/* Modals */}
          <LoginModal
            isOpen={isLoginOpen}
            onClose={onLoginClose}
            onLogin={handleLogin}
          />

          <SettingsModal
            isOpen={isSettingsOpen}
            onClose={onSettingsClose}
            isTextToSpeechEnabled={isTextToSpeechEnabled}
            onTextToSpeechToggle={setIsTextToSpeechEnabled}
            selectedLanguage={selectedLanguage}
            onLanguageChange={setSelectedLanguage}
            languages={languages}
          />
        </Box>
      </ErrorBoundary>
    </ChakraProvider>
  );
};

// Message Bubble Component
const MessageBubble: React.FC<{ message: ChatMessage }> = ({ message }) => {
  return (
    <Flex justify={message.isUser ? 'flex-end' : 'flex-start'}>
      <Box
        maxW="70%"
        bg={message.isUser ? 'blue.500' : 'white'}
        color={message.isUser ? 'white' : 'black'}
        px={4}
        py={3}
        borderRadius="lg"
        boxShadow="sm"
        border={!message.isUser ? '1px solid' : 'none'}
        borderColor={!message.isUser ? 'gray.200' : undefined}
      >
        <Text fontSize="sm">{message.text}</Text>
        {message.timestamp && (
          <Text fontSize="xs" opacity={0.7} mt={1}>
            {message.timestamp.toLocaleTimeString()}
          </Text>
        )}
        {message.confidence && (
          <Badge size="sm" colorScheme="green" mt={1}>
            Confidence: {Math.round(message.confidence * 100)}%
          </Badge>
        )}
      </Box>
    </Flex>
  );
};

// Health Dashboard Component
const HealthDashboard: React.FC = () => {
  return (
    <Grid templateColumns="repeat(auto-fit, minmax(300px, 1fr))" gap={6}>
      <Card>
        <CardHeader>
          <Heading size="md">Symptom Analysis</Heading>
        </CardHeader>
        <CardBody>
          <VStack spacing={4}>
            <Text>Analyze your symptoms with AI assistance</Text>
            <Button colorScheme="blue" w="full">
              Start Symptom Check
            </Button>
          </VStack>
        </CardBody>
      </Card>
      
      <Card>
        <CardHeader>
          <Heading size="md">Medical Reports</Heading>
        </CardHeader>
        <CardBody>
          <VStack spacing={4}>
            <Text>View and analyze your medical reports</Text>
            <Button colorScheme="green" w="full">
              Upload Report
            </Button>
          </VStack>
        </CardBody>
      </Card>
      
      <Card>
        <CardHeader>
          <Heading size="md">Nutrition Guide</Heading>
        </CardHeader>
        <CardBody>
          <VStack spacing={4}>
            <Text>Get personalized nutrition advice</Text>
            <Button colorScheme="purple" w="full">
              Get Recommendations
            </Button>
          </VStack>
        </CardBody>
      </Card>
      
      <Card>
        <CardHeader>
          <Heading size="md">Emergency Contacts</Heading>
        </CardHeader>
        <CardBody>
          <VStack spacing={4}>
            <Text>Quick access to emergency services</Text>
            <Button colorScheme="red" w="full">
              Emergency
            </Button>
          </VStack>
        </CardBody>
      </Card>
    </Grid>
  );
};

// Login Modal Component
const LoginModal: React.FC<{
  isOpen: boolean;
  onClose: () => void;
  onLogin: (email: string, password: string) => void;
}> = ({ isOpen, onClose, onLogin }) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onLogin(email, password);
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} isCentered>
      <ModalOverlay />
      <ModalContent>
        <ModalHeader>Login to Medora AI</ModalHeader>
        <ModalCloseButton />
        <ModalBody pb={6}>
          <form onSubmit={handleSubmit}>
            <VStack spacing={4}>
              <Input
                type="email"
                placeholder="Email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
              <Input
                type="password"
                placeholder="Password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
              <Button type="submit" colorScheme="blue" w="full">
                Login
              </Button>
            </VStack>
          </form>
        </ModalBody>
      </ModalContent>
    </Modal>
  );
};

// Settings Modal Component
const SettingsModal: React.FC<{
  isOpen: boolean;
  onClose: () => void;
  isTextToSpeechEnabled: boolean;
  onTextToSpeechToggle: (enabled: boolean) => void;
  selectedLanguage: string;
  onLanguageChange: (language: string) => void;
  languages: Array<{ code: string; name: string; native: string }>;
}> = ({
  isOpen,
  onClose,
  isTextToSpeechEnabled,
  onTextToSpeechToggle,
  selectedLanguage,
  onLanguageChange,
  languages,
}) => {
  return (
    <Modal isOpen={isOpen} onClose={onClose} isCentered>
      <ModalOverlay />
      <ModalContent>
        <ModalHeader>Settings</ModalHeader>
        <ModalCloseButton />
        <ModalBody pb={6}>
          <VStack spacing={6}>
            <Box w="full">
              <Text fontWeight="bold" mb={2}>Language</Text>
              <Select
                value={selectedLanguage}
                onChange={(e) => onLanguageChange(e.target.value)}
              >
                {languages.map(lang => (
                  <option key={lang.code} value={lang.code}>
                    {lang.native} ({lang.name})
                  </option>
                ))}
              </Select>
            </Box>
            
            <Box w="full">
              <Text fontWeight="bold" mb={2}>Voice Settings</Text>
              <HStack justify="space-between">
                <Text>Text-to-Speech</Text>
                <Button
                  size="sm"
                  colorScheme={isTextToSpeechEnabled ? 'green' : 'gray'}
                  onClick={() => onTextToSpeechToggle(!isTextToSpeechEnabled)}
                >
                  {isTextToSpeechEnabled ? 'Enabled' : 'Disabled'}
                </Button>
              </HStack>
            </Box>
          </VStack>
        </ModalBody>
      </ModalContent>
    </Modal>
  );
};

export default App; 
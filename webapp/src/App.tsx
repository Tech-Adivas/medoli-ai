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
} from 'react-icons/fa';
import { theme } from './theme';
import { ChatMessage, User, MedicalAnalysis, SymptomAnalysis } from './types';
import { AIService } from './services/aiService';
import { VoiceService } from './services/voiceService';
import { FileService } from './services/fileService';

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
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const toast = useToast();
  
  const { isOpen: isLoginOpen, onOpen: onLoginOpen, onClose: onLoginClose } = useDisclosure();
  const { isOpen: isSettingsOpen, onOpen: onSettingsOpen, onClose: onSettingsClose } = useDisclosure();
  
  const aiService = new AIService();
  const voiceService = new VoiceService();
  const fileService = new FileService();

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

  useEffect(() => {
    // Check authentication status
    checkAuthStatus();
    
    // Add welcome message
    if (messages.length === 0) {
      addWelcomeMessage();
    }
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const checkAuthStatus = async () => {
    const token = localStorage.getItem('authToken');
    if (token) {
      try {
        const userData = await aiService.getUserProfile(token);
        setUser(userData);
        setIsAuthenticated(true);
      } catch (error) {
        localStorage.removeItem('authToken');
        setIsAuthenticated(false);
      }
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
    if (!inputMessage.trim()) return;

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
        text: response.response,
        isUser: false,
        timestamp: new Date(),
        language: selectedLanguage,
        confidence: response.confidence,
        intent: response.intent,
      };

      setMessages(prev => [...prev, aiMessage]);

      // Text-to-speech if enabled
      if (isTextToSpeechEnabled) {
        voiceService.speak(response.response, selectedLanguage);
      }
    } catch (error) {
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
    if (isListening) {
      setIsListening(false);
      voiceService.stopListening();
    } else {
      setIsListening(true);
      try {
        const text = await voiceService.startListening(selectedLanguage);
        if (text) {
          setInputMessage(text);
          // Auto-send voice message
          setTimeout(() => {
            setInputMessage(text);
            handleSendMessage();
          }, 100);
        }
      } catch (error) {
        toast({
          title: 'Voice Recognition Error',
          description: 'Failed to recognize speech. Please try again.',
          status: 'error',
          duration: 3000,
          isClosable: true,
        });
      } finally {
        setIsListening(false);
      }
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      setIsLoading(true);
      const analysis = await fileService.analyzeMedicalImage(file);
      
      const aiMessage: ChatMessage = {
        id: Date.now().toString(),
        text: `Medical Image Analysis:\n${analysis.ai_explanation}`,
        isUser: false,
        timestamp: new Date(),
        language: selectedLanguage,
        medicalAnalysis: analysis,
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      toast({
        title: 'Analysis Error',
        description: 'Failed to analyze medical image. Please try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleLogin = async (email: string, password: string) => {
    try {
      const response = await aiService.login(email, password);
      localStorage.setItem('authToken', response.access_token);
      setUser(response.user);
      setIsAuthenticated(true);
      onLoginClose();
      toast({
        title: 'Success',
        description: 'Logged in successfully!',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Login Error',
        description: 'Invalid credentials. Please try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('authToken');
    setUser(null);
    setIsAuthenticated(false);
    toast({
      title: 'Logged Out',
      description: 'You have been logged out successfully.',
      status: 'info',
      duration: 3000,
      isClosable: true,
    });
  };

  if (!isAuthenticated) {
    return (
      <ChakraProvider theme={theme}>
        <LoginModal isOpen={true} onClose={() => {}} onLogin={handleLogin} />
      </ChakraProvider>
    );
  }

  return (
    <ChakraProvider theme={theme}>
      <Box minH="100vh" bg="gray.50">
        {/* Header */}
        <Box bg="white" boxShadow="sm" borderBottom="1px" borderColor="gray.200">
          <Container maxW="container.xl">
            <Flex justify="space-between" align="center" py={4}>
              <HStack spacing={4}>
                <Avatar name="Medora AI" bg="blue.500" />
                <VStack align="start" spacing={0}>
                  <Heading size="md" color="blue.600">Medora AI</Heading>
                  <Text fontSize="sm" color="gray.600">Healthcare Assistant</Text>
                </VStack>
              </HStack>
              
              <HStack spacing={4}>
                <Select
                  value={selectedLanguage}
                  onChange={(e) => setSelectedLanguage(e.target.value)}
                  size="sm"
                  w="auto"
                  minW="120px"
                >
                  {languages.map(lang => (
                    <option key={lang.code} value={lang.code}>
                      {lang.native}
                    </option>
                  ))}
                </Select>
                
                <IconButton
                  aria-label="Text to Speech"
                  icon={isTextToSpeechEnabled ? <FaVolumeUp /> : <FaVolumeMute />}
                  onClick={() => setIsTextToSpeechEnabled(!isTextToSpeechEnabled)}
                  size="sm"
                  variant="ghost"
                />
                
                <IconButton
                  aria-label="Settings"
                  icon={<FaCog />}
                  onClick={onSettingsOpen}
                  size="sm"
                  variant="ghost"
                />
                
                <IconButton
                  aria-label="Logout"
                  icon={<FaSignOutAlt />}
                  onClick={handleLogout}
                  size="sm"
                  variant="ghost"
                  colorScheme="red"
                />
              </HStack>
            </Flex>
          </Container>
        </Box>

        {/* Main Content */}
        <Container maxW="container.xl" py={6}>
          <Tabs index={activeTab} onChange={setActiveTab}>
            <TabList>
              <Tab>
                <HStack spacing={2}>
                  <FaMicrophone />
                  <Text>Chat</Text>
                </HStack>
              </Tab>
              <Tab>
                <HStack spacing={2}>
                  <FaHeart />
                  <Text>Health</Text>
                </HStack>
              </Tab>
              <Tab>
                <HStack spacing={2}>
                  <FaCamera />
                  <Text>Camera</Text>
                </HStack>
              </Tab>
              <Tab>
                <HStack spacing={2}>
                  <FaUser />
                  <Text>Profile</Text>
                </HStack>
              </Tab>
            </TabList>

            <TabPanels>
              {/* Chat Tab */}
              <TabPanel>
                <Grid templateColumns="1fr 300px" gap={6}>
                  <GridItem>
                    <Card>
                      <CardBody p={0}>
                        {/* Messages */}
                        <Box h="500px" overflowY="auto" p={4}>
                          <VStack spacing={4} align="stretch">
                            {messages.map((message) => (
                              <MessageBubble key={message.id} message={message} />
                            ))}
                            {isLoading && (
                              <Flex justify="center">
                                <Spinner size="md" color="blue.500" />
                              </Flex>
                            )}
                            <div ref={messagesEndRef} />
                          </VStack>
                        </Box>
                        
                        <Divider />
                        
                        {/* Input Area */}
                        <Box p={4}>
                          <HStack spacing={3}>
                            <IconButton
                              aria-label="Voice Input"
                              icon={isListening ? <FaMicrophoneSlash /> : <FaMicrophone />}
                              onClick={handleVoiceInput}
                              colorScheme={isListening ? 'red' : 'blue'}
                              variant={isListening ? 'solid' : 'outline'}
                            />
                            
                            <Input
                              value={inputMessage}
                              onChange={(e) => setInputMessage(e.target.value)}
                              placeholder="Type your message..."
                              onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                              disabled={isLoading}
                            />
                            
                            <IconButton
                              aria-label="Send"
                              icon={<FaPaperPlane />}
                              onClick={handleSendMessage}
                              colorScheme="blue"
                              disabled={!inputMessage.trim() || isLoading}
                            />
                          </HStack>
                        </Box>
                      </CardBody>
                    </Card>
                  </GridItem>
                  
                  {/* Quick Actions Sidebar */}
                  <GridItem>
                    <VStack spacing={4} align="stretch">
                      <Card>
                        <CardHeader>
                          <Heading size="md">Quick Actions</Heading>
                        </CardHeader>
                        <CardBody>
                          <VStack spacing={3}>
                            <Button
                              leftIcon={<FaCamera />}
                              onClick={() => fileInputRef.current?.click()}
                              colorScheme="blue"
                              variant="outline"
                              w="full"
                            >
                              Analyze Medical Image
                            </Button>
                            
                            <Button
                              leftIcon={<FaHeart />}
                              colorScheme="green"
                              variant="outline"
                              w="full"
                            >
                              Symptom Checker
                            </Button>
                            
                            <Button
                              leftIcon={<FaImage />}
                              colorScheme="purple"
                              variant="outline"
                              w="full"
                            >
                              Nutrition Guide
                            </Button>
                          </VStack>
                        </CardBody>
                      </Card>
                      
                      <Card>
                        <CardHeader>
                          <Heading size="md">Recent Conversations</Heading>
                        </CardHeader>
                        <CardBody>
                          <Text fontSize="sm" color="gray.600">
                            No recent conversations
                          </Text>
                        </CardBody>
                      </Card>
                    </VStack>
                  </GridItem>
                </Grid>
              </TabPanel>

              {/* Health Tab */}
              <TabPanel>
                <HealthDashboard />
              </TabPanel>

              {/* Camera Tab */}
              <TabPanel>
                <CameraInterface onFileUpload={handleFileUpload} />
              </TabPanel>

              {/* Profile Tab */}
              <TabPanel>
                <ProfileInterface user={user} />
              </TabPanel>
            </TabPanels>
          </Tabs>
        </Container>

        {/* Hidden file input */}
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          onChange={handleFileUpload}
          style={{ display: 'none' }}
        />

        {/* Settings Modal */}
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

// Camera Interface Component
const CameraInterface: React.FC<{ onFileUpload: (event: React.ChangeEvent<HTMLInputElement>) => void }> = ({ onFileUpload }) => {
  return (
    <VStack spacing={6} align="center">
      <Card w="full" maxW="600px">
        <CardHeader textAlign="center">
          <Heading size="lg">Medical Image Analysis</Heading>
        </CardHeader>
        <CardBody>
          <VStack spacing={6}>
            <Box
              w="full"
              h="300px"
              bg="gray.100"
              borderRadius="lg"
              display="flex"
              alignItems="center"
              justifyContent="center"
              border="2px dashed"
              borderColor="gray.300"
            >
              <VStack spacing={4}>
                <FaCamera size={48} color="gray" />
                <Text color="gray.600">Upload medical image for AI analysis</Text>
              </VStack>
            </Box>
            
            <HStack spacing={4}>
              <Button
                leftIcon={<FaCamera />}
                onClick={() => document.getElementById('camera-input')?.click()}
                colorScheme="blue"
                size="lg"
              >
                Capture Image
              </Button>
              
              <Button
                leftIcon={<FaImage />}
                onClick={() => document.getElementById('gallery-input')?.click()}
                colorScheme="green"
                size="lg"
              >
                Select from Gallery
              </Button>
            </HStack>
            
            <input
              id="camera-input"
              type="file"
              accept="image/*"
              capture="environment"
              onChange={onFileUpload}
              style={{ display: 'none' }}
            />
            
            <input
              id="gallery-input"
              type="file"
              accept="image/*"
              onChange={onFileUpload}
              style={{ display: 'none' }}
            />
          </VStack>
        </CardBody>
      </Card>
    </VStack>
  );
};

// Profile Interface Component
const ProfileInterface: React.FC<{ user: User | null }> = ({ user }) => {
  return (
    <VStack spacing={6} align="stretch">
      <Card>
        <CardBody>
          <HStack spacing={6}>
            <Avatar size="xl" name={user?.name} src={user?.avatar} />
            <VStack align="start" spacing={2}>
              <Heading size="lg">{user?.name || 'User'}</Heading>
              <Text color="gray.600">{user?.email}</Text>
              <Badge colorScheme="blue">{user?.role || 'Patient'}</Badge>
            </VStack>
          </HStack>
        </CardBody>
      </Card>
      
      <Grid templateColumns="repeat(auto-fit, minmax(300px, 1fr))" gap={6}>
        <Card>
          <CardHeader>
            <Heading size="md">Personal Information</Heading>
          </CardHeader>
          <CardBody>
            <VStack spacing={4}>
              <Text>Update your profile details</Text>
              <Button colorScheme="blue" w="full">
                Edit Profile
              </Button>
            </VStack>
          </CardBody>
        </Card>
        
        <Card>
          <CardHeader>
            <Heading size="md">Medical History</Heading>
          </CardHeader>
          <CardBody>
            <VStack spacing={4}>
              <Text>View your medical records</Text>
              <Button colorScheme="green" w="full">
                View History
              </Button>
            </VStack>
          </CardBody>
        </Card>
        
        <Card>
          <CardHeader>
            <Heading size="md">Privacy Settings</Heading>
          </CardHeader>
          <CardBody>
            <VStack spacing={4}>
              <Text>Manage your privacy preferences</Text>
              <Button colorScheme="purple" w="full">
                Privacy Settings
              </Button>
            </VStack>
          </CardBody>
        </Card>
        
        <Card>
          <CardHeader>
            <Heading size="md">Help & Support</Heading>
          </CardHeader>
          <CardBody>
            <VStack spacing={4}>
              <Text>Get help and contact support</Text>
              <Button colorScheme="orange" w="full">
                Contact Support
              </Button>
            </VStack>
          </CardBody>
        </Card>
      </Grid>
    </VStack>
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
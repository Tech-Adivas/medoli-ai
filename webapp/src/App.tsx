import React, { useState } from 'react';
import { 
  ChakraProvider, 
  Box, 
  VStack, 
  HStack,
  Text,
  Button,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  theme,
  Heading,
  Container,
  Icon,
  Flex,
  Badge,
  Grid,
  Card,
  CardHeader,
  CardBody,
  Avatar,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalCloseButton,
  ModalBody,
  Input,
  Select
} from '@chakra-ui/react';
import { BrowserRouter as Router } from 'react-router-dom';
import { FaRobot, FaHeartbeat, FaCamera, FaUser, FaRocket, FaImage } from 'react-icons/fa';
import InnovativeFeatures from './components/InnovativeFeatures';

interface ChatMessage {
  id: string;
  text: string;
  isUser: boolean;
  timestamp?: Date;
  confidence?: number;
}

interface User {
  id: string;
  name: string;
  email: string;
  avatar?: string;
  role?: string;
}

// Chat Interface Component
const ChatInterface: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSendMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      text: inputMessage,
      isUser: true,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    setTimeout(() => {
      const aiResponse: ChatMessage = {
        id: (Date.now() + 1).toString(),
        text: "I'm here to help with your healthcare needs. How can I assist you today?",
        isUser: false,
        timestamp: new Date(),
        confidence: 0.95
      };
      setMessages(prev => [...prev, aiResponse]);
      setIsLoading(false);
    }, 1000);
  };

  return (
    <VStack spacing={4} h="600px">
      <Box flex={1} w="full" overflowY="auto" border="1px" borderColor="gray.200" borderRadius="lg" p={4}>
        <VStack spacing={3} align="stretch">
          {messages.map(message => (
            <MessageBubble key={message.id} message={message} />
          ))}
          {isLoading && (
            <Flex justify="flex-start">
              <Box bg="gray.100" px={4} py={3} borderRadius="lg">
                <Text fontSize="sm">AI is typing...</Text>
              </Box>
            </Flex>
          )}
        </VStack>
      </Box>
      <HStack w="full">
        <Input
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          placeholder="Type your health question..."
          onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
        />
        <Button onClick={handleSendMessage} colorScheme="blue" isLoading={isLoading}>
          Send
        </Button>
      </HStack>
    </VStack>
  );
};

// Medical Analysis Component
const MedicalAnalysis: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [analysisResult, setAnalysisResult] = useState<string | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setAnalysisResult(null);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;
    
    setIsAnalyzing(true);
    setTimeout(() => {
      setAnalysisResult("Analysis complete: The medical image shows normal findings. No immediate concerns detected. Confidence: 92%");
      setIsAnalyzing(false);
    }, 2000);
  };

  return (
    <VStack spacing={6}>
      <CameraInterface onFileUpload={handleFileUpload} />
      
      {selectedFile && (
        <Card w="full" maxW="600px">
          <CardBody>
            <VStack spacing={4}>
              <Text fontWeight="bold">Selected: {selectedFile.name}</Text>
              <Button 
                onClick={handleAnalyze} 
                colorScheme="green" 
                isLoading={isAnalyzing}
                loadingText="Analyzing..."
              >
                Analyze Image
              </Button>
            </VStack>
          </CardBody>
        </Card>
      )}

      {analysisResult && (
        <Card w="full" maxW="600px">
          <CardHeader>
            <Heading size="md">Analysis Result</Heading>
          </CardHeader>
          <CardBody>
            <Text>{analysisResult}</Text>
          </CardBody>
        </Card>
      )}
    </VStack>
  );
};

// User Profile Component
const UserProfile: React.FC = () => {
  const [user] = useState<User>({
    id: '1',
    name: 'John Doe',
    email: 'john.doe@example.com',
    role: 'Patient'
  });

  return <ProfileInterface user={user} />;
};

function App() {
  const [selectedTab, setSelectedTab] = useState(0);

  return (
    <ChakraProvider theme={theme}>
      <Router>
        <Box minH="100vh" bg="gray.50">
          <Box bg="white" shadow="sm" borderBottom="1px" borderColor="gray.200">
            <Container maxW="container.xl" py={4}>
              <HStack justify="space-between">
                <HStack spacing={3}>
                  <Icon as={FaHeartbeat} color="green.500" boxSize={8} />
                  <VStack align="start" spacing={0}>
                    <Heading size="lg" color="green.600">Medora AI</Heading>
                    <Text fontSize="sm" color="gray.600">Healthcare for Rural India</Text>
                  </VStack>
                </HStack>
                <HStack spacing={4}>
                  <Text fontSize="sm" color="gray.600">🇮🇳 Serving Rural Communities</Text>
                </HStack>
              </HStack>
            </Container>
          </Box>

          <Container maxW="container.xl" py={6}>
            <Tabs index={selectedTab} onChange={setSelectedTab} variant="enclosed" colorScheme="green">
              <TabList>
                <Tab>
                  <Icon as={FaRobot} mr={2} />
                  AI Assistant
                </Tab>
                <Tab>
                  <Icon as={FaHeartbeat} mr={2} />
                  Health Dashboard
                </Tab>
                <Tab>
                  <Icon as={FaCamera} mr={2} />
                  Medical Analysis
                </Tab>
                <Tab>
                  <Icon as={FaUser} mr={2} />
                  Profile
                </Tab>
                <Tab>
                  <Icon as={FaRocket} mr={2} />
                  Innovative Features
                </Tab>
              </TabList>

              <TabPanels>
                <TabPanel>
                  <ChatInterface />
                </TabPanel>
                <TabPanel>
                  <HealthDashboard />
                </TabPanel>
                <TabPanel>
                  <MedicalAnalysis />
                </TabPanel>
                <TabPanel>
                  <UserProfile />
                </TabPanel>
                <TabPanel>
                  <InnovativeFeatures />
                </TabPanel>
              </TabPanels>
            </Tabs>
          </Container>
        </Box>
      </Router>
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
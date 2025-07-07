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
  Icon
} from '@chakra-ui/react';
import { BrowserRouter as Router } from 'react-router-dom';
import { FaRobot, FaHeartbeat, FaCamera, FaUser, FaRocket } from 'react-icons/fa';
import InnovativeFeatures from './components/InnovativeFeatures';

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
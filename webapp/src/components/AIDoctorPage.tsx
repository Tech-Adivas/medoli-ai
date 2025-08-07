import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  Container,
  VStack,
  HStack,
  Text,
  Input,
  Button,
  Card,
  CardBody,
  Icon,
  Badge,
  Spinner,
  useColorModeValue,
  useToast,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
} from '@chakra-ui/react';
import { FaPaperPlane, FaMicrophone, FaRobot, FaUser, FaGlobe, FaBrain, FaArrowLeft, FaFlask, FaStethoscope, FaImage } from 'react-icons/fa';
import { VoiceService, VoiceRecognitionResult } from '../services/voiceService';
import { AIService } from '../services/aiService';
import MedGemmaAnalysis from './MedGemmaAnalysis';
import ModelProviderStatus from './ModelProviderStatus';
import { AIVoiceDoctor } from './ProfessionalVoiceConsultation';
import './AIDoctorPage.css';

interface AIDoctorPageProps {
  onBack: () => void;
}

// Mock user for the AI Voice Doctor
const MOCK_USER = {
  id: 'demo-user-123',
  username: 'demo',
  email: 'demo@medoli.ai',
  fullName: 'Demo User',
  role: 'Patient',
  preferredLanguage: 'en',
  createdAt: new Date(),
};

export const AIDoctorPage: React.FC<AIDoctorPageProps> = ({ onBack }) => {
  const [messages, setMessages] = useState<Array<{ text: string; sender: 'user' | 'ai'; timestamp: Date }>>([
    {
      text: "Hello! I'm your AI Voice Doctor. I can help you with symptom analysis, medical consultations, and health-related questions through voice interaction. Click the microphone button to start your voice consultation, or type your symptoms below.",
      sender: 'ai',
      timestamp: new Date()
    }
  ]);
  const [inputText, setInputText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [selectedLanguage, setSelectedLanguage] = useState<string>('en-US');
  const [showLanguageSelector, setShowLanguageSelector] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [voiceText, setVoiceText] = useState('');
  const [autoDetectLanguage, setAutoDetectLanguage] = useState(true);
  const [activeTab, setActiveTab] = useState(0);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const toast = useToast();

  // Initialize services
  const voiceService = new VoiceService();
  const aiService = AIService.getInstance();

  // Debug: Log when component mounts and when activeTab changes
  useEffect(() => {
    console.log('AIDoctorPage mounted, activeTab:', activeTab);
  }, [activeTab]);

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

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputText.trim()) return;

    const userMessage = {
      text: inputText,
      sender: 'user' as const,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setIsLoading(true);

    try {
      // Use the AI service to get a real response
      const aiResponse = await aiService.sendMessage(inputText, selectedLanguage.split('-')[0]);
      
      const aiMessage = {
        text: aiResponse,
        sender: 'ai' as const,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('Error getting AI response:', error);
      
      // Fallback response if AI service fails
      const fallbackMessage = {
        text: "I apologize, but I'm experiencing technical difficulties right now. Please try again in a moment, or you can use the MedGemma AI tab for more specialized medical analysis.",
        sender: 'ai' as const,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, fallbackMessage]);
      
      toast({
        title: 'Connection Error',
        description: 'Unable to connect to AI service. Please try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleVoiceInput = async () => {
    if (!voiceService.isRecognitionSupported()) {
      toast({
        title: 'Voice Recognition Not Supported',
        description: 'Your browser does not support voice recognition.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    if (isListening) {
      voiceService.stopRecognition();
      setIsListening(false);
      return;
    }

    setIsListening(true);
    setVoiceText('');

    try {
      // Auto-detect language from voice
      let detectedLanguage = 'en-US';
      if (autoDetectLanguage) {
        try {
          detectedLanguage = await voiceService.detectLanguageFromVoice();
          setSelectedLanguage(detectedLanguage);
          console.log('Auto-detected language:', detectedLanguage);
        } catch (error) {
          console.warn('Language detection failed, using default:', error);
          detectedLanguage = selectedLanguage;
        }
      } else {
        detectedLanguage = selectedLanguage;
      }

      const result = await voiceService.startRecognition({
        language: detectedLanguage,
        continuous: false,
        interimResults: true,
        onResult: (interimResult: VoiceRecognitionResult) => {
          if (!interimResult.isFinal) {
            setVoiceText(interimResult.text);
          }
        },
        onError: (error: string) => {
          toast({
            title: 'Voice Recognition Error',
            description: error,
            status: 'error',
            duration: 5000,
            isClosable: true,
          });
        },
        onStart: () => {
    toast({
            title: 'Voice Recognition Started',
            description: `Listening in ${voiceService.getLanguageDisplayName(detectedLanguage)}...`,
      status: 'info',
            duration: 2000,
            isClosable: true,
          });
        },
        onEnd: () => {
          setIsListening(false);
        }
      });

      // Set the final result
      setInputText(result.text);
      setVoiceText('');
      
      // Auto-send the voice input
      if (result.text.trim()) {
        const userMessage = {
          text: result.text,
          sender: 'user' as const,
          timestamp: new Date()
        };

        setMessages(prev => [...prev, userMessage]);
        setIsLoading(true);

        try {
          // Use the AI service to get a real response
          const aiResponse = await aiService.sendMessage(result.text, detectedLanguage.split('-')[0]);
          
          const aiMessage = {
            text: aiResponse,
            sender: 'ai' as const,
            timestamp: new Date()
          };

          setMessages(prev => [...prev, aiMessage]);
        } catch (error) {
          console.error('Error getting AI response:', error);
          
          // Fallback response if AI service fails
          const fallbackMessage = {
            text: "I apologize, but I'm experiencing technical difficulties right now. Please try again in a moment, or you can use the MedGemma AI tab for more specialized medical analysis.",
            sender: 'ai' as const,
            timestamp: new Date()
          };

          setMessages(prev => [...prev, fallbackMessage]);
          
          toast({
            title: 'Connection Error',
            description: 'Unable to connect to AI service. Please try again.',
            status: 'error',
            duration: 3000,
            isClosable: true,
          });
        } finally {
          setIsLoading(false);
        }
      }
      
      toast({
        title: 'Voice Recognition Complete',
        description: `Recognized: "${result.text}"`,
        status: 'success',
      duration: 3000,
      isClosable: true,
    });

    } catch (error) {
      setIsListening(false);
      setVoiceText('');
      console.error('Voice recognition error:', error);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleMedGemmaAnalysis = (result: any) => {
    // Add MedGemma analysis result to chat
    const aiMessage = {
      text: `🔬 **MedGemma AI Analysis Complete**\n\n${result.analysis}\n\nConfidence: ${Math.round(result.confidence * 100)}%`,
      sender: 'ai' as const,
      timestamp: new Date()
    };
    
    setMessages(prev => [...prev, aiMessage]);
    
    toast({
      title: 'Analysis Complete',
      description: 'MedGemma AI has analyzed your input successfully!',
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  return (
    <Box minH="100vh" bg="linear(135deg, #667eea 0%, #764ba2 100%)" position="relative">
      {/* Subtle Background */}
      <Box
        position="absolute"
        top={0}
        left={0}
        right={0}
        bottom={0}
        bg="radial-gradient(circle at 20% 80%, rgba(59, 130, 246, 0.05) 0%, transparent 50%), radial-gradient(circle at 80% 20%, rgba(16, 185, 129, 0.05) 0%, transparent 50%)"
        zIndex={0}
      />

      {/* Compact Header */}
      <Box 
        bg="rgba(255, 255, 255, 0.95)" 
        backdropFilter="blur(20px)"
        borderBottom="1px solid" 
        borderColor="rgba(59, 130, 246, 0.1)" 
        px={6} 
        py={4}
        position="relative"
        zIndex={1}
        boxShadow="0 2px 10px rgba(0,0,0,0.05)"
      >
        <HStack justify="space-between" align="center" maxW="1200px" mx="auto">
          <HStack spacing={4}>
            <Button
              size="sm"
              variant="ghost"
              leftIcon={<FaArrowLeft />}
              onClick={onBack}
              color={primaryColor}
              _hover={{ bg: 'rgba(59, 130, 246, 0.08)' }}
              fontWeight="600"
              fontSize="sm"
            >
              Back
            </Button>
            <HStack spacing={3}>
              <Box
                w={10}
                h={10}
                bg="linear(135deg, #3B82F6 0%, #10B981 100%)"
                borderRadius="xl"
                display="flex"
                alignItems="center"
                justifyContent="center"
                boxShadow="0 4px 15px rgba(59, 130, 246, 0.25)"
              >
                <Icon as={FaRobot} color="white" boxSize={5} />
              </Box>
              <VStack spacing={0} align="start">
                <Text fontSize="lg" fontWeight="700" color={headingColor}>
                  Dr. AI Assistant
                </Text>
                <HStack spacing={2}>
                  <Badge 
                    colorScheme="blue" 
                    variant="solid" 
                    fontSize="xs" 
                    px={2} 
                    py={0.5} 
                    borderRadius="full" 
                    fontWeight="600"
                  >
                    🏆 Primary
                  </Badge>
                  <Badge 
                    colorScheme="green" 
                    variant="solid" 
                    fontSize="xs" 
                    px={2} 
                    py={0.5} 
                    borderRadius="full" 
                    fontWeight="600"
                  >
                    Medical AI
                  </Badge>
                </HStack>
              </VStack>
            </HStack>
          </HStack>
          
          <HStack spacing={4}>
            <ModelProviderStatus aiService={aiService} />
            <HStack spacing={2}>
              <Box 
                w={2} 
                h={2} 
                bg={successGreen} 
                borderRadius="full" 
                boxShadow="0 0 8px rgba(34, 197, 94, 0.5)"
                animation="pulse 2s infinite"
              />
              <Text fontSize="xs" color={successGreen} fontWeight="600">
                Active
              </Text>
            </HStack>
          </HStack>
        </HStack>
      </Box>

      {/* Main Content */}
      <Box maxW="1200px" mx="auto" px={6} py={6} position="relative" zIndex={1}>
        {/* Compact Tab Interface */}
        <Card 
          bg="rgba(255, 255, 255, 0.95)" 
          backdropFilter="blur(20px)"
          border="1px solid" 
          borderColor="rgba(59, 130, 246, 0.1)" 
          h="calc(100vh - 140px)"
          borderRadius="2xl"
          boxShadow="0 10px 40px rgba(0,0,0,0.1)"
          overflow="hidden"
        >
          <CardBody p={0}>
            <Tabs 
              index={activeTab} 
              onChange={setActiveTab}
              variant="enclosed"
              colorScheme="blue"
              h="full"
            >
              <TabList 
                bg="rgba(59, 130, 246, 0.02)" 
                borderBottom="1px solid" 
                borderColor="rgba(59, 130, 246, 0.1)"
                px={6}
                pt={4}
                pb={3}
              >
                <Tab 
                  _selected={{ 
                    bg: 'white', 
                    borderColor: primaryColor,
                    color: primaryColor,
                    fontWeight: '600',
                    boxShadow: '0 2px 8px rgba(59, 130, 246, 0.1)'
                  }}
                  _hover={{ bg: 'rgba(59, 130, 246, 0.05)' }}
                  borderRadius="lg"
                  mx={1}
                  px={4}
                  py={2}
                  fontSize="sm"
                  fontWeight="500"
                  transition="all 0.2s"
                >
                  <HStack spacing={2}>
                    <Icon as={FaMicrophone} boxSize={4} />
                    <Text>AI Voice Doctor</Text>
                  </HStack>
                </Tab>
                <Tab 
                  _selected={{ 
                    bg: 'white', 
                    borderColor: accentColor,
                    color: accentColor,
                    fontWeight: '600',
                    boxShadow: '0 2px 8px rgba(16, 185, 129, 0.1)'
                  }}
                  _hover={{ bg: 'rgba(16, 185, 129, 0.05)' }}
                  borderRadius="lg"
                  mx={1}
                  px={4}
                  py={2}
                  fontSize="sm"
                  fontWeight="500"
                  transition="all 0.2s"
                >
                  <HStack spacing={2}>
                    <Icon as={FaStethoscope} boxSize={4} />
                    <Text>Symptom Analysis</Text>
                  </HStack>
                </Tab>
                <Tab 
                  _selected={{ 
                    bg: 'white', 
                    borderColor: accentColor,
                    color: accentColor,
                    fontWeight: '600',
                    boxShadow: '0 2px 8px rgba(16, 185, 129, 0.1)'
                  }}
                  _hover={{ bg: 'rgba(16, 185, 129, 0.05)' }}
                  borderRadius="lg"
                  mx={1}
                  px={4}
                  py={2}
                  fontSize="sm"
                  fontWeight="500"
                  transition="all 0.2s"
                >
                  <HStack spacing={2}>
                    <Icon as={FaImage} boxSize={4} />
                    <Text>Image Analysis</Text>
                  </HStack>
                </Tab>
              </TabList>

              <TabPanels h="calc(100% - 70px)">
                {/* AI Voice Doctor Tab */}
                <TabPanel h="full" p={0} overflow="hidden">
                  <AIVoiceDoctor 
                    user={MOCK_USER}
                    onBack={onBack}
                    mode="consultation"
                    onEmergencyDetected={(symptoms, severity) => {
                      toast({
                        title: 'Emergency Detected',
                        description: `Severity: ${severity}. Symptoms: ${symptoms.join(', ')}`,
                        status: 'error',
                        duration: 5000,
                        isClosable: true,
                      });
                    }}
                    onConsultationComplete={(summary) => {
                      toast({
                        title: 'Consultation Complete',
                        description: 'Voice consultation has been completed successfully.',
                        status: 'success',
                        duration: 3000,
                        isClosable: true,
                      });
                    }}
                  />
                </TabPanel>

                {/* Symptom Analysis Tab */}
                <TabPanel h="full" p={4} overflow="visible" display="flex" flexDirection="column">
                  <Box 
                    flex="1" 
                    overflowY="auto" 
                    pb={4} 
                    className="custom-scrollbar"
                    minH="0"
                    maxH="calc(100vh - 260px)"
                    px={2}
                    position="relative"
                  >
                    <MedGemmaAnalysis 
                      onAnalysisComplete={handleMedGemmaAnalysis}
                      patientContext={{
                        userId: 'demo-user',
                        sessionId: Date.now().toString(),
                        timestamp: new Date().toISOString()
                      }}
                      defaultTab="symptoms"
                    />
                  </Box>
                </TabPanel>

                {/* Image Analysis Tab */}
                <TabPanel h="full" p={4} overflow="visible" display="flex" flexDirection="column">
                  <Box 
                    flex="1" 
                    overflowY="auto" 
                    pb={4} 
                    className="custom-scrollbar"
                    minH="0"
                    maxH="calc(100vh - 260px)"
                    px={2}
                    position="relative"
                  >
                    <MedGemmaAnalysis 
                      onAnalysisComplete={handleMedGemmaAnalysis}
                      patientContext={{
                        userId: 'demo-user',
                        sessionId: Date.now().toString(),
                        timestamp: new Date().toISOString()
                      }}
                      defaultTab="image"
                    />
                  </Box>
                </TabPanel>
              </TabPanels>
            </Tabs>
          </CardBody>
        </Card>
      </Box>
    </Box>
  );
}; 
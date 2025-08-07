import React, { useState, useEffect } from 'react';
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
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  useDisclosure,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Select,
  Spinner,
  Progress,
  useColorModeValue,
} from '@chakra-ui/react';
import {
  FaMicrophone,
  FaMicrophoneSlash,
  FaPlay,
  FaStop,
  FaVolumeUp,
  FaVolumeMute,
  FaCheck,
  FaExclamationTriangle,
  FaInfo,
  FaThermometerHalf,
  FaHeartbeat,
  FaLanguage,
  FaGlobe,
} from 'react-icons/fa';
import { SymptomAnalysis } from '../types';
import { VoiceService } from '../services/voiceService';

interface VoiceSymptomAnalysisProps {
  onSymptomAnalyzed: (analysis: SymptomAnalysis) => void;
}

const supportedLanguages = [
  { code: 'en', name: 'English', flag: '🇺🇸' },
  { code: 'hi', name: 'Hindi', flag: '🇮🇳' },
  { code: 'ta', name: 'Tamil', flag: '🇮🇳' },
  { code: 'te', name: 'Telugu', flag: '🇮🇳' },
  { code: 'bn', name: 'Bengali', flag: '🇮🇳' },
  { code: 'mr', name: 'Marathi', flag: '🇮🇳' },
  { code: 'gu', name: 'Gujarati', flag: '🇮🇳' },
  { code: 'kn', name: 'Kannada', flag: '🇮🇳' },
  { code: 'ml', name: 'Malayalam', flag: '🇮🇳' },
  { code: 'pa', name: 'Punjabi', flag: '🇮🇳' },
  { code: 'or', name: 'Odia', flag: '🇮🇳' },
  { code: 'as', name: 'Assamese', flag: '🇮🇳' },
];

export const VoiceSymptomAnalysis: React.FC<VoiceSymptomAnalysisProps> = ({ onSymptomAnalyzed }) => {
  const [selectedLanguage, setSelectedLanguage] = useState('auto');
  const [isListening, setIsListening] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [transcribedText, setTranscribedText] = useState('');
  const [detectedLanguage, setDetectedLanguage] = useState<string | null>(null);
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null);
  const [symptomAnalysis, setSymptomAnalysis] = useState<SymptomAnalysis | null>(null);
  const [recordingProgress, setRecordingProgress] = useState(0);
  
  const toast = useToast();
  const { isOpen: isAnalysisOpen, onOpen: onAnalysisOpen, onClose: onAnalysisClose } = useDisclosure();
  
  const voiceService = new VoiceService();

  useEffect(() => {
    return () => {
      voiceService.stopListening();
      voiceService.stopSpeaking();
    };
  }, []);

  const handleStartListening = async () => {
    try {
      setIsListening(true);
      setTranscribedText('');
      setDetectedLanguage(null);

      let text: string;
      if (selectedLanguage === 'auto') {
        // Auto-detect language
        text = await voiceService.startListeningWithAutoDetection();
        // Try to detect language from the audio
        if (audioBlob) {
          const detected = await voiceService.detectLanguage(audioBlob);
          setDetectedLanguage(detected);
        }
      } else {
        // Use selected language
        text = await voiceService.startListening(selectedLanguage);
        setDetectedLanguage(selectedLanguage);
      }

      setTranscribedText(text);
      await analyzeSymptoms(text, detectedLanguage || selectedLanguage);
    } catch (error) {
      toast({
        title: 'Voice Recognition Error',
        description: 'Failed to start voice recognition. Please check microphone permissions.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsListening(false);
    }
  };

  const handleStopListening = () => {
    voiceService.stopListening();
    setIsListening(false);
  };

  const handleRecordAudio = async () => {
    try {
      setIsListening(true);
      setTranscribedText('Recording audio for symptom analysis...');
      
      const blob = await voiceService.recordAudioForSymptoms(10000); // 10 seconds
      setAudioBlob(blob);
      
      // Detect language from audio
      const detected = await voiceService.detectLanguage(blob);
      setDetectedLanguage(detected);
      
      // Analyze symptoms from voice
      const analysis = await voiceService.analyzeSymptomsFromVoice(blob, detected);
      setSymptomAnalysis(analysis);
      onSymptomAnalyzed(analysis);
      
      toast({
        title: 'Analysis Complete',
        description: 'Symptoms have been analyzed from voice input.',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
      
      onAnalysisOpen();
    } catch (error) {
      toast({
        title: 'Analysis Failed',
        description: 'Failed to analyze symptoms from voice.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsListening(false);
    }
  };

  const analyzeSymptoms = async (text: string, language: string) => {
    setIsAnalyzing(true);
    try {
      // Send text to AI for symptom analysis
      const response = await fetch('/api/medical/analyze-symptoms', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          symptoms: text,
          language: language,
        }),
      });

      if (!response.ok) {
        throw new Error('Symptom analysis failed');
      }

      const analysis: SymptomAnalysis = await response.json();
      setSymptomAnalysis(analysis);
      onSymptomAnalyzed(analysis);
      
      toast({
        title: 'Analysis Complete',
        description: 'Symptoms have been analyzed successfully.',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
      
      onAnalysisOpen();
    } catch (error) {
      toast({
        title: 'Analysis Failed',
        description: 'Failed to analyze symptoms. Please try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsAnalyzing(false);
    }
  };

  const speakAnalysis = (text: string) => {
    const language = detectedLanguage || selectedLanguage;
    voiceService.speak(text, language);
    setIsPlaying(true);
    
    // Stop playing indicator after a delay
    setTimeout(() => setIsPlaying(false), 3000);
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'low': return 'green';
      case 'medium': return 'yellow';
      case 'high': return 'orange';
      case 'critical': return 'red';
      default: return 'gray';
    }
  };

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'low': return <FaInfo />;
      case 'medium': return <FaThermometerHalf />;
      case 'high': return <FaExclamationTriangle />;
      case 'critical': return <FaHeartbeat />;
      default: return <FaInfo />;
    }
  };

  return (
    <Box>
      {/* Language Selection */}
      <Card mb={4}>
        <CardHeader>
          <Heading size="md">Voice Symptom Analysis</Heading>
        </CardHeader>
        <CardBody>
          <VStack spacing={4}>
            <HStack w="full" justify="space-between">
              <Text fontWeight="medium">Select Language:</Text>
              <Select
                value={selectedLanguage}
                onChange={(e) => setSelectedLanguage(e.target.value)}
                w="200px"
              >
                <option value="auto">🌐 Auto Detect</option>
                {supportedLanguages.map((lang) => (
                  <option key={lang.code} value={lang.code}>
                    {lang.flag} {lang.name}
                  </option>
                ))}
              </Select>
            </HStack>

            {detectedLanguage && (
              <Alert status="info">
                <AlertIcon />
                <Text>Detected Language: {supportedLanguages.find(l => l.code === detectedLanguage)?.name}</Text>
              </Alert>
            )}
          </VStack>
        </CardBody>
      </Card>

      {/* Voice Recording */}
      <Card mb={4}>
        <CardHeader>
          <Heading size="md">Record Symptoms</Heading>
        </CardHeader>
        <CardBody>
          <VStack spacing={4}>
            <Text color="gray.600">
              Describe your symptoms clearly. You can speak in your preferred language.
            </Text>

            <HStack spacing={4}>
              <Button
                leftIcon={isListening ? <FaMicrophoneSlash /> : <FaMicrophone />}
                colorScheme={isListening ? 'red' : 'blue'}
                size="lg"
                onClick={isListening ? handleStopListening : handleStartListening}
                isLoading={isListening}
              >
                {isListening ? 'Stop Recording' : 'Start Recording'}
              </Button>

              <Button
                leftIcon={<FaPlay />}
                colorScheme="green"
                size="lg"
                onClick={handleRecordAudio}
                isLoading={isListening}
              >
                Record Audio
              </Button>
            </HStack>

            {isListening && (
              <Box w="full">
                <Text mb={2}>Recording in progress...</Text>
                <Progress value={recordingProgress} colorScheme="red" size="lg" />
                <Text mt={2} fontSize="sm" color="gray.600">
                  Speak clearly about your symptoms
                </Text>
              </Box>
            )}

            {transcribedText && (
              <Box w="full" p={4} bg="gray.50" borderRadius="md">
                <Text fontWeight="bold" mb={2}>Transcribed Text:</Text>
                <Text>{transcribedText}</Text>
              </Box>
            )}

            {isAnalyzing && (
              <HStack spacing={3}>
                <Spinner size="md" color="blue.500" />
                <Text>Analyzing symptoms...</Text>
              </HStack>
            )}
          </VStack>
        </CardBody>
      </Card>

      {/* Analysis Results Modal */}
      <Modal isOpen={isAnalysisOpen} onClose={onAnalysisClose} size="xl">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader>Symptom Analysis Results</ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={6}>
            {symptomAnalysis && (
              <VStack spacing={6} align="stretch">
                {/* Severity Alert */}
                <Alert status={symptomAnalysis.severity === 'critical' ? 'error' : 'warning'}>
                  <AlertIcon />
                  <Box>
                    <AlertTitle>
                      {symptomAnalysis.severity === 'critical' ? 'Critical Symptoms Detected' : 'Symptoms Analyzed'}
                    </AlertTitle>
                    <AlertDescription>
                      Severity Level: {symptomAnalysis.severity.toUpperCase()}
                    </AlertDescription>
                  </Box>
                </Alert>

                {/* Symptoms List */}
                <Box>
                  <Heading size="sm" mb={3}>Identified Symptoms</Heading>
                  <VStack spacing={2} align="stretch">
                    {symptomAnalysis.symptoms.map((symptom, index) => (
                      <HStack key={index} spacing={3}>
                        <FaCheck color="green" />
                        <Text>{symptom}</Text>
                      </HStack>
                    ))}
                  </VStack>
                </Box>

                {/* Analysis */}
                <Box>
                  <Heading size="sm" mb={3}>Analysis</Heading>
                  <Text bg="blue.50" p={4} borderRadius="md" borderLeft="4px solid" borderColor="blue.500">
                    {symptomAnalysis.analysis}
                  </Text>
                </Box>

                {/* Recommendations */}
                <Box>
                  <Heading size="sm" mb={3}>Recommendations</Heading>
                  <VStack spacing={2} align="stretch">
                    {symptomAnalysis.recommendations.map((rec, index) => (
                      <HStack key={index} spacing={3}>
                        <FaInfo color="blue" />
                        <Text>{rec}</Text>
                      </HStack>
                    ))}
                  </VStack>
                </Box>

                {/* Severity Indicator */}
                <Box>
                  <Heading size="sm" mb={3}>Severity Assessment</Heading>
                  <HStack spacing={3}>
                    {getSeverityIcon(symptomAnalysis.severity)}
                    <Badge colorScheme={getSeverityColor(symptomAnalysis.severity)} size="lg">
                      {symptomAnalysis.severity.toUpperCase()}
                    </Badge>
                  </HStack>
                </Box>

                {/* Action Buttons */}
                <HStack spacing={4}>
                  <Button
                    leftIcon={<FaVolumeUp />}
                    colorScheme="blue"
                    onClick={() => speakAnalysis(symptomAnalysis.analysis)}
                    isLoading={isPlaying}
                  >
                    Speak Analysis
                  </Button>
                  
                  {symptomAnalysis.severity === 'critical' && (
                    <Button
                      leftIcon={<FaExclamationTriangle />}
                      colorScheme="red"
                      onClick={() => {
                        // Navigate to emergency contact or doctor booking
                        toast({
                          title: 'Emergency Contact',
                          description: 'Redirecting to emergency services...',
                          status: 'error',
                          duration: 3000,
                          isClosable: true,
                        });
                      }}
                    >
                      Emergency Contact
                    </Button>
                  )}
                </HStack>

                {/* Timestamp */}
                <Text fontSize="sm" color="gray.600">
                  Analysis completed on: {symptomAnalysis.createdAt.toLocaleString()}
                </Text>
              </VStack>
            )}
          </ModalBody>
        </ModalContent>
      </Modal>
    </Box>
  );
}; 
import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Heading,
  SimpleGrid,
  useColorModeValue,
  Flex,
  Spinner,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Button,
  Icon,
  useToast,
  Card,
  CardBody,
  CardHeader,
  IconButton,
  Tooltip,
  Divider,
  Badge,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  FormControl,
  FormLabel,
  Input,
  Textarea,
  Select,
  Progress,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  useDisclosure,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  List,
  ListItem,
  ListIcon,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
} from '@chakra-ui/react';
import {
  FiUpload,
  FiClock,
  FiUsers,
  FiFileText,
  FiCheckCircle,
  FiAlertCircle,
  FiInfo,
  FiDownload,
  FiTrash2,
  FiEye,
  FiBarChart,
  FiBookOpen,
  FiTarget,
  FiZap,
  FiMic,
  FiVolume2,
} from 'react-icons/fi';
import AppLayout from './shared/AppLayout';

interface ProcessingResult {
  id: string;
  filename: string;
  status: 'processing' | 'completed' | 'failed';
  timestamp: string;
  audioFormat: string;
  duration: number;
  speakers: Speaker[];
  transcription?: string;
  error?: string;
  metadata?: {
    sampleRate?: number;
    channels?: number;
    bitRate?: number;
    processingTime?: number;
  };
}

interface Speaker {
    id: string;
    name: string;
    confidence: number;
  segments: AudioSegment[];
  sentiment: 'positive' | 'negative' | 'neutral';
  totalTime: number;
  wordCount: number;
}

interface AudioSegment {
      start: number;
      end: number;
      text: string;
  confidence: number;
      sentiment: 'positive' | 'negative' | 'neutral';
}

interface ProcessingHistory {
  id: string;
  filename: string;
  timestamp: string;
  status: string;
  speakerCount: number;
    duration: number;
}

interface AudioFormat {
  format: string;
  description: string;
  supported: boolean;
  maxSize: string;
}

const PS6SpeakerIdentificationSystem: React.FC = () => {
  const [activeTab, setActiveTab] = useState(0);
  const [serviceStatus, setServiceStatus] = useState<'online' | 'offline' | 'error'>('online');
  const [isProcessing, setIsProcessing] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState<File[]>([]);
  const [processingResults, setProcessingResults] = useState<ProcessingResult[]>([]);
  const [processingHistory, setProcessingHistory] = useState<ProcessingHistory[]>([]);
  const [supportedFormats, setSupportedFormats] = useState<AudioFormat[]>([]);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [audioFormat, setAudioFormat] = useState('mp3');
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [selectedResult, setSelectedResult] = useState<ProcessingResult | null>(null);
  const [isResultModalOpen, setIsResultModalOpen] = useState(false);
  
  const toast = useToast();
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');

  // PS6 is for speaker identification and audio analysis across any domain
  const tabs = [
    { name: 'Audio Upload', icon: FiUpload },
    { name: 'Processing History', icon: FiClock },
    { name: 'Speaker Analysis', icon: FiUsers }
  ];

  const audioFormats = [
    { value: 'mp3', label: 'MP3 Audio' },
    { value: 'wav', label: 'WAV Audio' },
    { value: 'm4a', label: 'M4A Audio' },
    { value: 'flac', label: 'FLAC Audio' },
    { value: 'ogg', label: 'OGG Audio' },
    { value: 'aac', label: 'AAC Audio' }
  ];

  const getStatusColor = (status: 'online' | 'offline' | 'error') => {
    switch (status) {
      case 'online': return 'success';
      case 'offline': return 'warning';
      case 'error': return 'error';
      default: return 'info';
    }
  };

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files;
    if (files && files.length > 0) {
      setSelectedFile(files[0]);
      setIsUploadModalOpen(true);
    }
  };

  const handleFileUpload = async () => {
    if (!selectedFile) return;

    setIsProcessing(true);
    setIsUploadModalOpen(false);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);
      formData.append('audio_format', audioFormat);

        // Get authentication token
        const authToken = localStorage.getItem('authToken');
        const headers: Record<string, string> = {};

        // Add authentication header if token exists
        if (authToken) {
          headers['Authorization'] = `Bearer ${authToken}`;
        }

      const response = await fetch('/api/ps4-ps5-ps6/ps6/process-audio', {
        method: 'POST',
          headers,
          body: formData
      });

      if (response.ok) {
        const result = await response.json();
        
        const newResult: ProcessingResult = {
          id: Date.now().toString(),
          filename: selectedFile.name,
                status: 'completed',
          timestamp: new Date().toISOString(),
          audioFormat: audioFormat,
          duration: result.duration || 0,
          speakers: result.speakers || [],
          transcription: result.transcription || 'Transcription completed',
                metadata: {
            sampleRate: result.sample_rate || 44100,
            channels: result.channels || 2,
            bitRate: result.bit_rate || 128,
            processingTime: result.processing_time || 0
          }
        };

        setProcessingResults(prev => [newResult, ...prev]);
        setUploadedFiles(prev => [...prev, selectedFile]);
        
        // Add to processing history
        const historyItem: ProcessingHistory = {
          id: Date.now().toString(),
          filename: selectedFile.name,
          timestamp: new Date().toISOString(),
          status: 'completed',
          speakerCount: result.speakers?.length || 0,
          duration: result.duration || 0
        };
        setProcessingHistory(prev => [historyItem, ...prev]);

        toast({
          title: 'Audio processed successfully',
          description: `${selectedFile.name} processed with ${result.speakers?.length || 0} speakers identified`,
          status: 'success',
          duration: 5000,
          isClosable: true,
        });
      } else {
        throw new Error('Processing failed');
      }
    } catch (error) {
      console.error('Audio processing failed:', error);
      
      const failedResult: ProcessingResult = {
        id: Date.now().toString(),
        filename: selectedFile.name,
        status: 'failed',
        timestamp: new Date().toISOString(),
        audioFormat: audioFormat,
        duration: 0,
        speakers: [],
        error: 'Processing failed. Please try again.'
      };

      setProcessingResults(prev => [failedResult, ...prev]);
      
      toast({
        title: 'Processing failed',
        description: 'Failed to process audio file. Please check your connection and try again.',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsProcessing(false);
      setSelectedFile(null);
      setAudioFormat('mp3');
    }
  };

  const viewResult = (result: ProcessingResult) => {
    setSelectedResult(result);
    setIsResultModalOpen(true);
  };

  const loadSupportedFormats = async () => {
    try {
      // Get authentication token
      const authToken = localStorage.getItem('authToken');
      const headers: Record<string, string> = {};

      // Add authentication header if token exists
      if (authToken) {
        headers['Authorization'] = `Bearer ${authToken}`;
      }

      const response = await fetch('/api/ps4-ps5-ps6/ps6/formats', {
        headers
      });
      if (response.ok) {
        const formats = await response.json();
        setSupportedFormats(formats.formats || []);
      }
    } catch (error) {
      console.error('Failed to load supported formats:', error);
    }
  };

  useEffect(() => {
    loadSupportedFormats();
  }, []);

  const StatCard: React.FC<{
    title: string;
    value: number;
    icon: any;
    color: string;
    change?: number;
  }> = ({ title, value, icon, color, change }) => (
    <Card bg={bgColor} border="1px" borderColor={borderColor}>
      <CardBody>
        <HStack justify="space-between">
          <VStack align="start" spacing={1}>
            <Text fontSize="sm" color="gray.500">{title}</Text>
            <Stat>
              <StatNumber fontSize="2xl" color={`${color}.500`}>{value}</StatNumber>
              {change !== undefined && (
                <StatHelpText>
                  <StatArrow type={change >= 0 ? 'increase' : 'decrease'} />
                  {Math.abs(change)}%
                </StatHelpText>
              )}
            </Stat>
          </VStack>
          <Icon as={icon} boxSize={8} color={`${color}.500`} />
        </HStack>
      </CardBody>
    </Card>
  );

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <AppLayout title="PS6: Speaker Identification System" subtitle="Audio Analysis & Speaker Recognition">
      <Box p={6}>
        {/* Service Status Banner */}
        <Alert
          status={getStatusColor(serviceStatus)}
          variant="subtle"
          borderRadius="lg"
          border="1px"
          borderColor={getStatusColor(serviceStatus) === 'success' ? 'green.200' : 'red.200'}
          mb={6}
        >
          <AlertIcon />
          <Box>
            <AlertTitle>PS6 Service Status</AlertTitle>
            <AlertDescription>
              Speaker Identification System: {serviceStatus === 'online' ? 'Processing audio files and identifying speakers' : 'Service unavailable'}
            </AlertDescription>
          </Box>
        </Alert>

        {/* Quick Stats */}
        <SimpleGrid columns={{ base: 1, md: 3 }} spacing={6} mb={8}>
          <StatCard
            title="Audio Files Processed"
            value={processingResults.filter(r => r.status === 'completed').length}
            icon={FiVolume2}
            color="blue"
          />
          <StatCard
            title="Speakers Identified"
            value={processingResults.reduce((sum, result) => sum + (result.speakers?.length || 0), 0)}
            icon={FiUsers}
            color="green"
          />
          <StatCard
            title="Processing Queue"
            value={uploadedFiles.length}
            icon={FiClock}
            color="orange"
          />
        </SimpleGrid>

        {/* Main Content */}
        <Tabs index={activeTab} onChange={(index) => setActiveTab(index)} variant="enclosed" colorScheme="blue">
          <TabList>
            {tabs.map((tab, index) => (
              <Tab key={index} display="flex" alignItems="center" gap={2}>
                <Icon as={tab.icon} />
                {tab.name}
            </Tab>
            ))}
          </TabList>

          <TabPanels>
            {/* Audio Upload Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Heading size="md">Audio Upload & Speaker Identification</Heading>
                <Text color="gray.600">
                  Upload audio files for speaker identification, transcription, and sentiment analysis
                        </Text>
                
                <Box
                          border="2px dashed"
                  borderColor="blue.200"
                          borderRadius="lg"
                  p={8}
                  textAlign="center"
                  _hover={{ borderColor: 'blue.400' }}
                        transition="all 0.2s"
                      >
                  <input
                    type="file"
                    accept="audio/*,.mp3,.wav,.m4a,.flac,.ogg,.aac"
                    onChange={handleFileSelect}
                    style={{ display: 'none' }}
                    id="audio-upload"
                  />
                  <label htmlFor="audio-upload">
                    <VStack spacing={4} cursor="pointer">
                      <Icon as={FiUpload} boxSize={8} color="blue.500" />
                      <Text fontWeight="medium">Click to upload audio files</Text>
                      <Text fontSize="sm" color="gray.500">
                        Supports MP3, WAV, M4A, FLAC, OGG, AAC files
                                  </Text>
                    </VStack>
                  </label>
                </Box>

                {isProcessing && (
                  <Alert status="info">
                    <Spinner size="sm" mr={2} />
                    Processing audio file...
                  </Alert>
                )}
              </VStack>
            </TabPanel>

            {/* Processing History Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                      <Heading size="md">Processing History</Heading>
                {processingHistory.length === 0 ? (
                  <Text color="gray.500">No audio files processed yet</Text>
                    ) : (
                      <VStack spacing={4} align="stretch">
                    {processingHistory.map((item) => (
                      <Card key={item.id} bg={bgColor} border="1px" borderColor={borderColor}>
                            <CardBody>
                          <HStack justify="space-between" align="start">
                            <VStack align="start" spacing={2} flex={1}>
                              <HStack>
                                <Text fontWeight="medium">{item.filename}</Text>
                                  <Badge
                                  colorScheme={item.status === 'completed' ? 'green' : 'red'}
                                >
                                  {item.status}
                                  </Badge>
                                </HStack>
                              <HStack>
                                <Badge colorScheme="blue">{item.speakerCount} speakers</Badge>
                                <Badge colorScheme="purple">{formatDuration(item.duration)}</Badge>
                                <Text fontSize="sm" color="gray.600">
                                  {new Date(item.timestamp).toLocaleString()}
                                </Text>
                                </HStack>
                              </VStack>
                            <HStack>
                              <IconButton
                                aria-label="View result"
                                icon={<FiEye />}
                                size="sm"
                                onClick={() => {
                                  const result = processingResults.find(r => r.filename === item.filename);
                                  if (result) viewResult(result);
                                }}
                              />
                              <IconButton
                                aria-label="Delete"
                                icon={<FiTrash2 />}
                                size="sm"
                                colorScheme="red"
                                variant="ghost"
                              />
                            </HStack>
                          </HStack>
                            </CardBody>
                          </Card>
                        ))}
                      </VStack>
                    )}
              </VStack>
            </TabPanel>

            {/* Speaker Analysis Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Heading size="md">Speaker Analysis</Heading>
                <Text color="gray.600">
                  Detailed analysis of identified speakers and their characteristics
                        </Text>
                
                {processingResults.length === 0 ? (
                  <Text color="gray.500">No speaker analysis available</Text>
                ) : (
                  <VStack spacing={4} align="stretch">
                    {processingResults
                      .filter(result => result.status === 'completed' && result.speakers?.length > 0)
                      .map((result) => (
                        <Card key={result.id} bg={bgColor} border="1px" borderColor={borderColor}>
                  <CardBody>
                      <VStack align="start" spacing={4}>
                              <HStack justify="space-between" w="full">
                                <Text fontWeight="medium">{result.filename}</Text>
                                <Badge colorScheme="blue">{result.speakers.length} speakers</Badge>
                              </HStack>
                              
                              <VStack align="start" spacing={3} w="full">
                                {result.speakers.map((speaker, index) => (
                                  <Box key={speaker.id} w="full" p={3} border="1px" borderColor="gray.200" borderRadius="md">
                                    <HStack justify="space-between" mb={2}>
                                      <Text fontWeight="medium">{speaker.name}</Text>
                                      <HStack>
                                        <Badge colorScheme={
                                          speaker.sentiment === 'positive' ? 'green' : 
                                          speaker.sentiment === 'negative' ? 'red' : 'gray'
                                        }>
                                          {speaker.sentiment}
                                        </Badge>
                                        <Badge colorScheme="blue">{formatDuration(speaker.totalTime)}</Badge>
                            </HStack>
                            </HStack>
                                    <Text fontSize="sm" color="gray.600">
                                      Confidence: {speaker.confidence}% • Words: {speaker.wordCount}
                                    </Text>
                                  </Box>
                                ))}
                          </VStack>
                      </VStack>
                  </CardBody>
                </Card>
                      ))}
                  </VStack>
                )}
              </VStack>
            </TabPanel>
          </TabPanels>
        </Tabs>

        {/* Upload Modal */}
        <Modal isOpen={isUploadModalOpen} onClose={() => setIsUploadModalOpen(false)}>
          <ModalOverlay />
          <ModalContent>
            <ModalHeader>Upload Audio File</ModalHeader>
            <ModalCloseButton />
            <ModalBody pb={6}>
              <VStack spacing={4}>
                <Text>Selected file: {selectedFile?.name}</Text>
                <FormControl>
                  <FormLabel>Audio Format</FormLabel>
                  <Select value={audioFormat} onChange={(e) => setAudioFormat(e.target.value)}>
                    {audioFormats.map(format => (
                      <option key={format.value} value={format.value}>
                        {format.label}
                      </option>
                    ))}
                  </Select>
                </FormControl>
                <HStack w="full" justify="end">
                  <Button onClick={() => setIsUploadModalOpen(false)}>Cancel</Button>
                  <Button colorScheme="blue" onClick={handleFileUpload} isLoading={isProcessing}>
                    Process Audio
                  </Button>
                </HStack>
      </VStack>
            </ModalBody>
          </ModalContent>
        </Modal>

        {/* Result Modal */}
        <Modal isOpen={isResultModalOpen} onClose={() => setIsResultModalOpen(false)} size="xl">
        <ModalOverlay />
        <ModalContent>
            <ModalHeader>Audio Processing Result</ModalHeader>
          <ModalCloseButton />
            <ModalBody pb={6}>
            {selectedResult && (
              <VStack spacing={4} align="stretch">
                  <HStack justify="space-between">
                    <Text fontWeight="medium">{selectedResult.filename}</Text>
                    <Badge colorScheme="green">Completed</Badge>
                  </HStack>
                  
                  <HStack>
                    <Badge colorScheme="blue">{selectedResult.audioFormat}</Badge>
                    <Badge colorScheme="purple">{formatDuration(selectedResult.duration)}</Badge>
                    <Badge colorScheme="green">{selectedResult.speakers.length} speakers</Badge>
                </HStack>
                
                  {selectedResult.transcription && (
                    <Box>
                      <Text fontWeight="medium" mb={2}>Transcription:</Text>
                      <Box p={3} bg="gray.50" borderRadius="md" maxH="200px" overflowY="auto">
                        <Text fontSize="sm">{selectedResult.transcription}</Text>
                      </Box>
                    </Box>
                  )}

                  {selectedResult.speakers && selectedResult.speakers.length > 0 && (
                    <Box>
                      <Text fontWeight="medium" mb={2}>Speakers:</Text>
                      <VStack spacing={3} align="stretch">
                        {selectedResult.speakers.map((speaker) => (
                          <Box key={speaker.id} p={3} border="1px" borderColor="gray.200" borderRadius="md">
                            <HStack justify="space-between" mb={2}>
                                  <Text fontWeight="medium">{speaker.name}</Text>
                              <Badge colorScheme={
                                speaker.sentiment === 'positive' ? 'green' : 
                                speaker.sentiment === 'negative' ? 'red' : 'gray'
                              }>
                                {speaker.sentiment}
                                  </Badge>
                                </HStack>
                            <Text fontSize="sm" color="gray.600" mb={2}>
                              Confidence: {speaker.confidence}% • Duration: {formatDuration(speaker.totalTime)} • Words: {speaker.wordCount}
                            </Text>
                                        <VStack align="start" spacing={1}>
                              {speaker.segments.slice(0, 3).map((segment, index) => (
                                <Text key={index} fontSize="xs" color="gray.500">
                                  [{formatDuration(segment.start)}-{formatDuration(segment.end)}] {segment.text}
                                </Text>
                              ))}
                              {speaker.segments.length > 3 && (
                                <Text fontSize="xs" color="gray.400">
                                  ... and {speaker.segments.length - 3} more segments
                                            </Text>
                              )}
                                        </VStack>
                                      </Box>
                                    ))}
                                  </VStack>
                                </Box>
                  )}

                  {selectedResult.metadata && (
                    <Accordion allowToggle>
                      <AccordionItem>
                        <AccordionButton>
                          <Box flex="1" textAlign="left">
                            <Text fontWeight="medium">Audio Metadata</Text>
                    </Box>
                          <AccordionIcon />
                        </AccordionButton>
                        <AccordionPanel pb={4}>
                          <VStack align="start" spacing={2}>
                            <Text fontSize="sm"><strong>Sample Rate:</strong> {selectedResult.metadata.sampleRate} Hz</Text>
                            <Text fontSize="sm"><strong>Channels:</strong> {selectedResult.metadata.channels}</Text>
                            <Text fontSize="sm"><strong>Bit Rate:</strong> {selectedResult.metadata.bitRate} kbps</Text>
                            <Text fontSize="sm"><strong>Processing Time:</strong> {selectedResult.metadata.processingTime}ms</Text>
                          </VStack>
                        </AccordionPanel>
                      </AccordionItem>
                    </Accordion>
                )}
              </VStack>
            )}
          </ModalBody>
        </ModalContent>
      </Modal>
      </Box>
    </AppLayout>
  );
};

export default PS6SpeakerIdentificationSystem; 
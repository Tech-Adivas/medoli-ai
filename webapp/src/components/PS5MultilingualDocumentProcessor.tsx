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
  FiGlobe,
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
} from 'react-icons/fi';
import AppLayout from './shared/AppLayout';

interface ProcessingResult {
  id: string;
  filename: string;
  status: 'processing' | 'completed' | 'failed';
  timestamp: string;
  documentType: string;
  language: string;
  extractedContent?: string;
  summary?: string;
  keyTopics?: string[];
  error?: string;
  metadata?: {
    wordCount?: number;
    pageCount?: number;
    confidence?: number;
    processingTime?: number;
  };
}

interface ProcessingHistory {
  id: string;
  filename: string;
  timestamp: string;
  status: string;
  language: string;
  documentType: string;
}

interface LanguageSupport {
  code: string;
    name: string;
  nativeName: string;
  status: 'supported' | 'beta' | 'unsupported';
  accuracy: number;
}

const PS5MultilingualDocumentProcessor: React.FC = () => {
  const [activeTab, setActiveTab] = useState(0);
  const [serviceStatus, setServiceStatus] = useState<'online' | 'offline' | 'error'>('online');
  const [isProcessing, setIsProcessing] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState<File[]>([]);
  const [processingResults, setProcessingResults] = useState<ProcessingResult[]>([]);
  const [processingHistory, setProcessingHistory] = useState<ProcessingHistory[]>([]);
  const [supportedLanguages, setSupportedLanguages] = useState<LanguageSupport[]>([]);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [documentType, setDocumentType] = useState('text');
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [selectedResult, setSelectedResult] = useState<ProcessingResult | null>(null);
  const [isResultModalOpen, setIsResultModalOpen] = useState(false);
  
  const toast = useToast();
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');

  // PS5 is for processing multilingual documents across any domain
  const tabs = [
    { name: 'Document Upload', icon: FiUpload },
    { name: 'Processing History', icon: FiClock },
    { name: 'Language Support', icon: FiGlobe }
  ];

  const documentTypes = [
    { value: 'text', label: 'Text Document' },
    { value: 'pdf', label: 'PDF Document' },
    { value: 'word', label: 'Word Document' },
    { value: 'presentation', label: 'Presentation' },
    { value: 'spreadsheet', label: 'Spreadsheet' },
    { value: 'webpage', label: 'Web Page' },
    { value: 'email', label: 'Email' },
    { value: 'chat', label: 'Chat/Conversation' }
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
      formData.append('document_type', documentType);

        // Get authentication token
        const authToken = localStorage.getItem('authToken');
        const headers: Record<string, string> = {};

        // Add authentication header if token exists
        if (authToken) {
          headers['Authorization'] = `Bearer ${authToken}`;
        }

      const response = await fetch('/api/ps4-ps5-ps6/ps5/process-document', {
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
          documentType: documentType,
          language: result.language || 'Unknown',
          extractedContent: result.extracted_content || 'Content extracted successfully',
          summary: result.summary || 'Document summary generated',
          keyTopics: result.key_topics || [],
                metadata: {
            wordCount: result.word_count || 0,
            pageCount: result.page_count || 1,
            confidence: result.confidence || 95,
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
          language: result.language || 'Unknown',
          documentType: documentType
        };
        setProcessingHistory(prev => [historyItem, ...prev]);

        toast({
          title: 'Document processed successfully',
          description: `${selectedFile.name} has been processed in ${result.language || 'Unknown'} language`,
          status: 'success',
          duration: 5000,
          isClosable: true,
        });
      } else {
        throw new Error('Processing failed');
      }
    } catch (error) {
      console.error('Document processing failed:', error);
      
      const failedResult: ProcessingResult = {
        id: Date.now().toString(),
        filename: selectedFile.name,
        status: 'failed',
        timestamp: new Date().toISOString(),
        documentType: documentType,
        language: 'Unknown',
        error: 'Processing failed. Please try again.'
      };

      setProcessingResults(prev => [failedResult, ...prev]);
      
      toast({
        title: 'Processing failed',
        description: 'Failed to process document. Please check your connection and try again.',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsProcessing(false);
      setSelectedFile(null);
      setDocumentType('text');
    }
  };

  const viewResult = (result: ProcessingResult) => {
    setSelectedResult(result);
    setIsResultModalOpen(true);
  };

  const loadSupportedLanguages = async () => {
    try {
      // Get authentication token
      const authToken = localStorage.getItem('authToken');
      const headers: Record<string, string> = {};

      // Add authentication header if token exists
      if (authToken) {
        headers['Authorization'] = `Bearer ${authToken}`;
      }

      const response = await fetch('/api/ps4-ps5-ps6/ps5/languages', {
        headers
      });
      if (response.ok) {
        const languages = await response.json();
        setSupportedLanguages(languages.languages || []);
      }
    } catch (error) {
      console.error('Failed to load supported languages:', error);
    }
  };

  useEffect(() => {
    loadSupportedLanguages();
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

  return (
    <AppLayout title="PS5: Multilingual Document Processor" subtitle="Cross-Language Document Analysis & Processing">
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
            <AlertTitle>PS5 Service Status</AlertTitle>
            <AlertDescription>
              Multilingual Document Processor: {serviceStatus === 'online' ? 'Processing documents in multiple languages' : 'Service unavailable'}
            </AlertDescription>
          </Box>
        </Alert>

        {/* Quick Stats */}
        <SimpleGrid columns={{ base: 1, md: 3 }} spacing={6} mb={8}>
          <StatCard
            title="Documents Processed"
            value={processingResults.filter(r => r.status === 'completed').length}
            icon={FiFileText}
            color="blue"
          />
          <StatCard
            title="Languages Supported"
            value={supportedLanguages.filter(l => l.status === 'supported').length}
            icon={FiGlobe}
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
            {/* Document Upload Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Heading size="md">Multilingual Document Upload & Processing</Heading>
                <Text color="gray.600">
                  Upload documents in any language for intelligent processing, analysis, and content extraction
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
                    accept=".pdf,.doc,.docx,.txt,.ppt,.pptx,.xls,.xlsx,.html,.htm"
                    onChange={handleFileSelect}
                    style={{ display: 'none' }}
                    id="file-upload"
                  />
                  <label htmlFor="file-upload">
                    <VStack spacing={4} cursor="pointer">
                      <Icon as={FiUpload} boxSize={8} color="blue.500" />
                      <Text fontWeight="medium">Click to upload documents</Text>
                      <Text fontSize="sm" color="gray.500">
                        Supports PDF, DOC, DOCX, TXT, PPT, PPTX, XLS, XLSX, HTML files in any language
                                  </Text>
                    </VStack>
                  </label>
                </Box>

                {isProcessing && (
                  <Alert status="info">
                    <Spinner size="sm" mr={2} />
                    Processing document...
                  </Alert>
                )}
              </VStack>
            </TabPanel>

            {/* Processing History Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                      <Heading size="md">Processing History</Heading>
                {processingHistory.length === 0 ? (
                  <Text color="gray.500">No documents processed yet</Text>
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
                                <Badge colorScheme="blue">{item.language}</Badge>
                                <Badge colorScheme="purple">{item.documentType}</Badge>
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

            {/* Language Support Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Heading size="md">Supported Languages</Heading>
                <Text color="gray.600">
                  Languages supported for document processing and analysis
                </Text>
                
                {supportedLanguages.length === 0 ? (
                  <Text color="gray.500">No language information available</Text>
                ) : (
                  <VStack spacing={4} align="stretch">
                    {supportedLanguages.map((language) => (
                      <Card key={language.code} bg={bgColor} border="1px" borderColor={borderColor}>
                        <CardBody>
                          <VStack align="start" spacing={3}>
                            <HStack justify="space-between" w="full">
                      <VStack align="start" spacing={1}>
                                <Text fontWeight="medium">{language.name}</Text>
                                <Text fontSize="sm" color="gray.600">{language.nativeName}</Text>
                      </VStack>
                              <Badge
                                colorScheme={
                                  language.status === 'supported' ? 'green' : 
                                  language.status === 'beta' ? 'yellow' : 'red'
                                }
                              >
                                {language.status}
                      </Badge>
                    </HStack>
                            <HStack justify="space-between" w="full">
                              <Text fontSize="xs" color="gray.500">Code: {language.code}</Text>
                              <Text fontSize="xs" color="gray.500">
                                Accuracy: {language.accuracy}%
                              </Text>
                            </HStack>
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
            <ModalHeader>Upload Document</ModalHeader>
            <ModalCloseButton />
            <ModalBody pb={6}>
              <VStack spacing={4}>
                <Text>Selected file: {selectedFile?.name}</Text>
                <FormControl>
                  <FormLabel>Document Type</FormLabel>
                  <Select value={documentType} onChange={(e) => setDocumentType(e.target.value)}>
                    {documentTypes.map(type => (
                      <option key={type.value} value={type.value}>
                        {type.label}
                      </option>
                    ))}
                  </Select>
                </FormControl>
                <HStack w="full" justify="end">
                  <Button onClick={() => setIsUploadModalOpen(false)}>Cancel</Button>
                  <Button colorScheme="blue" onClick={handleFileUpload} isLoading={isProcessing}>
                    Process Document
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
            <ModalHeader>Processing Result</ModalHeader>
          <ModalCloseButton />
            <ModalBody pb={6}>
            {selectedResult && (
              <VStack spacing={4} align="stretch">
                  <HStack justify="space-between">
                    <Text fontWeight="medium">{selectedResult.filename}</Text>
                    <Badge colorScheme="green">Completed</Badge>
                  </HStack>
                  
                  <HStack>
                    <Badge colorScheme="blue">{selectedResult.language}</Badge>
                  <Badge colorScheme="purple">{selectedResult.documentType}</Badge>
                </HStack>
                
                  <Box>
                    <Text fontWeight="medium" mb={2}>Extracted Content:</Text>
                    <Box p={3} bg="gray.50" borderRadius="md" maxH="200px" overflowY="auto">
                      <Text fontSize="sm">{selectedResult.extractedContent}</Text>
                    </Box>
                  </Box>

                  {selectedResult.summary && (
                    <Box>
                      <Text fontWeight="medium" mb={2}>Summary:</Text>
                      <Box p={3} bg="blue.50" borderRadius="md">
                        <Text fontSize="sm">{selectedResult.summary}</Text>
                      </Box>
                    </Box>
                  )}
                    
                  {selectedResult.keyTopics && selectedResult.keyTopics.length > 0 && (
                    <Box>
                      <Text fontWeight="medium" mb={2}>Key Topics:</Text>
                      <HStack wrap="wrap" spacing={2}>
                        {selectedResult.keyTopics.map((topic, index) => (
                          <Badge key={index} colorScheme="green" variant="subtle">
                            {topic}
                          </Badge>
                        ))}
                      </HStack>
                    </Box>
                  )}

                  {selectedResult.metadata && (
                    <Accordion allowToggle>
                      <AccordionItem>
                        <AccordionButton>
                          <Box flex="1" textAlign="left">
                            <Text fontWeight="medium">Processing Metadata</Text>
                    </Box>
                          <AccordionIcon />
                        </AccordionButton>
                        <AccordionPanel pb={4}>
                          <VStack align="start" spacing={2}>
                            <Text fontSize="sm"><strong>Word Count:</strong> {selectedResult.metadata.wordCount}</Text>
                            <Text fontSize="sm"><strong>Page Count:</strong> {selectedResult.metadata.pageCount}</Text>
                            <Text fontSize="sm"><strong>Confidence:</strong> {selectedResult.metadata.confidence}%</Text>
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

export default PS5MultilingualDocumentProcessor; 
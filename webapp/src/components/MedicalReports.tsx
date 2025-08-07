import React, { useState, useRef, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Button,
  Card,
  CardBody,
  Badge,
  Icon,
  Flex,
  Spinner,
  useColorModeValue,
  Container,
  Heading,
  SimpleGrid,
  useToast,
  Input,
  InputGroup,
  InputLeftElement,
  Progress,
  useDisclosure,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  Avatar,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Switch,
  FormControl,
  FormLabel,
  Select,
  Textarea,
  Divider,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Tooltip,
  Tag,
  TagLabel,
  TagLeftIcon,
} from '@chakra-ui/react';
import { 
  FaFileAlt, 
  FaArrowLeft, 
  FaUpload, 
  FaDownload, 
  FaEye,
  FaSearch,
  FaShieldAlt,
  FaCrown,
  FaBrain,
  FaClock,
  FaCheckCircle,
  FaExclamationTriangle,
  FaUserMd,
  FaChartLine,
  FaLink,
  FaCube,
  FaKey,
  FaHistory,
  FaLock,
  FaUnlock,
  FaFingerprint,
  FaGlobe,
} from 'react-icons/fa';
import { AIService } from '../services/aiService';
import './MedicalReports.css';

interface MedicalReportsProps {
  onBack?: () => void;
}

interface Report {
  id: string;
  name: string;
  type: string;
  date: string;
  status: 'uploaded' | 'analyzing' | 'completed' | 'error';
  size: string;
  doctor?: string;
  summary?: string;
  // Enhanced: Blockchain properties
  blockchain_record_id?: string;
  block_index?: number;
  consent_level?: string;
  is_blockchain_secured?: boolean;
  verification_hash?: string;
}

interface BlockchainRecord {
  record_id: string;
  patient_id: string;
  record_type: string;
  data: any;
  timestamp: string;
  provider_id: string;
  consent_level: string;
  block_index: number;
  verification_hash: string;
}

interface ConsentRecord {
  consent_id: string;
  patient_id: string;
  provider_id: string;
  consent_type: string;
  scope: string[];
  granted_date: string;
  expiry_date: string;
  status: 'active' | 'expired' | 'revoked';
}

export const MedicalReports: React.FC<MedicalReportsProps> = ({ onBack }) => {
  const [reports, setReports] = useState<Report[]>([
    {
      id: '1',
      name: 'Blood Test Results',
      type: 'Laboratory',
      date: '2024-01-15',
      status: 'completed',
      size: '2.3 MB',
      doctor: 'Dr. Sarah Wilson',
      summary: 'Normal blood cell counts, slightly elevated cholesterol'
    },
    {
      id: '2',
      name: 'Chest X-Ray',
      type: 'Imaging',
      date: '2024-01-10',
      status: 'completed',
      size: '5.1 MB',
      doctor: 'Dr. Michael Chen',
      summary: 'Clear lung fields, no abnormalities detected'
    },
    {
      id: '3',
      name: 'ECG Report',
      type: 'Cardiology',
      date: '2024-01-08',
      status: 'completed',
      size: '1.8 MB',
      doctor: 'Dr. Emily Rodriguez',
      summary: 'Normal sinus rhythm, no significant abnormalities'
    }
  ]);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedReport, setSelectedReport] = useState<Report | null>(null);
  const { isOpen, onOpen, onClose } = useDisclosure();
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  // Enhanced: Blockchain state
  const [blockchainRecords, setBlockchainRecords] = useState<BlockchainRecord[]>([]);
  const [consentRecords, setConsentRecords] = useState<ConsentRecord[]>([]);
  const [isBlockchainEnabled, setIsBlockchainEnabled] = useState(true);
  const [blockchainLoading, setBlockchainLoading] = useState(false);
  const [selectedConsent, setSelectedConsent] = useState<ConsentRecord | null>(null);
  const [newConsentData, setNewConsentData] = useState({
    provider_id: '',
    consent_type: 'standard',
    scope: [] as string[],
    duration_days: 365
  });
  const [aiService] = useState(() => AIService.getInstance());
  const toast = useToast();

  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'gray.100');

  // Enhanced: Load blockchain data on component mount
  useEffect(() => {
    if (isBlockchainEnabled && aiService.isMCPEnhanced && aiService.isMCPEnhanced()) {
      loadBlockchainRecords();
      loadConsentRecords();
    }
  }, [isBlockchainEnabled]);

  // Enhanced: Load blockchain medical records
  const loadBlockchainRecords = async () => {
    setBlockchainLoading(true);
    try {
      const result = await aiService.getMedicalRecords({
        includeBlockchain: true
      });
      
      setBlockchainRecords(result.records);
      
      // Update existing reports with blockchain data
      setReports(prevReports => 
        prevReports.map(report => {
          const blockchainRecord = result.records.find((r: any) => r.record_type === report.type.toLowerCase());
          if (blockchainRecord) {
            return {
              ...report,
              blockchain_record_id: blockchainRecord.record_id,
              block_index: blockchainRecord.block_index,
              consent_level: blockchainRecord.consent_level,
              is_blockchain_secured: true,
              verification_hash: blockchainRecord.verification_hash
            };
          }
          return report;
        })
      );
      
      toast({
        title: 'Blockchain Records Loaded',
        description: `Found ${result.records.length} secure records`,
        status: 'success',
        duration: 3000,
      });
    } catch (error) {
      console.error('Failed to load blockchain records:', error);
      toast({
        title: 'Blockchain Loading Failed',
        description: 'Could not load blockchain records. Using local storage.',
        status: 'warning',
        duration: 3000,
      });
    } finally {
      setBlockchainLoading(false);
    }
  };

  // Enhanced: Load consent records
  const loadConsentRecords = async () => {
    try {
      // Mock consent records for demo
      const mockConsents: ConsentRecord[] = [
        {
          consent_id: 'consent-1',
          patient_id: 'demo-patient-123',
          provider_id: 'demo-provider-456',
          consent_type: 'standard',
          scope: ['laboratory', 'imaging', 'cardiology'],
          granted_date: '2024-01-01',
          expiry_date: '2024-12-31',
          status: 'active'
        },
        {
          consent_id: 'consent-2',
          patient_id: 'demo-patient-123',
          provider_id: 'specialist-789',
          consent_type: 'emergency',
          scope: ['emergency_access'],
          granted_date: '2024-01-15',
          expiry_date: '2024-07-15',
          status: 'active'
        }
      ];
      
      setConsentRecords(mockConsents);
    } catch (error) {
      console.error('Failed to load consent records:', error);
    }
  };

  // Enhanced: Add medical record to blockchain
  const addToBlockchain = async (report: Report) => {
    if (!aiService.isMCPEnhanced || !aiService.isMCPEnhanced()) {
      toast({
        title: 'Blockchain Unavailable',
        description: 'MCP backend required for blockchain features',
        status: 'error',
        duration: 3000,
      });
      return;
    }

    setBlockchainLoading(true);
    try {
      const result = await aiService.addMedicalRecord({
        record: {
          id: report.id,
          type: report.type.toLowerCase(),
          name: report.name,
          summary: report.summary,
          doctor: report.doctor,
          size: report.size,
          original_date: report.date,
          provider_id: 'demo-provider-456'
        },
        options: {
          encrypt: true,
          includeBlockchain: true,
          accessControl: ['demo-provider-456']
        }
      });

      // Update the report with blockchain data
      setReports(prevReports =>
        prevReports.map(r =>
          r.id === report.id
            ? {
                ...r,
                blockchain_record_id: result.record_id,
                block_index: result.block_index,
                is_blockchain_secured: true,
                verification_hash: result.record_id // Simplified for demo
              }
            : r
        )
      );

      toast({
        title: 'Added to Blockchain',
        description: `Record secured on block #${result.block_index}`,
        status: 'success',
        duration: 5000,
      });

      // Reload blockchain records
      await loadBlockchainRecords();
    } catch (error) {
      console.error('Failed to add to blockchain:', error);
      toast({
        title: 'Blockchain Error',
        description: 'Failed to secure record on blockchain',
        status: 'error',
        duration: 3000,
      });
    } finally {
      setBlockchainLoading(false);
    }
  };

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files;
    if (files && files.length > 0) {
      setIsUploading(true);
      setUploadProgress(0);
      
      // Simulate upload progress
      const interval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 100) {
            clearInterval(interval);
            setIsUploading(false);
            
            // Add new report
            const newReport: Report = {
              id: Date.now().toString(),
              name: files[0].name,
              type: 'Uploaded',
              date: new Date().toISOString().split('T')[0],
              status: 'uploaded',
              size: `${(files[0].size / 1024 / 1024).toFixed(1)} MB`
            };
            
            setReports(prev => [newReport, ...prev]);
            toast({
              title: 'Upload Successful',
              description: 'Your medical report has been uploaded',
              status: 'success',
              duration: 3000,
              isClosable: true,
            });
            return 100;
          }
          return prev + 10;
        });
      }, 200);
    }
  };

  const handleReportClick = (report: Report) => {
    setSelectedReport(report);
    onOpen();
  };

  const filteredReports = reports.filter(report =>
    report.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    report.type.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getStatusColor = (status: Report['status']) => {
    switch (status) {
      case 'completed': return 'green';
      case 'analyzing': return 'blue';
      case 'uploaded': return 'yellow';
      case 'error': return 'red';
      default: return 'gray';
    }
  };

  const getStatusIcon = (status: Report['status']) => {
    switch (status) {
      case 'completed': return FaCheckCircle;
      case 'analyzing': return FaClock;
      case 'uploaded': return FaUpload;
      case 'error': return FaExclamationTriangle;
      default: return FaFileAlt;
    }
  };

  return (
    <Box minH="100vh" bg="gray.50">
      {/* Premium Header */}
      <Box bg="white" borderBottom="1px solid" borderColor={borderColor} px={4} py={2}>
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
                              <Avatar size="sm" bg="green.500" icon={<FaFileAlt />} />
              <VStack spacing={0} align="start">
                <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                  Medical Reports
                </Text>
                <Badge size="sm" variant="premium" fontSize="xs">
                  Secure Storage
                </Badge>
              </VStack>
            </HStack>
          </HStack>
          
          <HStack spacing={2}>
            <Icon as={FaCrown} color="premium.500" boxSize={4} />
            <Text fontSize="xs" color="premium.600" fontWeight="medium">
              Premium
            </Text>
          </HStack>
        </HStack>
      </Box>

      <Container maxW="6xl" px={4} py={3}>
        <VStack spacing={4} align="stretch">
          {/* Enhanced: Blockchain Status Bar */}
          {aiService.isMCPEnhanced && aiService.isMCPEnhanced() && (
            <Alert status="info" borderRadius="md">
              <AlertIcon />
              <Box flex="1">
                <AlertTitle fontSize="sm">Blockchain Security Active!</AlertTitle>
                <AlertDescription fontSize="xs">
                  Your medical records are secured with blockchain technology.
                  {blockchainRecords.length > 0 && ` ${blockchainRecords.length} records secured.`}
                </AlertDescription>
              </Box>
              <Switch
                isChecked={isBlockchainEnabled}
                onChange={(e) => setIsBlockchainEnabled(e.target.checked)}
                colorScheme="blue"
                size="sm"
              />
            </Alert>
          )}

          {/* Enhanced: Tabs for different views */}
          <Tabs isFitted variant="enclosed" colorScheme="blue">
            <TabList mb="1em">
              <Tab fontSize="sm">
                <Icon as={FaFileAlt} mr={2} />
                My Reports
              </Tab>
              {isBlockchainEnabled && (
                <Tab fontSize="sm">
                  <Icon as={FaCube} mr={2} />
                  Blockchain Records
                </Tab>
              )}
              <Tab fontSize="sm">
                <Icon as={FaKey} mr={2} />
                Consent Management
              </Tab>
            </TabList>

            <TabPanels>
              {/* Reports Tab */}
              <TabPanel p={0}>
                <VStack spacing={4} align="stretch">
                  {/* Upload Section */}
                  <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                    <CardBody p={3}>
                      <VStack spacing={3} align="stretch">
                        <HStack justify="space-between">
                          <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                    Upload Medical Report
                  </Text>
                  <Badge size="sm" variant="premium">
                    AI Analysis
                  </Badge>
                </HStack>
                
                <Box
                  border="2px dashed"
                  borderColor="gray.300"
                  borderRadius="sm"
                  p={4}
                  textAlign="center"
                  cursor="pointer"
                  _hover={{ borderColor: 'primary.500', bg: 'primary.50' }}
                  onClick={() => fileInputRef.current?.click()}
                >
                  <VStack spacing={2}>
                    <Icon as={FaUpload} color="gray.400" boxSize={6} />
                    <Text fontSize="sm" color="gray.600">
                      Click to upload or drag and drop
                    </Text>
                    <Text fontSize="xs" color="gray.500">
                      Supports PDF, JPG, PNG (Max 10MB)
                    </Text>
                  </VStack>
                </Box>
                
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.jpg,.jpeg,.png"
                  onChange={handleFileUpload}
                  style={{ display: 'none' }}
                />
                
                {isUploading && (
                  <VStack spacing={2}>
                    <Text fontSize="xs" color="gray.600">
                      Uploading... {uploadProgress}%
                    </Text>
                    <Progress value={uploadProgress} size="sm" w="full" colorScheme="primary" />
                  </VStack>
                )}
              </VStack>
            </CardBody>
          </Card>

          {/* Search and Filter */}
          <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
            <CardBody p={3}>
              <InputGroup size="sm">
                <InputLeftElement>
                  <Icon as={FaSearch} color="gray.400" boxSize={3} />
                </InputLeftElement>
                <Input
                  placeholder="Search reports..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  fontSize="sm"
                />
              </InputGroup>
            </CardBody>
          </Card>

          {/* Reports List */}
          <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
            <CardBody p={3}>
              <VStack spacing={3} align="stretch">
                <HStack justify="space-between">
                  <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                    Your Reports ({filteredReports.length})
                  </Text>
                  <Badge size="sm" colorScheme="blue" variant="subtle">
                    All Secure
                  </Badge>
                </HStack>
                
                <VStack spacing={2} align="stretch">
                  {filteredReports.map((report) => (
                    <Card
                      key={report.id}
                      size="sm"
                      variant="outline"
                      cursor="pointer"
                      _hover={{ bg: 'gray.50', transform: 'translateY(-1px)' }}
                      transition="all 0.2s"
                      onClick={() => handleReportClick(report)}
                    >
                      <CardBody p={3}>
                        <HStack spacing={3} justify="space-between">
                          <HStack spacing={3}>
                            <Icon as={FaFileAlt} color="gray.500" boxSize={4} />
                            <VStack spacing={0} align="start">
                              <Text fontSize="sm" fontWeight="medium" color={textColor}>
                                {report.name}
                              </Text>
                              <HStack spacing={2}>
                                <Badge size="sm" colorScheme="gray" variant="subtle">
                                  {report.type}
                                </Badge>
                                <Text fontSize="xs" color="gray.500">
                                  {report.date}
                                </Text>
                                <Text fontSize="xs" color="gray.500">
                                  {report.size}
                                </Text>
                              </HStack>
                            </VStack>
                          </HStack>
                          
                          <HStack spacing={2}>
                            <Badge size="sm" colorScheme={getStatusColor(report.status)} variant="subtle">
                              <HStack spacing={1}>
                                <Icon as={getStatusIcon(report.status)} boxSize={3} />
                                <Text fontSize="xs">{report.status}</Text>
                              </HStack>
                            </Badge>
                            <Icon as={FaEye} color="gray.400" boxSize={3} />
                          </HStack>
                        </HStack>
                      </CardBody>
                    </Card>
                  ))}
                </VStack>
              </VStack>
            </CardBody>
          </Card>

          {/* Premium Features */}
          <SimpleGrid columns={{ base: 1, md: 3 }} spacing={3}>
            <Card variant="holographic">
              <CardBody p={3}>
                <VStack spacing={2}>
                  <Icon as={FaBrain} color="blue.600" boxSize={4} />
                  <Text fontSize="sm" fontWeight="semibold" color="blue.800">
                    AI Analysis
                  </Text>
                  <Text fontSize="xs" color="blue.700" textAlign="center">
                    Automatic report interpretation
                  </Text>
                </VStack>
              </CardBody>
            </Card>
            
            <Card variant="holographic">
              <CardBody p={3}>
                <VStack spacing={2}>
                  <Icon as={FaShieldAlt} color="green.600" boxSize={4} />
                  <Text fontSize="sm" fontWeight="semibold" color="green.800">
                    HIPAA Compliant
                  </Text>
                  <Text fontSize="xs" color="green.700" textAlign="center">
                    Bank-level encryption security
                  </Text>
                </VStack>
              </CardBody>
            </Card>
            
            <Card variant="holographic">
              <CardBody p={3}>
                <VStack spacing={2}>
                  <Icon as={FaChartLine} color="purple.600" boxSize={4} />
                  <Text fontSize="sm" fontWeight="semibold" color="purple.800">
                    Health Trends
                  </Text>
                  <Text fontSize="xs" color="purple.700" textAlign="center">
                    Track your health over time
                  </Text>
                </VStack>
              </CardBody>
            </Card>
          </SimpleGrid>
                </VStack>
              </TabPanel>

              {/* Blockchain Records Tab */}
              {isBlockchainEnabled && (
                <TabPanel p={0}>
                  <VStack spacing={4} align="stretch">
                    <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                      <CardBody p={3}>
                        <VStack spacing={3} align="stretch">
                          <HStack justify="space-between">
                            <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                              Blockchain Records ({blockchainRecords.length})
                            </Text>
                            <HStack spacing={2}>
                              <Badge colorScheme="blue" variant="solid" fontSize="xs">
                                <Icon as={FaCube} mr={1} />
                                Secured
                              </Badge>
                              {blockchainLoading && <Spinner size="sm" />}
                            </HStack>
                          </HStack>
                          
                          {blockchainRecords.length === 0 ? (
                            <Box textAlign="center" py={8}>
                              <Icon as={FaCube} color="gray.400" boxSize={12} mb={4} />
                              <Text fontSize="sm" color="gray.600" mb={2}>
                                No blockchain records found
                              </Text>
                              <Text fontSize="xs" color="gray.500">
                                Upload reports to secure them on the blockchain
                              </Text>
                            </Box>
                          ) : (
                            <VStack spacing={2} align="stretch">
                              {blockchainRecords.map((record) => (
                                <Card
                                  key={record.record_id}
                                  size="sm"
                                  variant="outline"
                                  bg="blue.50"
                                  borderColor="blue.200"
                                >
                                  <CardBody p={3}>
                                    <VStack spacing={2} align="stretch">
                                      <HStack justify="space-between">
                                        <Text fontSize="sm" fontWeight="medium" color="blue.800">
                                          {record.record_type.charAt(0).toUpperCase() + record.record_type.slice(1)} Record
                                        </Text>
                                        <Badge colorScheme="blue" variant="solid" fontSize="xs">
                                          Block #{record.block_index}
                                        </Badge>
                                      </HStack>
                                      
                                      <HStack spacing={4} fontSize="xs" color="blue.600">
                                        <HStack spacing={1}>
                                          <Icon as={FaClock} />
                                          <Text>{new Date(record.timestamp).toLocaleDateString()}</Text>
                                        </HStack>
                                        <HStack spacing={1}>
                                          <Icon as={FaUserMd} />
                                          <Text>{record.provider_id}</Text>
                                        </HStack>
                                        <HStack spacing={1}>
                                          <Icon as={FaLock} />
                                          <Text>{record.consent_level}</Text>
                                        </HStack>
                                      </HStack>
                                      
                                      <HStack spacing={2}>
                                        <Tooltip label={record.verification_hash}>
                                          <Tag size="sm" colorScheme="blue" variant="subtle">
                                            <TagLeftIcon as={FaFingerprint} />
                                            <TagLabel>Verified</TagLabel>
                                          </Tag>
                                        </Tooltip>
                                        <Tag size="sm" colorScheme="green" variant="subtle">
                                          <TagLeftIcon as={FaShieldAlt} />
                                          <TagLabel>HIPAA Compliant</TagLabel>
                                        </Tag>
                                      </HStack>
                                    </VStack>
                                  </CardBody>
                                </Card>
                              ))}
                            </VStack>
                          )}
                        </VStack>
                      </CardBody>
                    </Card>
                  </VStack>
                </TabPanel>
              )}

              {/* Consent Management Tab */}
              <TabPanel p={0}>
                <VStack spacing={4} align="stretch">
                  <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                    <CardBody p={3}>
                      <VStack spacing={3} align="stretch">
                        <HStack justify="space-between">
                          <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                            Active Consents ({consentRecords.filter(c => c.status === 'active').length})
                          </Text>
                          <Badge colorScheme="green" variant="solid" fontSize="xs">
                            <Icon as={FaCheckCircle} mr={1} />
                            Managed
                          </Badge>
                        </HStack>
                        
                        <VStack spacing={2} align="stretch">
                          {consentRecords.map((consent) => (
                            <Card
                              key={consent.consent_id}
                              size="sm"
                              variant="outline"
                              bg={consent.status === 'active' ? 'green.50' : 'gray.50'}
                              borderColor={consent.status === 'active' ? 'green.200' : 'gray.200'}
                            >
                              <CardBody p={3}>
                                <VStack spacing={2} align="stretch">
                                  <HStack justify="space-between">
                                    <Text fontSize="sm" fontWeight="medium" color={consent.status === 'active' ? 'green.800' : 'gray.600'}>
                                      {consent.provider_id}
                                    </Text>
                                    <Badge 
                                      colorScheme={consent.status === 'active' ? 'green' : 'gray'} 
                                      variant="solid" 
                                      fontSize="xs"
                                    >
                                      {consent.status}
                                    </Badge>
                                  </HStack>
                                  
                                  <HStack spacing={4} fontSize="xs" color={consent.status === 'active' ? 'green.600' : 'gray.500'}>
                                    <HStack spacing={1}>
                                      <Icon as={FaClock} />
                                      <Text>Expires: {new Date(consent.expiry_date).toLocaleDateString()}</Text>
                                    </HStack>
                                    <HStack spacing={1}>
                                      <Icon as={FaGlobe} />
                                      <Text>{consent.consent_type}</Text>
                                    </HStack>
                                  </HStack>
                                  
                                  <HStack spacing={1} flexWrap="wrap">
                                    <Text fontSize="xs" color="gray.600">Access:</Text>
                                    {consent.scope.map((scope, index) => (
                                      <Tag key={index} size="sm" colorScheme="blue" variant="subtle">
                                        {scope}
                                      </Tag>
                                    ))}
                                  </HStack>
                                </VStack>
                              </CardBody>
                            </Card>
                          ))}
                        </VStack>
                      </VStack>
                    </CardBody>
                  </Card>
                </VStack>
              </TabPanel>
            </TabPanels>
          </Tabs>
        </VStack>
      </Container>

      {/* Report Detail Modal */}
      <Modal isOpen={isOpen} onClose={onClose} size="md">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader fontSize="sm">
            <HStack spacing={2}>
                              <Icon as={FaFileAlt} color="primary.500" />
              <Text>{selectedReport?.name}</Text>
            </HStack>
          </ModalHeader>
          <ModalCloseButton size="sm" />
          <ModalBody pb={4}>
            {selectedReport && (
              <VStack spacing={3} align="stretch">
                <Card variant="outline">
                  <CardBody p={3}>
                    <VStack spacing={2} align="stretch">
                      <HStack justify="space-between">
                        <Text fontSize="xs" color="gray.600">Type:</Text>
                        <Badge size="sm" colorScheme="gray" variant="subtle">
                          {selectedReport.type}
                        </Badge>
                      </HStack>
                      <HStack justify="space-between">
                        <Text fontSize="xs" color="gray.600">Date:</Text>
                        <Text fontSize="xs" fontWeight="medium">{selectedReport.date}</Text>
                      </HStack>
                      <HStack justify="space-between">
                        <Text fontSize="xs" color="gray.600">Size:</Text>
                        <Text fontSize="xs" fontWeight="medium">{selectedReport.size}</Text>
                      </HStack>
                      {selectedReport.doctor && (
                        <HStack justify="space-between">
                          <Text fontSize="xs" color="gray.600">Doctor:</Text>
                          <Text fontSize="xs" fontWeight="medium">{selectedReport.doctor}</Text>
                        </HStack>
                      )}
                    </VStack>
                  </CardBody>
                </Card>
                
                {selectedReport.summary && (
                  <Card variant="holographic">
                    <CardBody p={3}>
                      <VStack spacing={2} align="stretch">
                        <HStack spacing={2}>
                          <Icon as={FaUserMd} color="blue.600" boxSize={4} />
                          <Text fontSize="sm" fontWeight="semibold" color="blue.800">
                            AI Summary
                          </Text>
                        </HStack>
                        <Text fontSize="xs" color="blue.700">
                          {selectedReport.summary}
                        </Text>
                      </VStack>
                    </CardBody>
                  </Card>
                )}
                
                <HStack spacing={2}>
                  <Button size="sm" variant="outline" leftIcon={<FaDownload />} flex={1}>
                    Download
                  </Button>
                  <Button size="sm" colorScheme="primary" leftIcon={<FaEye />} flex={1}>
                    View Full Report
                  </Button>
                </HStack>
              </VStack>
            )}
          </ModalBody>
        </ModalContent>
      </Modal>
    </Box>
  );
};
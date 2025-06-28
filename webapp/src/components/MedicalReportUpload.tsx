import React, { useState, useRef } from 'react';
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
  Progress,
  Image,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Grid,
  GridItem,
  Flex,
  Spinner,
  useColorModeValue,
  Divider,
} from '@chakra-ui/react';
import {
  FaCamera,
  FaImage,
  FaFileUpload,
  FaTimes,
  FaCheck,
  FaExclamationTriangle,
  FaHeartbeat,
  FaThermometerHalf,
  FaInfo,
  FaFileMedical,
  FaFileAlt,
  FaXRay,
  FaHeart,
  FaTint,
  FaSyringe,
} from 'react-icons/fa';
import { MedicalReport, ReportType } from '../types';
import { FileService } from '../services/fileService';

interface MedicalReportUploadProps {
  onReportAnalyzed: (report: MedicalReport) => void;
}

const reportTypes = [
  {
    type: 'blood' as ReportType,
    name: 'Blood Report',
    icon: <FaTint />,
    description: 'Complete blood count, hemoglobin, glucose, cholesterol, etc.',
  },
  {
    type: 'urine' as ReportType,
    name: 'Urine Report',
    icon: <FaTint />,
    description: 'Urine analysis, protein, glucose, ketones, etc.',
  },
  {
    type: 'sugar' as ReportType,
    name: 'Sugar Report',
    icon: <FaSyringe />,
    description: 'Blood glucose, HbA1c, insulin levels, etc.',
  },
  {
    type: 'xray' as ReportType,
    name: 'X-Ray Report',
    icon: <FaXRay />,
    description: 'Chest X-ray, bone X-ray, dental X-ray, etc.',
  },
  {
    type: 'ecg' as ReportType,
    name: 'ECG Report',
    icon: <FaHeart />,
    description: 'Electrocardiogram, heart rhythm analysis, etc.',
  },
  {
    type: 'document' as ReportType,
    name: 'Medical Document',
    icon: <FaFileMedical />,
    description: 'PDF reports, DOCX files, medical certificates, etc.',
  },
];

export const MedicalReportUpload: React.FC<MedicalReportUploadProps> = ({ onReportAnalyzed }) => {
  const [selectedReportType, setSelectedReportType] = useState<ReportType>('blood');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [analyzedReport, setAnalyzedReport] = useState<MedicalReport | null>(null);
  const [previewImage, setPreviewImage] = useState<string | null>(null);
  
  const fileInputRef = useRef<HTMLInputElement>(null);
  const cameraInputRef = useRef<HTMLInputElement>(null);
  const toast = useToast();
  
  const { isOpen: isPreviewOpen, onOpen: onPreviewOpen, onClose: onPreviewClose } = useDisclosure();
  const { isOpen: isReportOpen, onOpen: onReportOpen, onClose: onReportClose } = useDisclosure();
  
  const fileService = new FileService();

  const handleFileSelect = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    await processFile(file);
  };

  const handleCameraCapture = async () => {
    try {
      const file = await fileService.captureReportFromCamera(selectedReportType);
      if (file) {
        await processFile(file);
      }
    } catch (error) {
      toast({
        title: 'Camera Error',
        description: 'Failed to capture image from camera.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const handleGallerySelect = async () => {
    try {
      const file = await fileService.selectReportFromGallery(selectedReportType);
      if (file) {
        await processFile(file);
      }
    } catch (error) {
      toast({
        title: 'Gallery Error',
        description: 'Failed to select image from gallery.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const processFile = async (file: File) => {
    // Validate file
    const validation = fileService.validateFile(file);
    if (!validation.valid) {
      toast({
        title: 'Invalid File',
        description: validation.error,
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    // Show preview
    if (file.type.startsWith('image/')) {
      // Handle image files
      const reader = new FileReader();
      reader.onload = (e: ProgressEvent<FileReader>) => {
        try {
          const result = e.target?.result;
          if (result && typeof result === 'string') {
            setPreviewImage(result);
            onPreviewOpen();
          }
        } catch (error) {
          console.error('Error reading file:', error);
          toast({
            title: 'File Read Error',
            description: 'Failed to read the selected file.',
            status: 'error',
            duration: 3000,
            isClosable: true,
          });
        }
      };
      
      reader.onerror = () => {
        toast({
          title: 'File Read Error',
          description: 'Failed to read the selected file.',
          status: 'error',
          duration: 3000,
          isClosable: true,
        });
      };

      try {
        reader.readAsDataURL(file);
      } catch (error) {
        console.error('Error starting file read:', error);
        toast({
          title: 'File Read Error',
          description: 'Failed to process the selected file.',
          status: 'error',
          duration: 3000,
          isClosable: true,
        });
        return;
      }
    } else {
      // Handle document files (PDF, DOCX)
      setPreviewImage('document'); // Use a special identifier for documents
      onPreviewOpen();
    }

    // Start upload and analysis
    setIsUploading(true);
    setUploadProgress(0);

    try {
      // Simulate progress
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + 10;
        });
      }, 200);

      // Analyze report based on type
      let report: MedicalReport;
      switch (selectedReportType) {
        case 'blood':
          report = await fileService.analyzeBloodReport(file);
          break;
        case 'urine':
          report = await fileService.analyzeUrineReport(file);
          break;
        case 'sugar':
          report = await fileService.analyzeSugarReport(file);
          break;
        case 'xray':
          report = await fileService.analyzeXRay(file);
          break;
        case 'ecg':
          report = await fileService.analyzeECG(file);
          break;
        case 'document':
          report = await fileService.analyzeMedicalReport(file, selectedReportType);
          break;
        default:
          report = await fileService.analyzeMedicalReport(file, selectedReportType);
      }

      clearInterval(progressInterval);
      setUploadProgress(100);

      setAnalyzedReport(report);
      onReportAnalyzed(report);
      
      toast({
        title: 'Analysis Complete',
        description: 'Medical report has been analyzed successfully.',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });

      onPreviewClose();
      onReportOpen();

    } catch (error) {
      toast({
        title: 'Analysis Failed',
        description: 'Failed to analyze medical report. Please try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsUploading(false);
      setUploadProgress(0);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'normal': return 'green';
      case 'mild': return 'yellow';
      case 'moderate': return 'orange';
      case 'severe': return 'red';
      case 'critical': return 'red';
      default: return 'gray';
    }
  };

  const getUrgencyColor = (urgency: string) => {
    switch (urgency) {
      case 'routine': return 'green';
      case 'soon': return 'yellow';
      case 'urgent': return 'orange';
      case 'emergency': return 'red';
      default: return 'gray';
    }
  };

  return (
    <Box>
      {/* Report Type Selection */}
      <Card mb={4}>
        <CardHeader>
          <Heading size="md">Select Report Type</Heading>
        </CardHeader>
        <CardBody>
          <HStack spacing={4} wrap="wrap">
            {reportTypes.map((reportType) => (
              <Button
                key={reportType.type}
                variant={selectedReportType === reportType.type ? 'solid' : 'outline'}
                colorScheme="blue"
                leftIcon={reportType.icon}
                onClick={() => setSelectedReportType(reportType.type)}
                size="lg"
              >
                {reportType.name}
              </Button>
            ))}
          </HStack>
          <Text mt={2} color="gray.600">
            {reportTypes.find(rt => rt.type === selectedReportType)?.description}
          </Text>
        </CardBody>
      </Card>

      {/* Upload Options */}
      <Card>
        <CardHeader>
          <Heading size="md">Upload {reportTypes.find(rt => rt.type === selectedReportType)?.name}</Heading>
        </CardHeader>
        <CardBody>
          <VStack spacing={4}>
            <HStack spacing={4} w="full">
              <Button
                leftIcon={<FaCamera />}
                colorScheme="blue"
                onClick={handleCameraCapture}
                isLoading={isUploading}
                flex={1}
                isDisabled={selectedReportType === 'document'}
              >
                {selectedReportType === 'document' ? 'Scan Doc' : 'Camera'}
              </Button>
              <Button
                leftIcon={<FaImage />}
                colorScheme="green"
                onClick={handleGallerySelect}
                isLoading={isUploading}
                flex={1}
              >
                {selectedReportType === 'document' ? 'Select Doc' : 'Gallery'}
              </Button>
              <Button
                leftIcon={<FaFileUpload />}
                colorScheme="purple"
                onClick={() => fileInputRef.current?.click()}
                isLoading={isUploading}
                flex={1}
              >
                {selectedReportType === 'document' ? 'Upload File' : 'File'}
              </Button>
            </HStack>

            <input
              ref={fileInputRef}
              type="file"
              accept="image/*,.pdf,.docx"
              onChange={handleFileSelect}
              style={{ display: 'none' }}
            />

            {isUploading && (
              <Box w="full">
                <Text mb={2}>Analyzing report...</Text>
                <Progress value={uploadProgress} colorScheme="blue" size="lg" />
                <Text mt={2} fontSize="sm" color="gray.600">
                  {uploadProgress}% complete
                </Text>
              </Box>
            )}
          </VStack>
        </CardBody>
      </Card>

      {/* Preview Modal */}
      <Modal isOpen={isPreviewOpen} onClose={onPreviewClose} size="lg">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader>Preview Report</ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={6}>
            {previewImage && (
              <VStack spacing={4}>
                {previewImage === 'document' ? (
                  <Box 
                    p={6} 
                    border="2px dashed" 
                    borderColor="gray.300" 
                    borderRadius="md"
                    textAlign="center"
                    bg="gray.50"
                  >
                    <FaFileMedical size={48} color="#4A5568" />
                    <Text mt={2} fontSize="lg" fontWeight="bold">
                      Document File
                    </Text>
                    <Text fontSize="sm" color="gray.600">
                      PDF or DOCX document ready for analysis
                    </Text>
                  </Box>
                ) : previewImage.startsWith('data:image/') ? (
                  <Image src={previewImage} alt="Report Preview" maxH="400px" objectFit="contain" />
                ) : (
                  <Box 
                    p={6} 
                    border="2px dashed" 
                    borderColor="gray.300" 
                    borderRadius="md"
                    textAlign="center"
                    bg="gray.50"
                  >
                    <FaFileMedical size={48} color="#4A5568" />
                    <Text mt={2} fontSize="lg" fontWeight="bold">
                      Document File
                    </Text>
                    <Text fontSize="sm" color="gray.600">
                      PDF or DOCX document ready for analysis
                    </Text>
                  </Box>
                )}
                <Text fontSize="sm" color="gray.600">
                  Analyzing {reportTypes.find(rt => rt.type === selectedReportType)?.name}...
                </Text>
                <Spinner size="lg" color="blue.500" />
              </VStack>
            )}
          </ModalBody>
        </ModalContent>
      </Modal>

      {/* Analysis Results Modal */}
      <Modal isOpen={isReportOpen} onClose={onReportClose} size="xl">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader>Analysis Results</ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={6}>
            {analyzedReport && (
              <VStack spacing={6} align="stretch">
                {/* Report Header */}
                <HStack justify="space-between">
                  <VStack align="start" spacing={1}>
                    <Heading size="md">{analyzedReport.reportType.toUpperCase()} Report</Heading>
                    <Text color="gray.600">{analyzedReport.fileName}</Text>
                  </VStack>
                  <VStack align="end" spacing={1}>
                    <Badge colorScheme={getSeverityColor(analyzedReport.analysis.severity)} size="lg">
                      {analyzedReport.analysis.severity.toUpperCase()}
                    </Badge>
                    <Badge colorScheme={getUrgencyColor(analyzedReport.urgencyLevel)}>
                      {analyzedReport.urgencyLevel.toUpperCase()}
                    </Badge>
                  </VStack>
                </HStack>

                <Divider />

                {/* AI Interpretation */}
                <Box>
                  <Heading size="sm" mb={3}>AI Interpretation</Heading>
                  <Text bg="blue.50" p={4} borderRadius="md" borderLeft="4px solid" borderColor="blue.500">
                    {analyzedReport.aiInterpretation}
                  </Text>
                </Box>

                {/* Key Findings */}
                <Box>
                  <Heading size="sm" mb={3}>Key Findings</Heading>
                  <VStack spacing={2} align="stretch">
                    {analyzedReport.analysis.abnormalValues.length > 0 ? (
                      analyzedReport.analysis.abnormalValues.map((value, index) => (
                        <Alert key={index} status="warning">
                          <AlertIcon />
                          <Text>{value}</Text>
                        </Alert>
                      ))
                    ) : (
                      <Alert status="success">
                        <AlertIcon />
                        <Text>All values are within normal range</Text>
                      </Alert>
                    )}
                  </VStack>
                </Box>

                {/* Recommendations */}
                <Box>
                  <Heading size="sm" mb={3}>Recommendations</Heading>
                  <VStack spacing={2} align="stretch">
                    {analyzedReport.analysis.recommendations.map((rec, index) => (
                      <HStack key={index} spacing={3}>
                        <FaCheck color="green" />
                        <Text>{rec}</Text>
                      </HStack>
                    ))}
                  </VStack>
                </Box>

                {/* Next Steps */}
                <Box>
                  <Heading size="sm" mb={3}>Next Steps</Heading>
                  <VStack spacing={2} align="stretch">
                    {analyzedReport.nextSteps.map((step, index) => (
                      <HStack key={index} spacing={3}>
                        <FaInfo color="blue" />
                        <Text>{step}</Text>
                      </HStack>
                    ))}
                  </VStack>
                </Box>

                {/* Doctor Consultation Alert */}
                {analyzedReport.requiresDoctorConsultation && (
                  <Alert status="warning">
                    <AlertIcon />
                    <Box>
                      <AlertTitle>Doctor Consultation Recommended</AlertTitle>
                      <AlertDescription>
                        Based on the analysis, we recommend consulting with a healthcare professional.
                      </AlertDescription>
                    </Box>
                  </Alert>
                )}

                {/* Confidence Score */}
                <Box>
                  <Text fontSize="sm" color="gray.600">
                    Analysis Confidence: {Math.round(analyzedReport.analysis.confidence * 100)}%
                  </Text>
                </Box>
              </VStack>
            )}
          </ModalBody>
        </ModalContent>
      </Modal>
    </Box>
  );
}; 
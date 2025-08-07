import React, { useState, useRef } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Button,
  Input,
  Textarea,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Badge,
  Progress,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Grid,
  GridItem,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  useColorModeValue,
  Spinner,
  Icon,
  Flex,
  Divider,
  List,
  ListItem,
  ListIcon,
  Image,
  useToast,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
} from '@chakra-ui/react';
import {
  FiUpload,
  FiFileText,
  FiImage,
  FiDatabase,
  FiCpu,
  FiEye,
  FiActivity,
  FiCheckCircle,
  FiAlertCircle,
  FiInfo,
  FiZap,
  FiShield,
  FiTrendingUp,
  FiArrowLeft,
  FiPlus,
} from 'react-icons/fi';
import { EnhancedMultimodalService } from '../services/enhancedMultimodalService';

interface EnhancedMultimodalAIProps {
  onBack: () => void;
}

const EnhancedMultimodalAI: React.FC<EnhancedMultimodalAIProps> = ({ onBack }) => {
  const [activeTab, setActiveTab] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Multimodal Fusion State
  const [textData, setTextData] = useState('');
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [structuredData, setStructuredData] = useState<Record<string, any>>({});
  const [fusionResult, setFusionResult] = useState<any>(null);
  
  // Explainability State
  const [explanationResult, setExplanationResult] = useState<any>(null);
  
  // Clinical Decision Support State
  const [patientData, setPatientData] = useState<Record<string, any>>({});
  const [clinicalResult, setClinicalResult] = useState<any>(null);
  
  // Edge AI State
  const [edgeInputData, setEdgeInputData] = useState<Record<string, any>>({});
  const [edgeResult, setEdgeResult] = useState<any>(null);
  
  const fileInputRef = useRef<HTMLInputElement>(null);
  const toast = useToast();
  const service = new EnhancedMultimodalService();
  
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');

  const handleImageUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedImage(file);
      const reader = new FileReader();
      reader.onload = (e) => {
        setImagePreview(e.target?.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleFuseModalities = async () => {
    if (!textData && !selectedImage && Object.keys(structuredData).length === 0) {
      toast({
        title: 'No data provided',
        description: 'Please provide at least one type of data (text, image, or structured data)',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      let imageArray: number[][] | undefined;
      if (selectedImage) {
        imageArray = await service.imageToArray(selectedImage);
      }

      const request = {
        text_data: textData || undefined,
        image_data: imageArray,
        structured_data: Object.keys(structuredData).length > 0 ? structuredData : undefined,
      };

      const result = await service.fuseModalities(request);
      setFusionResult(result);
      
      toast({
        title: 'Multimodal fusion completed',
        description: `Prediction: ${result.prediction} (${(result.confidence * 100).toFixed(1)}% confidence)`,
        status: 'success',
        duration: 5000,
        isClosable: true,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
      toast({
        title: 'Error',
        description: err instanceof Error ? err.message : 'An error occurred',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleExplainMultimodal = async () => {
    if (!fusionResult) {
      toast({
        title: 'No fusion result',
        description: 'Please run multimodal fusion first',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const result = await service.explainMultimodal({ fused_result: fusionResult });
      setExplanationResult(result);
      
      toast({
        title: 'Explanation generated',
        description: 'Cross-modal explanations and uncertainty analysis completed',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
      toast({
        title: 'Error',
        description: err instanceof Error ? err.message : 'An error occurred',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleClinicalDecisionSupport = async () => {
    if (Object.keys(patientData).length === 0) {
      toast({
        title: 'No patient data',
        description: 'Please provide patient data for clinical decision support',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const result = await service.getClinicalDecisionSupport({ patient_data: patientData });
      setClinicalResult(result);
      
      toast({
        title: 'Clinical decision support completed',
        description: `${result.recommendations.length} recommendations generated`,
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
      toast({
        title: 'Error',
        description: err instanceof Error ? err.message : 'An error occurred',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleEdgeInfer = async () => {
    if (Object.keys(edgeInputData).length === 0) {
      toast({
        title: 'No input data',
        description: 'Please provide input data for edge AI inference',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const result = await service.edgeInfer({ input_data: edgeInputData });
      setEdgeResult(result);
      
      toast({
        title: 'Edge AI inference completed',
        description: `Prediction: ${result.prediction} (${(result.confidence * 100).toFixed(1)}% confidence)`,
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
      toast({
        title: 'Error',
        description: err instanceof Error ? err.message : 'An error occurred',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const addStructuredDataField = () => {
    const newKey = `field_${Object.keys(structuredData).length + 1}`;
    setStructuredData(prev => ({ ...prev, [newKey]: '' }));
  };

  const updateStructuredData = (key: string, value: string) => {
    setStructuredData(prev => ({ ...prev, [key]: value }));
  };

  const removeStructuredDataField = (key: string) => {
    setStructuredData(prev => {
      const newData = { ...prev };
      delete newData[key];
      return newData;
    });
  };

  return (
    <Box p={6} bg={bgColor} borderRadius="lg" border="1px" borderColor={borderColor}>
      <VStack spacing={6} align="stretch">
        <Box>
          <HStack justify="space-between" align="center" mb={4}>
            <Button leftIcon={<FiArrowLeft />} onClick={onBack} colorScheme="gray" variant="ghost">
              Back
            </Button>
            <Heading size="lg" mb={2}>
              <Icon as={FiCpu} mr={2} />
              Enhanced Multimodal AI
            </Heading>
          </HStack>
          <Text color="gray.600">
            Advanced AI capabilities for multimodal fusion, explainability, clinical decision support, and edge AI
          </Text>
        </Box>

        {error && (
          <Alert status="error">
            <AlertIcon />
            <AlertTitle>Error!</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        <Tabs index={activeTab} onChange={setActiveTab} variant="enclosed">
          <TabList>
            <Tab>
              <Icon as={FiCpu} mr={2} />
              Multimodal Fusion
            </Tab>
            <Tab>
              <Icon as={FiEye} mr={2} />
              Explainability
            </Tab>
            <Tab>
              <Icon as={FiActivity} mr={2} />
              Clinical Decision
            </Tab>
            <Tab>
              <Icon as={FiZap} mr={2} />
              Edge AI
            </Tab>
          </TabList>

          <TabPanels>
            {/* Multimodal Fusion Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Grid templateColumns="repeat(auto-fit, minmax(300px, 1fr))" gap={6}>
                  {/* Text Input */}
                  <Card>
                    <CardHeader>
                      <Heading size="md">
                        <Icon as={FiFileText} mr={2} />
                        Text Data
                      </Heading>
                    </CardHeader>
                    <CardBody>
                      <Textarea
                        placeholder="Enter medical text, symptoms, or clinical notes..."
                        value={textData}
                        onChange={(e) => setTextData(e.target.value)}
                        rows={6}
                      />
                    </CardBody>
                  </Card>

                  {/* Image Input */}
                  <Card>
                    <CardHeader>
                      <Heading size="md">
                        <Icon as={FiImage} mr={2} />
                        Image Data
                      </Heading>
                    </CardHeader>
                    <CardBody>
                      <VStack spacing={4}>
                        <Button
                          leftIcon={<FiUpload />}
                          onClick={() => fileInputRef.current?.click()}
                          colorScheme="blue"
                          variant="outline"
                        >
                          Upload Medical Image
                        </Button>
                        <input
                          ref={fileInputRef}
                          type="file"
                          accept="image/*"
                          onChange={handleImageUpload}
                          style={{ display: 'none' }}
                        />
                        {imagePreview && (
                          <Image
                            src={imagePreview}
                            alt="Preview"
                            maxH="200px"
                            borderRadius="md"
                          />
                        )}
                      </VStack>
                    </CardBody>
                  </Card>

                  {/* Structured Data */}
                  <Card>
                    <CardHeader>
                      <Heading size="md">
                        <Icon as={FiDatabase} mr={2} />
                        Structured Data
                      </Heading>
                    </CardHeader>
                    <CardBody>
                      <VStack spacing={3} align="stretch">
                        {Object.entries(structuredData).map(([key, value]) => (
                          <HStack key={key}>
                            <Input
                              placeholder="Field name"
                              value={key}
                              onChange={(e) => {
                                const newData = { ...structuredData };
                                delete newData[key];
                                newData[e.target.value] = value;
                                setStructuredData(newData);
                              }}
                              size="sm"
                            />
                            <Input
                              placeholder="Value"
                              value={value}
                              onChange={(e) => updateStructuredData(key, e.target.value)}
                              size="sm"
                            />
                            <Button
                              size="sm"
                              colorScheme="red"
                              variant="ghost"
                              onClick={() => removeStructuredDataField(key)}
                            >
                              ×
                            </Button>
                          </HStack>
                        ))}
                        <Button
                          size="sm"
                          leftIcon={<FiPlus />}
                          onClick={addStructuredDataField}
                          variant="outline"
                        >
                          Add Field
                        </Button>
                      </VStack>
                    </CardBody>
                  </Card>
                </Grid>

                <Button
                  colorScheme="blue"
                  size="lg"
                  onClick={handleFuseModalities}
                  isLoading={isLoading}
                  loadingText="Fusing Modalities..."
                  leftIcon={<FiCpu />}
                >
                  Fuse Modalities
                </Button>

                {fusionResult && (
                  <Card>
                    <CardHeader>
                      <Heading size="md">Fusion Results</Heading>
                    </CardHeader>
                    <CardBody>
                      <VStack spacing={4} align="stretch">
                        <HStack justify="space-between">
                          <Text fontWeight="bold">Prediction:</Text>
                          <Badge colorScheme="green" fontSize="md">
                            {fusionResult.prediction}
                          </Badge>
                        </HStack>
                        
                        <Box>
                          <Text fontWeight="bold" mb={2}>Confidence:</Text>
                          <Progress
                            value={fusionResult.confidence * 100}
                            colorScheme="blue"
                            size="lg"
                          />
                          <Text fontSize="sm" mt={1}>
                            {(fusionResult.confidence * 100).toFixed(1)}%
                          </Text>
                        </Box>

                        <Box>
                          <Text fontWeight="bold" mb={2}>Modality Contributions:</Text>
                          <Grid templateColumns="repeat(3, 1fr)" gap={4}>
                            <Stat>
                              <StatLabel>Text</StatLabel>
                              <StatNumber>{(fusionResult.modality_contributions.text * 100).toFixed(1)}%</StatNumber>
                            </Stat>
                            <Stat>
                              <StatLabel>Image</StatLabel>
                              <StatNumber>{(fusionResult.modality_contributions.image * 100).toFixed(1)}%</StatNumber>
                            </Stat>
                            <Stat>
                              <StatLabel>Structured</StatLabel>
                              <StatNumber>{(fusionResult.modality_contributions.structured * 100).toFixed(1)}%</StatNumber>
                            </Stat>
                          </Grid>
                        </Box>

                        <Box>
                          <Text fontWeight="bold" mb={2}>Details:</Text>
                          <Text>{fusionResult.details}</Text>
                        </Box>
                      </VStack>
                    </CardBody>
                  </Card>
                )}
              </VStack>
            </TabPanel>

            {/* Explainability Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Alert status="info">
                  <AlertIcon />
                  <AlertTitle>Explainability</AlertTitle>
                  <AlertDescription>
                    Generate cross-modal explanations and uncertainty quantification for multimodal predictions.
                  </AlertDescription>
                </Alert>

                <Button
                  colorScheme="purple"
                  onClick={handleExplainMultimodal}
                  isLoading={isLoading}
                  loadingText="Generating Explanations..."
                  leftIcon={<FiEye />}
                  isDisabled={!fusionResult}
                >
                  Explain Multimodal Result
                </Button>

                {explanationResult && (
                  <Card>
                    <CardHeader>
                      <Heading size="md">Explanation Results</Heading>
                    </CardHeader>
                    <CardBody>
                      <VStack spacing={4} align="stretch">
                        <Box>
                          <Text fontWeight="bold" mb={2}>Uncertainty:</Text>
                          <Progress
                            value={explanationResult.uncertainty * 100}
                            colorScheme="orange"
                            size="lg"
                          />
                          <Text fontSize="sm" mt={1}>
                            {(explanationResult.uncertainty * 100).toFixed(1)}%
                          </Text>
                        </Box>

                        <Box>
                          <Text fontWeight="bold" mb={2}>Modality Explanations:</Text>
                          <Accordion allowToggle>
                            <AccordionItem>
                              <AccordionButton>
                                <Box flex="1" textAlign="left">
                                  <Icon as={FiFileText} mr={2} />
                                  Text Explanation
                                </Box>
                                <AccordionIcon />
                              </AccordionButton>
                              <AccordionPanel>
                                <Text>{explanationResult.explanations.text}</Text>
                              </AccordionPanel>
                            </AccordionItem>
                            <AccordionItem>
                              <AccordionButton>
                                <Box flex="1" textAlign="left">
                                  <Icon as={FiImage} mr={2} />
                                  Image Explanation
                                </Box>
                                <AccordionIcon />
                              </AccordionButton>
                              <AccordionPanel>
                                <Text>{explanationResult.explanations.image}</Text>
                              </AccordionPanel>
                            </AccordionItem>
                            <AccordionItem>
                              <AccordionButton>
                                <Box flex="1" textAlign="left">
                                  <Icon as={FiDatabase} mr={2} />
                                  Structured Data Explanation
                                </Box>
                                <AccordionIcon />
                              </AccordionButton>
                              <AccordionPanel>
                                <Text>{explanationResult.explanations.structured}</Text>
                              </AccordionPanel>
                            </AccordionItem>
                          </Accordion>
                        </Box>

                        <Box>
                          <Text fontWeight="bold" mb={2}>Global Explanation:</Text>
                          <Text>{explanationResult.global_explanation}</Text>
                        </Box>
                      </VStack>
                    </CardBody>
                  </Card>
                )}
              </VStack>
            </TabPanel>

            {/* Clinical Decision Support Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Alert status="info">
                  <AlertIcon />
                  <AlertTitle>Clinical Decision Support</AlertTitle>
                  <AlertDescription>
                    Get guideline-based recommendations, differential diagnoses, and next steps based on patient data.
                  </AlertDescription>
                </Alert>

                <Card>
                  <CardHeader>
                    <Heading size="md">Patient Data</Heading>
                  </CardHeader>
                  <CardBody>
                    <VStack spacing={4} align="stretch">
                      <HStack>
                        <Input
                          placeholder="Age"
                          value={patientData.age || ''}
                          onChange={(e) => setPatientData(prev => ({ ...prev, age: e.target.value }))}
                        />
                        <Input
                          placeholder="Gender"
                          value={patientData.gender || ''}
                          onChange={(e) => setPatientData(prev => ({ ...prev, gender: e.target.value }))}
                        />
                      </HStack>
                      <Textarea
                        placeholder="Symptoms, medical history, current medications..."
                        value={patientData.symptoms || ''}
                        onChange={(e) => setPatientData(prev => ({ ...prev, symptoms: e.target.value }))}
                        rows={4}
                      />
                      <Textarea
                        placeholder="Lab results, vital signs, other clinical data..."
                        value={patientData.clinicalData || ''}
                        onChange={(e) => setPatientData(prev => ({ ...prev, clinicalData: e.target.value }))}
                        rows={4}
                      />
                    </VStack>
                  </CardBody>
                </Card>

                <Button
                  colorScheme="teal"
                  onClick={handleClinicalDecisionSupport}
                  isLoading={isLoading}
                  loadingText="Generating Recommendations..."
                  leftIcon={<FiActivity />}
                >
                  Get Clinical Decision Support
                </Button>

                {clinicalResult && (
                  <Card>
                    <CardHeader>
                      <Heading size="md">Clinical Recommendations</Heading>
                    </CardHeader>
                    <CardBody>
                      <VStack spacing={4} align="stretch">
                        <Box>
                          <Text fontWeight="bold" mb={2}>Recommendations:</Text>
                          <List spacing={2}>
                            {clinicalResult.recommendations.map((rec: string, index: number) => (
                              <ListItem key={index}>
                                <ListIcon as={FiCheckCircle} color="green.500" />
                                {rec}
                              </ListItem>
                            ))}
                          </List>
                        </Box>

                        <Divider />

                        <Box>
                          <Text fontWeight="bold" mb={2}>Differential Diagnosis:</Text>
                          <List spacing={2}>
                            {clinicalResult.differential_diagnosis.map((diag: string, index: number) => (
                              <ListItem key={index}>
                                <ListIcon as={FiAlertCircle} color="orange.500" />
                                {diag}
                              </ListItem>
                            ))}
                          </List>
                        </Box>

                        <Divider />

                        <Box>
                          <Text fontWeight="bold" mb={2}>Next Steps:</Text>
                          <List spacing={2}>
                            {clinicalResult.next_steps.map((step: string, index: number) => (
                              <ListItem key={index}>
                                <ListIcon as={FiInfo} color="blue.500" />
                                {step}
                              </ListItem>
                            ))}
                          </List>
                        </Box>
                      </VStack>
                    </CardBody>
                  </Card>
                )}
              </VStack>
            </TabPanel>

            {/* Edge AI Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Alert status="info">
                  <AlertIcon />
                  <AlertTitle>Edge AI</AlertTitle>
                  <AlertDescription>
                    Perform lightweight, privacy-preserving inference for triage and symptom analysis.
                  </AlertDescription>
                </Alert>

                <Card>
                  <CardHeader>
                    <Heading size="md">Input Data</Heading>
                  </CardHeader>
                  <CardBody>
                    <VStack spacing={4} align="stretch">
                      <Textarea
                        placeholder="Enter symptoms or health data for edge AI analysis..."
                        value={edgeInputData.symptoms || ''}
                        onChange={(e) => setEdgeInputData(prev => ({ ...prev, symptoms: e.target.value }))}
                        rows={4}
                      />
                      <HStack>
                        <Input
                          placeholder="Age"
                          value={edgeInputData.age || ''}
                          onChange={(e) => setEdgeInputData(prev => ({ ...prev, age: e.target.value }))}
                        />
                        <Input
                          placeholder="Temperature"
                          value={edgeInputData.temperature || ''}
                          onChange={(e) => setEdgeInputData(prev => ({ ...prev, temperature: e.target.value }))}
                        />
                        <Input
                          placeholder="Heart Rate"
                          value={edgeInputData.heartRate || ''}
                          onChange={(e) => setEdgeInputData(prev => ({ ...prev, heartRate: e.target.value }))}
                        />
                      </HStack>
                    </VStack>
                  </CardBody>
                </Card>

                <Button
                  colorScheme="green"
                  onClick={handleEdgeInfer}
                  isLoading={isLoading}
                  loadingText="Performing Edge Inference..."
                  leftIcon={<FiZap />}
                >
                  Run Edge AI Inference
                </Button>

                {edgeResult && (
                  <Card>
                    <CardHeader>
                      <Heading size="md">Edge AI Results</Heading>
                    </CardHeader>
                    <CardBody>
                      <VStack spacing={4} align="stretch">
                        <HStack justify="space-between">
                          <Text fontWeight="bold">Prediction:</Text>
                          <Badge colorScheme="green" fontSize="md">
                            {edgeResult.prediction}
                          </Badge>
                        </HStack>
                        
                        <Box>
                          <Text fontWeight="bold" mb={2}>Confidence:</Text>
                          <Progress
                            value={edgeResult.confidence * 100}
                            colorScheme="green"
                            size="lg"
                          />
                          <Text fontSize="sm" mt={1}>
                            {(edgeResult.confidence * 100).toFixed(1)}%
                          </Text>
                        </Box>

                        <HStack justify="space-between">
                          <Text fontWeight="bold">Mode:</Text>
                          <Badge colorScheme="blue" fontSize="md">
                            {edgeResult.mode}
                          </Badge>
                        </HStack>
                      </VStack>
                    </CardBody>
                  </Card>
                )}
              </VStack>
            </TabPanel>
          </TabPanels>
        </Tabs>
      </VStack>
    </Box>
  );
};

export default EnhancedMultimodalAI; 
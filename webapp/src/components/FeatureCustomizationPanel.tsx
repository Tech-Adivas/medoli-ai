import React, { useState } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Heading,
  Button,
  useColorModeValue,
  Container,
  Badge,
  Icon,
  useToast,
  Grid,
  Card,
  CardBody,
  CardHeader,
  Progress,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Switch,
  FormControl,
  FormLabel,
  Select,
  Input,
  Textarea,
  NumberInput,
  NumberInputField,
  NumberInputStepper,
  NumberIncrementStepper,
  NumberDecrementStepper,
  Slider,
  SliderTrack,
  SliderFilledTrack,
  SliderThumb,
  SliderMark,
  Checkbox,
  CheckboxGroup,
  Radio,
  RadioGroup,
  Stack,
  Divider,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
} from '@chakra-ui/react';
import { motion } from 'framer-motion';
import { FiSettings, FiSave, FiRefreshCw, FiDownload, FiUpload, FiArrowLeft, FiCpu, FiDatabase, FiGlobe, FiShield, FiZap } from 'react-icons/fi';
import { FaBrain, FaBookOpen, FaUserMd } from 'react-icons/fa';

interface CustomizationConfig {
  // RAG System Customizations
  rag: {
    processingMode: 'standard' | 'advanced' | 'expert';
    realTimeProcessing: boolean;
    showConfidence: boolean;
    maxSources: number;
    confidenceThreshold: number;
    modelVersion: string;
    enableKnowledgeGraph: boolean;
    enableEvidenceChain: boolean;
    customPrompt: string;
    sourceTypes: string[];
    languages: string[];
  };
  
  // Document Processor Customizations
  document: {
    processingMode: 'standard' | 'advanced' | 'expert';
    preserveLayout: boolean;
    autoLanguageDetection: boolean;
    primaryLanguage: string;
    targetLanguage: string;
    enableTranslation: boolean;
    ocrAccuracy: number;
    layoutPreservationLevel: number;
    supportedFormats: string[];
    exportFormats: string[];
    customLanguages: string[];
  };
  
  // Speaker Identification Customizations
  speaker: {
    processingMode: 'standard' | 'advanced' | 'expert';
    autoLanguageDetection: boolean;
    enableTranslation: boolean;
    sourceLanguage: string;
    targetLanguage: string;
    speakerConfidenceThreshold: number;
    enableSentimentAnalysis: boolean;
    enableAgeGenderDetection: boolean;
    maxSpeakers: number;
    audioQuality: 'low' | 'medium' | 'high';
    customLanguages: string[];
  };
  
  // Global Settings
  global: {
    theme: 'light' | 'dark' | 'auto';
    language: string;
    performanceMode: 'balanced' | 'speed' | 'accuracy';
    enableAnimations: boolean;
    enableNotifications: boolean;
    autoSave: boolean;
    dataRetention: number;
  };
}

interface FeatureCustomizationPanelProps {
  onBackToDashboard?: () => void;
  onSaveConfig?: (config: CustomizationConfig) => void;
  initialConfig?: CustomizationConfig;
}

const FeatureCustomizationPanel: React.FC<FeatureCustomizationPanelProps> = ({ 
  onBackToDashboard, 
  onSaveConfig,
  initialConfig 
}) => {
  const [config, setConfig] = useState<CustomizationConfig>(initialConfig || {
    rag: {
      processingMode: 'advanced',
      realTimeProcessing: false,
      showConfidence: true,
      maxSources: 10,
      confidenceThreshold: 0.8,
      modelVersion: 'Medoli-Advanced-RAG-v2.1',
      enableKnowledgeGraph: true,
      enableEvidenceChain: true,
      customPrompt: 'Analyze the following medical query with comprehensive evidence-based reasoning:',
      sourceTypes: ['pdf', 'docx', 'web', 'database'],
      languages: ['en', 'hi', 'bn', 'te', 'ta', 'mr', 'gu', 'kn', 'ml', 'pa', 'or', 'as', 'ur', 'ar', 'zh', 'ja', 'ko', 'fr', 'de', 'es']
    },
    document: {
      processingMode: 'advanced',
      preserveLayout: true,
      autoLanguageDetection: true,
      primaryLanguage: 'auto',
      targetLanguage: 'en',
      enableTranslation: true,
      ocrAccuracy: 0.95,
      layoutPreservationLevel: 0.9,
      supportedFormats: ['pdf', 'docx', 'jpg', 'jpeg', 'png', 'tiff', 'bmp'],
      exportFormats: ['json', 'markdown', 'txt', 'csv'],
      customLanguages: ['en', 'hi', 'bn', 'te', 'ta', 'mr', 'gu', 'kn', 'ml', 'pa', 'or', 'as', 'ur', 'ar', 'zh', 'ja', 'ko', 'fr', 'de', 'es']
    },
    speaker: {
      processingMode: 'advanced',
      autoLanguageDetection: true,
      enableTranslation: true,
      sourceLanguage: 'auto',
      targetLanguage: 'en',
      speakerConfidenceThreshold: 0.85,
      enableSentimentAnalysis: true,
      enableAgeGenderDetection: true,
      maxSpeakers: 5,
      audioQuality: 'high',
      customLanguages: ['en', 'hi', 'bn', 'te', 'ta', 'mr', 'gu', 'kn', 'ml', 'pa', 'or', 'as', 'ur', 'ar', 'zh', 'ja', 'ko', 'fr', 'de', 'es']
    },
    global: {
      theme: 'auto',
      language: 'en',
      performanceMode: 'balanced',
      enableAnimations: true,
      enableNotifications: true,
      autoSave: true,
      dataRetention: 30
    }
  });

  const [activeTab, setActiveTab] = useState(0);
  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);
  
  const toast = useToast();
  const bgColor = useColorModeValue('white', 'gray.800');
  const cardBg = useColorModeValue('white', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'white');
  const accentColor = useColorModeValue('purple.500', 'purple.300');

  const supportedLanguages = [
    { code: 'en', name: 'English' },
    { code: 'hi', name: 'Hindi' },
    { code: 'bn', name: 'Bengali' },
    { code: 'te', name: 'Telugu' },
    { code: 'ta', name: 'Tamil' },
    { code: 'mr', name: 'Marathi' },
    { code: 'gu', name: 'Gujarati' },
    { code: 'kn', name: 'Kannada' },
    { code: 'ml', name: 'Malayalam' },
    { code: 'pa', name: 'Punjabi' },
    { code: 'or', name: 'Odia' },
    { code: 'as', name: 'Assamese' },
    { code: 'ur', name: 'Urdu' },
    { code: 'ar', name: 'Arabic' },
    { code: 'zh', name: 'Chinese' },
    { code: 'ja', name: 'Japanese' },
    { code: 'ko', name: 'Korean' },
    { code: 'fr', name: 'French' },
    { code: 'de', name: 'German' },
    { code: 'es', name: 'Spanish' },
  ];

  const updateConfig = (section: keyof CustomizationConfig, key: string, value: any) => {
    setConfig(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        [key]: value
      }
    }));
    setHasUnsavedChanges(true);
  };

  const handleSave = () => {
    onSaveConfig?.(config);
    setHasUnsavedChanges(false);
    toast({
      title: 'Configuration Saved',
      description: 'Your customization settings have been saved successfully.',
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  const handleReset = () => {
    setConfig(initialConfig || config);
    setHasUnsavedChanges(false);
    toast({
      title: 'Configuration Reset',
      description: 'Settings have been reset to default values.',
      status: 'info',
      duration: 3000,
      isClosable: true,
    });
  };

  const exportConfig = () => {
    const configBlob = new Blob([JSON.stringify(config, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(configBlob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'medoli-feature-config.json';
    a.click();
    URL.revokeObjectURL(url);
    
    toast({
      title: 'Configuration Exported',
      description: 'Your configuration has been exported as JSON file.',
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  return (
    <Box minH="100vh" bg={bgColor} position="relative" overflow="hidden">
      {/* Animated Background */}
      <Box position="absolute" top="0" left="0" right="0" bottom="0" opacity="0.05" zIndex="0">
        <motion.div
          animate={{
            background: [
              'radial-gradient(circle at 20% 80%, rgba(147, 51, 234, 0.1) 0%, transparent 50%)',
              'radial-gradient(circle at 80% 20%, rgba(59, 130, 246, 0.1) 0%, transparent 50%)',
              'radial-gradient(circle at 40% 40%, rgba(34, 197, 94, 0.1) 0%, transparent 50%)',
            ],
          }}
          transition={{ duration: 10, repeat: Infinity, ease: 'easeInOut' }}
          style={{ width: '100%', height: '100%' }}
        />
      </Box>

      <Container maxW="7xl" py={8} position="relative" zIndex="1">
        {/* Navigation Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <HStack justify="space-between" mb={6}>
            <Button
              leftIcon={<Icon as={FiArrowLeft} />}
              variant="outline"
              onClick={onBackToDashboard}
              _hover={{ bg: 'purple.50' }}
            >
              Back to Dashboard
            </Button>
            <HStack spacing={3}>
              {hasUnsavedChanges && (
                <Badge colorScheme="orange" variant="subtle">
                  Unsaved Changes
                </Badge>
              )}
              <Badge colorScheme="purple" variant="subtle" px={3} py={1} borderRadius="full">
                Feature Customization
              </Badge>
            </HStack>
          </HStack>
        </motion.div>

        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <VStack spacing={6} mb={8}>
            <HStack spacing={4}>
              <Icon as={FiSettings} boxSize={8} color={accentColor} />
              <Heading size="2xl" color={textColor} fontWeight="bold">
                Advanced Feature Customization
              </Heading>
            </HStack>
            <Text fontSize="lg" color="gray.600" textAlign="center" maxW="2xl">
              Tailor all three problem statement features to your specific requirements with advanced configuration options
            </Text>
          </VStack>
        </motion.div>

        {/* Action Buttons */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
        >
          <Card mb={6} bg={cardBg}>
            <CardBody>
              <HStack justify="space-between" spacing={4}>
                <HStack spacing={3}>
                  <Button
                    colorScheme="purple"
                    leftIcon={<Icon as={FiSave} />}
                    onClick={handleSave}
                    isDisabled={!hasUnsavedChanges}
                  >
                    Save Configuration
                  </Button>
                  <Button
                    variant="outline"
                    leftIcon={<Icon as={FiRefreshCw} />}
                    onClick={handleReset}
                  >
                    Reset to Default
                  </Button>
                </HStack>
                <HStack spacing={3}>
                  <Button
                    variant="outline"
                    leftIcon={<Icon as={FiDownload} />}
                    onClick={exportConfig}
                  >
                    Export Config
                  </Button>
                  <Button
                    variant="outline"
                    leftIcon={<Icon as={FiUpload} />}
                  >
                    Import Config
                  </Button>
                </HStack>
              </HStack>
            </CardBody>
          </Card>
        </motion.div>

        {/* Main Configuration Tabs */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
        >
          <Card bg={cardBg}>
            <CardBody>
              <Tabs variant="enclosed" colorScheme="purple" index={activeTab} onChange={setActiveTab}>
                <TabList>
                  <Tab>
                    <HStack spacing={2}>
                      <Icon as={FaBrain} />
                      <Text>RAG System (PS-4)</Text>
                    </HStack>
                  </Tab>
                  <Tab>
                    <HStack spacing={2}>
                      <Icon as={FaBookOpen} />
                      <Text>Document Processor (PS-5)</Text>
                    </HStack>
                  </Tab>
                  <Tab>
                    <HStack spacing={2}>
                      <Icon as={FaUserMd} />
                      <Text>Speaker Identification (PS-6)</Text>
                    </HStack>
                  </Tab>
                  <Tab>
                    <HStack spacing={2}>
                      <Icon as={FiSettings} />
                      <Text>Global Settings</Text>
                    </HStack>
                  </Tab>
                </TabList>
                
                <TabPanels>
                  {/* RAG System Configuration */}
                  <TabPanel>
                    <VStack spacing={6} align="stretch">
                      <Heading size="md">Advanced RAG System Customization</Heading>
                      
                      <Grid templateColumns="repeat(auto-fit, minmax(300px, 1fr))" gap={6}>
                        {/* Processing Mode */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiCpu} />
                              <Text fontWeight="semibold">Processing Configuration</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl>
                                <FormLabel>Processing Mode</FormLabel>
                                <Select
                                  value={config.rag.processingMode}
                                  onChange={(e) => updateConfig('rag', 'processingMode', e.target.value)}
                                >
                                  <option value="standard">Standard Analysis</option>
                                  <option value="advanced">Advanced Correlation</option>
                                  <option value="expert">Expert Deep Dive</option>
                                </Select>
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Real-time Processing</FormLabel>
                                <Switch
                                  isChecked={config.rag.realTimeProcessing}
                                  onChange={(e) => updateConfig('rag', 'realTimeProcessing', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Show Confidence Scores</FormLabel>
                                <Switch
                                  isChecked={config.rag.showConfidence}
                                  onChange={(e) => updateConfig('rag', 'showConfidence', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>

                        {/* Performance Settings */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiZap} />
                              <Text fontWeight="semibold">Performance Settings</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl>
                                <FormLabel>Maximum Sources</FormLabel>
                                <NumberInput
                                  value={config.rag.maxSources}
                                  onChange={(_, value) => updateConfig('rag', 'maxSources', value)}
                                  min={1}
                                  max={50}
                                >
                                  <NumberInputField />
                                  <NumberInputStepper>
                                    <NumberIncrementStepper />
                                    <NumberDecrementStepper />
                                  </NumberInputStepper>
                                </NumberInput>
                              </FormControl>
                              
                              <FormControl>
                                <FormLabel>Confidence Threshold: {config.rag.confidenceThreshold}</FormLabel>
                                <Slider
                                  value={config.rag.confidenceThreshold}
                                  onChange={(value) => updateConfig('rag', 'confidenceThreshold', value)}
                                  min={0.1}
                                  max={1}
                                  step={0.05}
                                >
                                  <SliderTrack>
                                    <SliderFilledTrack />
                                  </SliderTrack>
                                  <SliderThumb />
                                </Slider>
                              </FormControl>
                              
                              <FormControl>
                                <FormLabel>Model Version</FormLabel>
                                <Select
                                  value={config.rag.modelVersion}
                                  onChange={(e) => updateConfig('rag', 'modelVersion', e.target.value)}
                                >
                                  <option value="Medoli-Advanced-RAG-v2.1">Medoli Advanced RAG v2.1</option>
                                  <option value="Medoli-Expert-RAG-v2.2">Medoli Expert RAG v2.2</option>
                                  <option value="Medoli-Research-RAG-v3.0">Medoli Research RAG v3.0</option>
                                </Select>
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>

                        {/* Advanced Features */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiDatabase} />
                              <Text fontWeight="semibold">Advanced Features</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Enable Knowledge Graph</FormLabel>
                                <Switch
                                  isChecked={config.rag.enableKnowledgeGraph}
                                  onChange={(e) => updateConfig('rag', 'enableKnowledgeGraph', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Enable Evidence Chain</FormLabel>
                                <Switch
                                  isChecked={config.rag.enableEvidenceChain}
                                  onChange={(e) => updateConfig('rag', 'enableEvidenceChain', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                              
                              <FormControl>
                                <FormLabel>Custom Prompt</FormLabel>
                                <Textarea
                                  value={config.rag.customPrompt}
                                  onChange={(e) => updateConfig('rag', 'customPrompt', e.target.value)}
                                  placeholder="Enter custom prompt for RAG analysis..."
                                  rows={3}
                                />
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>
                      </Grid>
                    </VStack>
                  </TabPanel>

                  {/* Document Processor Configuration */}
                  <TabPanel>
                    <VStack spacing={6} align="stretch">
                      <Heading size="md">Multilingual Document Processor Customization</Heading>
                      
                      <Grid templateColumns="repeat(auto-fit, minmax(300px, 1fr))" gap={6}>
                        {/* Processing Settings */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiCpu} />
                              <Text fontWeight="semibold">Processing Settings</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl>
                                <FormLabel>Processing Mode</FormLabel>
                                <Select
                                  value={config.document.processingMode}
                                  onChange={(e) => updateConfig('document', 'processingMode', e.target.value)}
                                >
                                  <option value="standard">Standard OCR</option>
                                  <option value="advanced">Advanced Layout</option>
                                  <option value="expert">Expert Analysis</option>
                                </Select>
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Preserve Layout</FormLabel>
                                <Switch
                                  isChecked={config.document.preserveLayout}
                                  onChange={(e) => updateConfig('document', 'preserveLayout', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Auto Language Detection</FormLabel>
                                <Switch
                                  isChecked={config.document.autoLanguageDetection}
                                  onChange={(e) => updateConfig('document', 'autoLanguageDetection', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>

                        {/* Language Settings */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiGlobe} />
                              <Text fontWeight="semibold">Language Settings</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl>
                                <FormLabel>Primary Language</FormLabel>
                                <Select
                                  value={config.document.primaryLanguage}
                                  onChange={(e) => updateConfig('document', 'primaryLanguage', e.target.value)}
                                >
                                  <option value="auto">Auto Detect</option>
                                  {supportedLanguages.map(lang => (
                                    <option key={lang.code} value={lang.code}>
                                      {lang.name}
                                    </option>
                                  ))}
                                </Select>
                              </FormControl>
                              
                              <FormControl>
                                <FormLabel>Target Language</FormLabel>
                                <Select
                                  value={config.document.targetLanguage}
                                  onChange={(e) => updateConfig('document', 'targetLanguage', e.target.value)}
                                >
                                  {supportedLanguages.map(lang => (
                                    <option key={lang.code} value={lang.code}>
                                      {lang.name}
                                    </option>
                                  ))}
                                </Select>
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Enable Translation</FormLabel>
                                <Switch
                                  isChecked={config.document.enableTranslation}
                                  onChange={(e) => updateConfig('document', 'enableTranslation', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>

                        {/* Quality Settings */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiZap} />
                              <Text fontWeight="semibold">Quality Settings</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl>
                                <FormLabel>OCR Accuracy: {config.document.ocrAccuracy}</FormLabel>
                                <Slider
                                  value={config.document.ocrAccuracy}
                                  onChange={(value) => updateConfig('document', 'ocrAccuracy', value)}
                                  min={0.5}
                                  max={1}
                                  step={0.05}
                                >
                                  <SliderTrack>
                                    <SliderFilledTrack />
                                  </SliderTrack>
                                  <SliderThumb />
                                </Slider>
                              </FormControl>
                              
                              <FormControl>
                                <FormLabel>Layout Preservation: {config.document.layoutPreservationLevel}</FormLabel>
                                <Slider
                                  value={config.document.layoutPreservationLevel}
                                  onChange={(value) => updateConfig('document', 'layoutPreservationLevel', value)}
                                  min={0.1}
                                  max={1}
                                  step={0.1}
                                >
                                  <SliderTrack>
                                    <SliderFilledTrack />
                                  </SliderTrack>
                                  <SliderThumb />
                                </Slider>
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>
                      </Grid>
                    </VStack>
                  </TabPanel>

                  {/* Speaker Identification Configuration */}
                  <TabPanel>
                    <VStack spacing={6} align="stretch">
                      <Heading size="md">Speaker Identification Customization</Heading>
                      
                      <Grid templateColumns="repeat(auto-fit, minmax(300px, 1fr))" gap={6}>
                        {/* Processing Settings */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiCpu} />
                              <Text fontWeight="semibold">Processing Settings</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl>
                                <FormLabel>Processing Mode</FormLabel>
                                <Select
                                  value={config.speaker.processingMode}
                                  onChange={(e) => updateConfig('speaker', 'processingMode', e.target.value)}
                                >
                                  <option value="standard">Standard Analysis</option>
                                  <option value="advanced">Advanced Diarization</option>
                                  <option value="expert">Expert Verification</option>
                                </Select>
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Auto Language Detection</FormLabel>
                                <Switch
                                  isChecked={config.speaker.autoLanguageDetection}
                                  onChange={(e) => updateConfig('speaker', 'autoLanguageDetection', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Enable Translation</FormLabel>
                                <Switch
                                  isChecked={config.speaker.enableTranslation}
                                  onChange={(e) => updateConfig('speaker', 'enableTranslation', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>

                        {/* Advanced Features */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiZap} />
                              <Text fontWeight="semibold">Advanced Features</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Enable Sentiment Analysis</FormLabel>
                                <Switch
                                  isChecked={config.speaker.enableSentimentAnalysis}
                                  onChange={(e) => updateConfig('speaker', 'enableSentimentAnalysis', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Enable Age/Gender Detection</FormLabel>
                                <Switch
                                  isChecked={config.speaker.enableAgeGenderDetection}
                                  onChange={(e) => updateConfig('speaker', 'enableAgeGenderDetection', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                              
                              <FormControl>
                                <FormLabel>Maximum Speakers</FormLabel>
                                <NumberInput
                                  value={config.speaker.maxSpeakers}
                                  onChange={(_, value) => updateConfig('speaker', 'maxSpeakers', value)}
                                  min={1}
                                  max={10}
                                >
                                  <NumberInputField />
                                  <NumberInputStepper>
                                    <NumberIncrementStepper />
                                    <NumberDecrementStepper />
                                  </NumberInputStepper>
                                </NumberInput>
                              </FormControl>
                              
                              <FormControl>
                                <FormLabel>Audio Quality</FormLabel>
                                <RadioGroup
                                  value={config.speaker.audioQuality}
                                  onChange={(value) => updateConfig('speaker', 'audioQuality', value)}
                                >
                                  <Stack direction="row">
                                    <Radio value="low">Low</Radio>
                                    <Radio value="medium">Medium</Radio>
                                    <Radio value="high">High</Radio>
                                  </Stack>
                                </RadioGroup>
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>

                        {/* Quality Settings */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiShield} />
                              <Text fontWeight="semibold">Quality Settings</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl>
                                <FormLabel>Speaker Confidence Threshold: {config.speaker.speakerConfidenceThreshold}</FormLabel>
                                <Slider
                                  value={config.speaker.speakerConfidenceThreshold}
                                  onChange={(value) => updateConfig('speaker', 'speakerConfidenceThreshold', value)}
                                  min={0.1}
                                  max={1}
                                  step={0.05}
                                >
                                  <SliderTrack>
                                    <SliderFilledTrack />
                                  </SliderTrack>
                                  <SliderThumb />
                                </Slider>
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>
                      </Grid>
                    </VStack>
                  </TabPanel>

                  {/* Global Settings */}
                  <TabPanel>
                    <VStack spacing={6} align="stretch">
                      <Heading size="md">Global Application Settings</Heading>
                      
                      <Grid templateColumns="repeat(auto-fit, minmax(300px, 1fr))" gap={6}>
                        {/* Interface Settings */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiSettings} />
                              <Text fontWeight="semibold">Interface Settings</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl>
                                <FormLabel>Theme</FormLabel>
                                <RadioGroup
                                  value={config.global.theme}
                                  onChange={(value) => updateConfig('global', 'theme', value)}
                                >
                                  <Stack direction="row">
                                    <Radio value="light">Light</Radio>
                                    <Radio value="dark">Dark</Radio>
                                    <Radio value="auto">Auto</Radio>
                                  </Stack>
                                </RadioGroup>
                              </FormControl>
                              
                              <FormControl>
                                <FormLabel>Language</FormLabel>
                                <Select
                                  value={config.global.language}
                                  onChange={(e) => updateConfig('global', 'language', e.target.value)}
                                >
                                  {supportedLanguages.map(lang => (
                                    <option key={lang.code} value={lang.code}>
                                      {lang.name}
                                    </option>
                                  ))}
                                </Select>
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Enable Animations</FormLabel>
                                <Switch
                                  isChecked={config.global.enableAnimations}
                                  onChange={(e) => updateConfig('global', 'enableAnimations', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>

                        {/* Performance Settings */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiZap} />
                              <Text fontWeight="semibold">Performance Settings</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl>
                                <FormLabel>Performance Mode</FormLabel>
                                <RadioGroup
                                  value={config.global.performanceMode}
                                  onChange={(value) => updateConfig('global', 'performanceMode', value)}
                                >
                                  <Stack direction="row">
                                    <Radio value="balanced">Balanced</Radio>
                                    <Radio value="speed">Speed</Radio>
                                    <Radio value="accuracy">Accuracy</Radio>
                                  </Stack>
                                </RadioGroup>
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Enable Notifications</FormLabel>
                                <Switch
                                  isChecked={config.global.enableNotifications}
                                  onChange={(e) => updateConfig('global', 'enableNotifications', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                              
                              <FormControl display="flex" alignItems="center">
                                <FormLabel mb="0">Auto Save</FormLabel>
                                <Switch
                                  isChecked={config.global.autoSave}
                                  onChange={(e) => updateConfig('global', 'autoSave', e.target.checked)}
                                  colorScheme="purple"
                                />
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>

                        {/* Data Settings */}
                        <Card variant="outline">
                          <CardHeader>
                            <HStack spacing={2}>
                              <Icon as={FiDatabase} />
                              <Text fontWeight="semibold">Data Settings</Text>
                            </HStack>
                          </CardHeader>
                          <CardBody>
                            <VStack spacing={4} align="stretch">
                              <FormControl>
                                <FormLabel>Data Retention (days)</FormLabel>
                                <NumberInput
                                  value={config.global.dataRetention}
                                  onChange={(_, value) => updateConfig('global', 'dataRetention', value)}
                                  min={1}
                                  max={365}
                                >
                                  <NumberInputField />
                                  <NumberInputStepper>
                                    <NumberIncrementStepper />
                                    <NumberDecrementStepper />
                                  </NumberInputStepper>
                                </NumberInput>
                              </FormControl>
                            </VStack>
                          </CardBody>
                        </Card>
                      </Grid>
                    </VStack>
                  </TabPanel>
                </TabPanels>
              </Tabs>
            </CardBody>
          </Card>
        </motion.div>
      </Container>
    </Box>
  );
};

export default FeatureCustomizationPanel; 
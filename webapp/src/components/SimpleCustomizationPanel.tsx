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
  Switch,
  FormControl,
  FormLabel,
  Select,
  Input,
  NumberInput,
  NumberInputField,
  NumberInputStepper,
  NumberIncrementStepper,
  NumberDecrementStepper,
  Slider,
  SliderTrack,
  SliderFilledTrack,
  SliderThumb,
  Checkbox,
  CheckboxGroup,
  Stack,
  Divider,
} from '@chakra-ui/react';
import { motion } from 'framer-motion';
import { FiSettings, FiSave, FiRefreshCw, FiArrowLeft } from 'react-icons/fi';
import { FaBrain, FaBookOpen, FaUserMd } from 'react-icons/fa';

interface CustomizationConfig {
  // RAG System
  ragProcessingMode: 'standard' | 'advanced' | 'expert';
  ragRealTime: boolean;
  ragMaxSources: number;
  ragConfidenceThreshold: number;
  
  // Document Processor
  docProcessingMode: 'standard' | 'advanced' | 'expert';
  docPreserveLayout: boolean;
  docAutoLanguageDetection: boolean;
  docOcrAccuracy: number;
  
  // Speaker Identification
  speakerProcessingMode: 'standard' | 'advanced' | 'expert';
  speakerAutoLanguageDetection: boolean;
  speakerEnableTranslation: boolean;
  speakerMaxSpeakers: number;
  speakerConfidenceThreshold: number;
  
  // Global
  theme: 'light' | 'dark' | 'auto';
  performanceMode: 'balanced' | 'speed' | 'accuracy';
  enableAnimations: boolean;
}

interface SimpleCustomizationPanelProps {
  onBackToDashboard?: () => void;
  onSaveConfig?: (config: CustomizationConfig) => void;
}

const SimpleCustomizationPanel: React.FC<SimpleCustomizationPanelProps> = ({ 
  onBackToDashboard, 
  onSaveConfig 
}) => {
  const [config, setConfig] = useState<CustomizationConfig>({
    ragProcessingMode: 'advanced',
    ragRealTime: false,
    ragMaxSources: 10,
    ragConfidenceThreshold: 0.8,
    docProcessingMode: 'advanced',
    docPreserveLayout: true,
    docAutoLanguageDetection: true,
    docOcrAccuracy: 0.95,
    speakerProcessingMode: 'advanced',
    speakerAutoLanguageDetection: true,
    speakerEnableTranslation: true,
    speakerMaxSpeakers: 5,
    speakerConfidenceThreshold: 0.85,
    theme: 'auto',
    performanceMode: 'balanced',
    enableAnimations: true,
  });

  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);
  
  const toast = useToast();
  const bgColor = useColorModeValue('white', 'gray.800');
  const cardBg = useColorModeValue('white', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'white');
  const accentColor = useColorModeValue('purple.500', 'purple.300');

  const updateConfig = (key: keyof CustomizationConfig, value: any) => {
    setConfig(prev => ({ ...prev, [key]: value }));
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
    setConfig({
      ragProcessingMode: 'advanced',
      ragRealTime: false,
      ragMaxSources: 10,
      ragConfidenceThreshold: 0.8,
      docProcessingMode: 'advanced',
      docPreserveLayout: true,
      docAutoLanguageDetection: true,
      docOcrAccuracy: 0.95,
      speakerProcessingMode: 'advanced',
      speakerAutoLanguageDetection: true,
      speakerEnableTranslation: true,
      speakerMaxSpeakers: 5,
      speakerConfidenceThreshold: 0.85,
      theme: 'auto',
      performanceMode: 'balanced',
      enableAnimations: true,
    });
    setHasUnsavedChanges(false);
    toast({
      title: 'Configuration Reset',
      description: 'Settings have been reset to default values.',
      status: 'info',
      duration: 3000,
      isClosable: true,
    });
  };

  return (
    <Box minH="100vh" bg={bgColor} position="relative" overflow="hidden">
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
                Feature Customization Panel
              </Heading>
            </HStack>
            <Text fontSize="lg" color="gray.600" textAlign="center" maxW="2xl">
              Tailor all three problem statement features to your specific requirements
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
              </HStack>
            </CardBody>
          </Card>
        </motion.div>

        {/* Configuration Sections */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
        >
          <Grid templateColumns="repeat(auto-fit, minmax(400px, 1fr))" gap={6}>
            
            {/* RAG System Configuration */}
            <Card bg={cardBg}>
              <CardHeader>
                <HStack spacing={3}>
                  <Icon as={FaBrain} color="blue.500" />
                  <VStack align="start" spacing={1}>
                    <Heading size="md">Advanced RAG System (PS-4)</Heading>
                    <Text fontSize="sm" color="gray.500">Retrieval Augmented Generation</Text>
                  </VStack>
                </HStack>
              </CardHeader>
              <CardBody>
                <VStack spacing={4} align="stretch">
                  <FormControl>
                    <FormLabel>Processing Mode</FormLabel>
                    <Select
                      value={config.ragProcessingMode}
                      onChange={(e) => updateConfig('ragProcessingMode', e.target.value)}
                    >
                      <option value="standard">Standard Analysis</option>
                      <option value="advanced">Advanced Correlation</option>
                      <option value="expert">Expert Deep Dive</option>
                    </Select>
                  </FormControl>
                  
                  <FormControl display="flex" alignItems="center">
                    <FormLabel mb="0">Real-time Processing</FormLabel>
                    <Switch
                      isChecked={config.ragRealTime}
                      onChange={(e) => updateConfig('ragRealTime', e.target.checked)}
                      colorScheme="blue"
                    />
                  </FormControl>
                  
                  <FormControl>
                    <FormLabel>Maximum Sources: {config.ragMaxSources}</FormLabel>
                    <NumberInput
                      value={config.ragMaxSources}
                      onChange={(_, value) => updateConfig('ragMaxSources', value)}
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
                    <FormLabel>Confidence Threshold: {config.ragConfidenceThreshold}</FormLabel>
                    <Slider
                      value={config.ragConfidenceThreshold}
                      onChange={(value) => updateConfig('ragConfidenceThreshold', value)}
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

            {/* Document Processor Configuration */}
            <Card bg={cardBg}>
              <CardHeader>
                <HStack spacing={3}>
                  <Icon as={FaBookOpen} color="green.500" />
                  <VStack align="start" spacing={1}>
                    <Heading size="md">Document Processor (PS-5)</Heading>
                    <Text fontSize="sm" color="gray.500">Multi-lingual Document Understanding</Text>
                  </VStack>
                </HStack>
              </CardHeader>
              <CardBody>
                <VStack spacing={4} align="stretch">
                  <FormControl>
                    <FormLabel>Processing Mode</FormLabel>
                    <Select
                      value={config.docProcessingMode}
                      onChange={(e) => updateConfig('docProcessingMode', e.target.value)}
                    >
                      <option value="standard">Standard OCR</option>
                      <option value="advanced">Advanced Layout</option>
                      <option value="expert">Expert Analysis</option>
                    </Select>
                  </FormControl>
                  
                  <FormControl display="flex" alignItems="center">
                    <FormLabel mb="0">Preserve Layout</FormLabel>
                    <Switch
                      isChecked={config.docPreserveLayout}
                      onChange={(e) => updateConfig('docPreserveLayout', e.target.checked)}
                      colorScheme="green"
                    />
                  </FormControl>
                  
                  <FormControl display="flex" alignItems="center">
                    <FormLabel mb="0">Auto Language Detection</FormLabel>
                    <Switch
                      isChecked={config.docAutoLanguageDetection}
                      onChange={(e) => updateConfig('docAutoLanguageDetection', e.target.checked)}
                      colorScheme="green"
                    />
                  </FormControl>
                  
                  <FormControl>
                    <FormLabel>OCR Accuracy: {config.docOcrAccuracy}</FormLabel>
                    <Slider
                      value={config.docOcrAccuracy}
                      onChange={(value) => updateConfig('docOcrAccuracy', value)}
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
                </VStack>
              </CardBody>
            </Card>

            {/* Speaker Identification Configuration */}
            <Card bg={cardBg}>
              <CardHeader>
                <HStack spacing={3}>
                  <Icon as={FaUserMd} color="purple.500" />
                  <VStack align="start" spacing={1}>
                    <Heading size="md">Speaker Identification (PS-6)</Heading>
                    <Text fontSize="sm" color="gray.500">Language Agnostic Speaker Diarization</Text>
                  </VStack>
                </HStack>
              </CardHeader>
              <CardBody>
                <VStack spacing={4} align="stretch">
                  <FormControl>
                    <FormLabel>Processing Mode</FormLabel>
                    <Select
                      value={config.speakerProcessingMode}
                      onChange={(e) => updateConfig('speakerProcessingMode', e.target.value)}
                    >
                      <option value="standard">Standard Analysis</option>
                      <option value="advanced">Advanced Diarization</option>
                      <option value="expert">Expert Verification</option>
                    </Select>
                  </FormControl>
                  
                  <FormControl display="flex" alignItems="center">
                    <FormLabel mb="0">Auto Language Detection</FormLabel>
                    <Switch
                      isChecked={config.speakerAutoLanguageDetection}
                      onChange={(e) => updateConfig('speakerAutoLanguageDetection', e.target.checked)}
                      colorScheme="purple"
                    />
                  </FormControl>
                  
                  <FormControl display="flex" alignItems="center">
                    <FormLabel mb="0">Enable Translation</FormLabel>
                    <Switch
                      isChecked={config.speakerEnableTranslation}
                      onChange={(e) => updateConfig('speakerEnableTranslation', e.target.checked)}
                      colorScheme="purple"
                    />
                  </FormControl>
                  
                  <FormControl>
                    <FormLabel>Maximum Speakers: {config.speakerMaxSpeakers}</FormLabel>
                    <NumberInput
                      value={config.speakerMaxSpeakers}
                      onChange={(_, value) => updateConfig('speakerMaxSpeakers', value)}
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
                    <FormLabel>Speaker Confidence: {config.speakerConfidenceThreshold}</FormLabel>
                    <Slider
                      value={config.speakerConfidenceThreshold}
                      onChange={(value) => updateConfig('speakerConfidenceThreshold', value)}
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

            {/* Global Settings */}
            <Card bg={cardBg}>
              <CardHeader>
                <HStack spacing={3}>
                  <Icon as={FiSettings} color="gray.500" />
                  <VStack align="start" spacing={1}>
                    <Heading size="md">Global Settings</Heading>
                    <Text fontSize="sm" color="gray.500">Application-wide Configuration</Text>
                  </VStack>
                </HStack>
              </CardHeader>
              <CardBody>
                <VStack spacing={4} align="stretch">
                  <FormControl>
                    <FormLabel>Theme</FormLabel>
                    <Select
                      value={config.theme}
                      onChange={(e) => updateConfig('theme', e.target.value)}
                    >
                      <option value="light">Light</option>
                      <option value="dark">Dark</option>
                      <option value="auto">Auto</option>
                    </Select>
                  </FormControl>
                  
                  <FormControl>
                    <FormLabel>Performance Mode</FormLabel>
                    <Select
                      value={config.performanceMode}
                      onChange={(e) => updateConfig('performanceMode', e.target.value)}
                    >
                      <option value="balanced">Balanced</option>
                      <option value="speed">Speed</option>
                      <option value="accuracy">Accuracy</option>
                    </Select>
                  </FormControl>
                  
                  <FormControl display="flex" alignItems="center">
                    <FormLabel mb="0">Enable Animations</FormLabel>
                    <Switch
                      isChecked={config.enableAnimations}
                      onChange={(e) => updateConfig('enableAnimations', e.target.checked)}
                      colorScheme="purple"
                    />
                  </FormControl>
                </VStack>
              </CardBody>
            </Card>
          </Grid>
        </motion.div>
      </Container>
    </Box>
  );
};

export default SimpleCustomizationPanel; 
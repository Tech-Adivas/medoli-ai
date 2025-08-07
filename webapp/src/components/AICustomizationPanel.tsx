import React, { useState } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Badge,
  Button,
  useColorModeValue,
  Flex,
  Icon,
  SimpleGrid,
  Radio,
  RadioGroup,
  Stack,
  Slider,
  SliderTrack,
  SliderFilledTrack,
  SliderThumb,
  SliderMark,
  Switch,
  FormControl,
  FormLabel,
  FormHelperText,
  Select,
  Textarea,
  Divider,
  Tooltip,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
  Checkbox,
  CheckboxGroup,
} from '@chakra-ui/react';
import { motion } from 'framer-motion';
import {
  FaRobot,
  FaBrain,
  FaHeart,
  FaGraduationCap,
  FaComments,
  FaUserMd,
  FaClock,
  FaLanguage,
  FaVolumeUp,
  FaEye,
  FaShieldAlt,
  FaStar,
  FaLightbulb,
  FaChartLine,
  FaBookOpen,
  FaStethoscope,
  FaMicrophone,
  FaKeyboard,
  FaImage,
  FaVideo,
  FaFileAlt,
  FaCog,
  FaInfo,
  FaExclamationTriangle,
  FaCheckCircle,
} from 'react-icons/fa';

interface AIPersonality {
  id: string;
  name: string;
  description: string;
  icon: React.ComponentType;
  traits: string[];
  sampleResponse: string;
}

interface AICustomizationSettings {
  personality: string;
  expertiseLevel: string;
  responseStyle: string;
  communicationTone: string;
  detailLevel: string;
  urgencyThreshold: number;
  languagePreference: string;
  voiceEnabled: boolean;
  visualAids: boolean;
  followUpReminders: boolean;
  culturalSensitivity: boolean;
  medicalTerminology: string;
  responseLength: string;
  empathyLevel: number;
  confidenceThreshold: number;
  specializations: string[];
  interactionStyle: string;
  learningMode: boolean;
  privacyLevel: string;
  customInstructions: string;
}

interface AICustomizationPanelProps {
  settings: AICustomizationSettings;
  onSettingsChange: (settings: AICustomizationSettings) => void;
  onSave: () => void;
  onReset: () => void;
}

const MotionBox = motion(Box);
const MotionCard = motion(Card);

const personalities: AIPersonality[] = [
  {
    id: 'professional',
    name: 'Professional',
    description: 'Clinical, precise, and evidence-based approach',
    icon: FaUserMd,
    traits: ['Authoritative', 'Precise', 'Evidence-based', 'Formal'],
    sampleResponse: 'Based on your symptoms, I recommend immediate medical evaluation. The combination of chest pain and shortness of breath requires urgent assessment.'
  },
  {
    id: 'empathetic',
    name: 'Empathetic',
    description: 'Warm, understanding, and supportive communication',
    icon: FaHeart,
    traits: ['Compassionate', 'Understanding', 'Supportive', 'Gentle'],
    sampleResponse: 'I understand you\'re feeling concerned about these symptoms. Let me help you understand what might be happening and guide you through the next steps.'
  },
  {
    id: 'educational',
    name: 'Educational',
    description: 'Detailed explanations with medical knowledge sharing',
    icon: FaGraduationCap,
    traits: ['Informative', 'Detailed', 'Teaching-focused', 'Comprehensive'],
    sampleResponse: 'Your symptoms suggest possible cardiac involvement. Let me explain the cardiovascular system and how your symptoms relate to potential conditions...'
  },
  {
    id: 'concise',
    name: 'Concise',
    description: 'Brief, direct, and to-the-point responses',
    icon: FaClock,
    traits: ['Direct', 'Efficient', 'Clear', 'Focused'],
    sampleResponse: 'Chest pain + shortness of breath = urgent care needed. Call 911 or go to ER immediately.'
  },
  {
    id: 'collaborative',
    name: 'Collaborative',
    description: 'Partnership approach with shared decision-making',
    icon: FaComments,
    traits: ['Inclusive', 'Collaborative', 'Patient-centered', 'Interactive'],
    sampleResponse: 'Let\'s work together to understand your symptoms. What concerns you most about what you\'re experiencing right now?'
  }
];

const AICustomizationPanel: React.FC<AICustomizationPanelProps> = ({
  settings,
  onSettingsChange,
  onSave,
  onReset,
}) => {
  const [activeTab, setActiveTab] = useState(0);
  const [previewMode, setPreviewMode] = useState(false);
  
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedColor = useColorModeValue('gray.600', 'gray.400');
  const cardBg = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.600');
  const accentColor = useColorModeValue('blue.500', 'blue.400');
  
  const handleSettingChange = (key: keyof AICustomizationSettings, value: any) => {
    onSettingsChange({
      ...settings,
      [key]: value,
    });
  };
  
  const selectedPersonality = personalities.find(p => p.id === settings.personality) || personalities[0];
  
  return (
    <VStack spacing={6} align="stretch">
      {/* Header */}
      <MotionBox
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <Card bg={cardBg} borderRadius="2xl" boxShadow="xl" border="1px solid" borderColor={borderColor}>
          <CardHeader>
            <HStack spacing={4} justify="space-between">
              <HStack spacing={3}>
                <Icon as={FaRobot} color="blue.500" boxSize={8} />
                <VStack align="start" spacing={0}>
                  <Heading size="lg" color={textColor}>
                    AI Customization
                  </Heading>
                  <Text fontSize="sm" color={mutedColor}>
                    Personalize your AI medical assistant
                  </Text>
                </VStack>
              </HStack>
              <HStack spacing={2}>
                <Button
                  size="sm"
                  variant="outline"
                  colorScheme="gray"
                  onClick={onReset}
                >
                  Reset
                </Button>
                <Button
                  size="sm"
                  colorScheme="blue"
                  onClick={onSave}
                >
                  Save Settings
                </Button>
              </HStack>
            </HStack>
          </CardHeader>
        </Card>
      </MotionBox>
      
      {/* Main Customization Interface */}
      <MotionBox
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.2 }}
      >
        <Card bg={cardBg} borderRadius="2xl" boxShadow="xl" border="1px solid" borderColor={borderColor}>
          <CardBody p={0}>
            <Tabs variant="enclosed" colorScheme="blue" index={activeTab} onChange={setActiveTab}>
              <TabList px={6} pt={4}>
                <Tab>
                  <HStack spacing={2}>
                    <Icon as={FaHeart} />
                    <Text>🤖 Personality</Text>
                  </HStack>
                </Tab>
                <Tab>
                  <HStack spacing={2}>
                    <Icon as={FaGraduationCap} />
                    <Text>🎓 Expertise</Text>
                  </HStack>
                </Tab>
                <Tab>
                  <HStack spacing={2}>
                    <Icon as={FaComments} />
                    <Text>💬 Communication</Text>
                  </HStack>
                </Tab>
                <Tab>
                  <HStack spacing={2}>
                    <Icon as={FaCog} />
                    <Text>⚙️ Advanced</Text>
                  </HStack>
                </Tab>
              </TabList>
              
              <TabPanels>
                {/* Personality Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Heading size="md" color={textColor} mb={4}>
                        AI Personality
                      </Heading>
                      <Text color={mutedColor} mb={6} fontSize="sm">
                        Choose how your AI assistant communicates and interacts with you.
                      </Text>
                      
                      <RadioGroup
                        value={settings.personality}
                        onChange={(value) => handleSettingChange('personality', value)}
                      >
                        <VStack spacing={4} align="stretch">
                          {personalities.map((personality) => (
                            <MotionCard
                              key={personality.id}
                              bg={settings.personality === personality.id ? useColorModeValue('blue.50', 'blue.900') : useColorModeValue('gray.50', 'gray.700')}
                              borderRadius="lg"
                              border="2px solid"
                              borderColor={settings.personality === personality.id ? 'blue.300' : 'transparent'}
                              cursor="pointer"
                              whileHover={{ scale: 1.02 }}
                              whileTap={{ scale: 0.98 }}
                              onClick={() => handleSettingChange('personality', personality.id)}
                            >
                              <CardBody>
                                <HStack spacing={4}>
                                  <Radio value={personality.id} colorScheme="blue" size="lg" />
                                  <Icon as={personality.icon} color="blue.500" boxSize={6} />
                                  <VStack align="start" spacing={1} flex={1}>
                                    <Text fontWeight="bold" color={textColor}>
                                      {personality.name}
                                    </Text>
                                    <Text fontSize="sm" color={mutedColor}>
                                      {personality.description}
                                    </Text>
                                    <HStack spacing={2} mt={2}>
                                      {personality.traits.map((trait, index) => (
                                        <Badge key={index} colorScheme="blue" variant="subtle" fontSize="xs">
                                          {trait}
                                        </Badge>
                                      ))}
                                    </HStack>
                                  </VStack>
                                </HStack>
                                
                                {settings.personality === personality.id && (
                                  <Box mt={4} p={3} bg={useColorModeValue('blue.100', 'blue.800')} borderRadius="md">
                                    <Text fontSize="sm" fontWeight="semibold" color={textColor} mb={1}>
                                      Sample Response:
                                    </Text>
                                    <Text fontSize="sm" color={mutedColor} fontStyle="italic">
                                      "{personality.sampleResponse}"
                                    </Text>
                                  </Box>
                                )}
                              </CardBody>
                            </MotionCard>
                          ))}
                        </VStack>
                      </RadioGroup>
                    </Box>
                    
                    {/* Empathy Level */}
                    <Box>
                      <Heading size="sm" color={textColor} mb={4}>
                        Empathy Level
                      </Heading>
                      <FormControl>
                        <HStack spacing={4}>
                          <Text fontSize="sm" color={mutedColor}>Low</Text>
                          <Slider
                            value={settings.empathyLevel}
                            onChange={(value) => handleSettingChange('empathyLevel', value)}
                            min={1}
                            max={10}
                            step={1}
                            colorScheme="pink"
                            flex={1}
                          >
                            <SliderTrack>
                              <SliderFilledTrack />
                            </SliderTrack>
                            <SliderThumb boxSize={6}>
                              <Icon as={FaHeart} color="pink.500" />
                            </SliderThumb>
                          </Slider>
                          <Text fontSize="sm" color={mutedColor}>High</Text>
                        </HStack>
                        <FormHelperText>
                          Controls how emotionally supportive the AI responses are
                        </FormHelperText>
                      </FormControl>
                    </Box>
                  </VStack>
                </TabPanel>
                
                {/* Expertise Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Heading size="md" color={textColor} mb={4}>
                        Medical Expertise Level
                      </Heading>
                      <Text color={mutedColor} mb={6} fontSize="sm">
                        Adjust the complexity and depth of medical information provided.
                      </Text>
                      
                      <RadioGroup
                        value={settings.expertiseLevel}
                        onChange={(value) => handleSettingChange('expertiseLevel', value)}
                      >
                        <Stack spacing={4}>
                          <Radio value="basic" colorScheme="green">
                            <VStack align="start" spacing={1}>
                              <Text fontWeight="medium">Basic</Text>
                              <Text fontSize="sm" color={mutedColor}>Simple explanations, minimal medical terminology</Text>
                            </VStack>
                          </Radio>
                          <Radio value="intermediate" colorScheme="blue">
                            <VStack align="start" spacing={1}>
                              <Text fontWeight="medium">Intermediate</Text>
                              <Text fontSize="sm" color={mutedColor}>Balanced explanations with some medical terms</Text>
                            </VStack>
                          </Radio>
                          <Radio value="advanced" colorScheme="purple">
                            <VStack align="start" spacing={1}>
                              <Text fontWeight="medium">Advanced</Text>
                              <Text fontSize="sm" color={mutedColor}>Detailed medical explanations with technical terminology</Text>
                            </VStack>
                          </Radio>
                        </Stack>
                      </RadioGroup>
                    </Box>
                    
                    {/* Medical Specializations */}
                    <Box>
                      <Heading size="sm" color={textColor} mb={4}>
                        Specialized Knowledge Areas
                      </Heading>
                      <CheckboxGroup
                        value={settings.specializations}
                        onChange={(value) => handleSettingChange('specializations', value)}
                      >
                        <SimpleGrid columns={{ base: 1, md: 2 }} spacing={3}>
                          {[
                            'Cardiology', 'Neurology', 'Orthopedics', 'Dermatology',
                            'Gastroenterology', 'Pulmonology', 'Endocrinology', 'Psychiatry',
                            'Oncology', 'Pediatrics', 'Geriatrics', 'Emergency Medicine'
                          ].map((specialty) => (
                            <Checkbox key={specialty} value={specialty} colorScheme="blue">
                              {specialty}
                            </Checkbox>
                          ))}
                        </SimpleGrid>
                      </CheckboxGroup>
                      <FormHelperText>
                        Select areas where you want enhanced expertise
                      </FormHelperText>
                    </Box>
                    
                    {/* Confidence Threshold */}
                    <Box>
                      <Heading size="sm" color={textColor} mb={4}>
                        Confidence Threshold
                      </Heading>
                      <FormControl>
                        <HStack spacing={4}>
                          <Text fontSize="sm" color={mutedColor}>Conservative</Text>
                          <Slider
                            value={settings.confidenceThreshold}
                            onChange={(value) => handleSettingChange('confidenceThreshold', value)}
                            min={50}
                            max={95}
                            step={5}
                            colorScheme="orange"
                            flex={1}
                          >
                            <SliderTrack>
                              <SliderFilledTrack />
                            </SliderTrack>
                            <SliderThumb boxSize={6}>
                              <Icon as={FaShieldAlt} color="orange.500" />
                            </SliderThumb>
                          </Slider>
                          <Text fontSize="sm" color={mutedColor}>Confident</Text>
                        </HStack>
                        <FormHelperText>
                          Minimum confidence level before AI provides recommendations
                        </FormHelperText>
                      </FormControl>
                    </Box>
                  </VStack>
                </TabPanel>
                
                {/* Communication Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Heading size="md" color={textColor} mb={4}>
                        Communication Style
                      </Heading>
                      
                      <SimpleGrid columns={{ base: 1, md: 2 }} spacing={6}>
                        <FormControl>
                          <FormLabel>Response Style</FormLabel>
                          <Select
                            value={settings.responseStyle}
                            onChange={(e) => handleSettingChange('responseStyle', e.target.value)}
                          >
                            <option value="conversational">Conversational</option>
                            <option value="clinical">Clinical</option>
                            <option value="educational">Educational</option>
                            <option value="supportive">Supportive</option>
                          </Select>
                        </FormControl>
                        
                        <FormControl>
                          <FormLabel>Response Length</FormLabel>
                          <Select
                            value={settings.responseLength}
                            onChange={(e) => handleSettingChange('responseLength', e.target.value)}
                          >
                            <option value="brief">Brief</option>
                            <option value="moderate">Moderate</option>
                            <option value="detailed">Detailed</option>
                            <option value="comprehensive">Comprehensive</option>
                          </Select>
                        </FormControl>
                        
                        <FormControl>
                          <FormLabel>Medical Terminology</FormLabel>
                          <Select
                            value={settings.medicalTerminology}
                            onChange={(e) => handleSettingChange('medicalTerminology', e.target.value)}
                          >
                            <option value="minimal">Minimal</option>
                            <option value="explained">Explained</option>
                            <option value="standard">Standard</option>
                            <option value="advanced">Advanced</option>
                          </Select>
                        </FormControl>
                        
                        <FormControl>
                          <FormLabel>Language Preference</FormLabel>
                          <Select
                            value={settings.languagePreference}
                            onChange={(e) => handleSettingChange('languagePreference', e.target.value)}
                          >
                            <option value="en">English</option>
                            <option value="es">Spanish</option>
                            <option value="fr">French</option>
                            <option value="de">German</option>
                            <option value="hi">Hindi</option>
                            <option value="zh">Chinese</option>
                          </Select>
                        </FormControl>
                      </SimpleGrid>
                    </Box>
                    
                    {/* Communication Features */}
                    <Box>
                      <Heading size="sm" color={textColor} mb={4}>
                        Communication Features
                      </Heading>
                      <VStack spacing={4} align="stretch">
                        <FormControl display="flex" alignItems="center">
                          <FormLabel htmlFor="voice-enabled" mb="0">
                            Voice Responses
                          </FormLabel>
                          <Switch
                            id="voice-enabled"
                            isChecked={settings.voiceEnabled}
                            onChange={(e) => handleSettingChange('voiceEnabled', e.target.checked)}
                            colorScheme="blue"
                          />
                        </FormControl>
                        
                        <FormControl display="flex" alignItems="center">
                          <FormLabel htmlFor="visual-aids" mb="0">
                            Visual Aids & Diagrams
                          </FormLabel>
                          <Switch
                            id="visual-aids"
                            isChecked={settings.visualAids}
                            onChange={(e) => handleSettingChange('visualAids', e.target.checked)}
                            colorScheme="blue"
                          />
                        </FormControl>
                        
                        <FormControl display="flex" alignItems="center">
                          <FormLabel htmlFor="follow-up" mb="0">
                            Follow-up Reminders
                          </FormLabel>
                          <Switch
                            id="follow-up"
                            isChecked={settings.followUpReminders}
                            onChange={(e) => handleSettingChange('followUpReminders', e.target.checked)}
                            colorScheme="blue"
                          />
                        </FormControl>
                        
                        <FormControl display="flex" alignItems="center">
                          <FormLabel htmlFor="cultural-sensitivity" mb="0">
                            Cultural Sensitivity
                          </FormLabel>
                          <Switch
                            id="cultural-sensitivity"
                            isChecked={settings.culturalSensitivity}
                            onChange={(e) => handleSettingChange('culturalSensitivity', e.target.checked)}
                            colorScheme="blue"
                          />
                        </FormControl>
                      </VStack>
                    </Box>
                  </VStack>
                </TabPanel>
                
                {/* Advanced Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Heading size="md" color={textColor} mb={4}>
                        Advanced Settings
                      </Heading>
                      
                      <VStack spacing={6} align="stretch">
                        {/* Urgency Threshold */}
                        <Box>
                          <Heading size="sm" color={textColor} mb={4}>
                            Urgency Detection Sensitivity
                          </Heading>
                          <FormControl>
                            <HStack spacing={4}>
                              <Text fontSize="sm" color={mutedColor}>Low</Text>
                              <Slider
                                value={settings.urgencyThreshold}
                                onChange={(value) => handleSettingChange('urgencyThreshold', value)}
                                min={1}
                                max={10}
                                step={1}
                                colorScheme="red"
                                flex={1}
                              >
                                <SliderTrack>
                                  <SliderFilledTrack />
                                </SliderTrack>
                                <SliderThumb boxSize={6}>
                                  <Icon as={FaExclamationTriangle} color="red.500" />
                                </SliderThumb>
                              </Slider>
                              <Text fontSize="sm" color={mutedColor}>High</Text>
                            </HStack>
                            <FormHelperText>
                              How sensitive the AI is to detecting urgent medical situations
                            </FormHelperText>
                          </FormControl>
                        </Box>
                        
                        {/* Privacy Level */}
                        <FormControl>
                          <FormLabel>Privacy Level</FormLabel>
                          <Select
                            value={settings.privacyLevel}
                            onChange={(e) => handleSettingChange('privacyLevel', e.target.value)}
                          >
                            <option value="standard">Standard</option>
                            <option value="enhanced">Enhanced</option>
                            <option value="maximum">Maximum</option>
                          </Select>
                          <FormHelperText>
                            Controls data retention and sharing preferences
                          </FormHelperText>
                        </FormControl>
                        
                        {/* Learning Mode */}
                        <FormControl display="flex" alignItems="center">
                          <FormLabel htmlFor="learning-mode" mb="0">
                            Adaptive Learning
                          </FormLabel>
                          <Switch
                            id="learning-mode"
                            isChecked={settings.learningMode}
                            onChange={(e) => handleSettingChange('learningMode', e.target.checked)}
                            colorScheme="purple"
                          />
                          <FormHelperText ml={4}>
                            Allow AI to learn from your interactions and preferences
                          </FormHelperText>
                        </FormControl>
                        
                        {/* Custom Instructions */}
                        <FormControl>
                          <FormLabel>Custom Instructions</FormLabel>
                          <Textarea
                            value={settings.customInstructions}
                            onChange={(e) => handleSettingChange('customInstructions', e.target.value)}
                            placeholder="Add any specific instructions or preferences for your AI assistant..."
                            rows={4}
                          />
                          <FormHelperText>
                            Provide specific guidance on how you'd like the AI to interact with you
                          </FormHelperText>
                        </FormControl>
                      </VStack>
                    </Box>
                  </VStack>
                </TabPanel>
              </TabPanels>
            </Tabs>
          </CardBody>
        </Card>
      </MotionBox>
      
      {/* Preview Card */}
      <MotionBox
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.4 }}
      >
        <Alert status="info" borderRadius="xl" bg={useColorModeValue('blue.50', 'blue.900')}>
          <AlertIcon as={FaInfo} color="blue.500" />
          <Box>
            <AlertTitle fontSize="md" color="blue.700">
              Current Configuration Preview
            </AlertTitle>
            <AlertDescription fontSize="sm" color="blue.600">
              Your AI assistant is configured as: <strong>{selectedPersonality.name}</strong> with{' '}
              <strong>{settings.expertiseLevel}</strong> expertise level and{' '}
              <strong>{settings.responseStyle}</strong> communication style.
            </AlertDescription>
          </Box>
        </Alert>
      </MotionBox>
    </VStack>
  );
};

export default AICustomizationPanel; 
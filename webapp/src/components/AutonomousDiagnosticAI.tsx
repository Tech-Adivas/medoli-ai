import React, { useState } from 'react';
import {
  Box, VStack, HStack, Text, Button, Card, CardBody, Heading, Input, Textarea, Spinner, Badge, useToast, Divider, SimpleGrid, Flex, Alert, AlertIcon, Progress, Accordion, AccordionItem, AccordionButton, AccordionPanel, AccordionIcon, Select, Stat, StatLabel, StatNumber, StatHelpText, StatArrow
} from '@chakra-ui/react';
import { FaRobot, FaBrain, FaEye, FaStethoscope, FaChartLine, FaCheckCircle, FaExclamationTriangle, FaLightbulb, FaGraduationCap, FaSearch, FaBook, FaMicroscope } from 'react-icons/fa';

interface DiagnosticResult {
  result_id: string;
  patient_symptoms: string;
  primary_diagnosis: string;
  confidence_level: number;
  differential_diagnoses: string[];
  reasoning: string;
  evidence: string[];
  recommendations: string[];
  learning_mode: 'supervised' | 'unsupervised' | 'reinforcement';
  knowledge_sources: string[];
  timestamp: string;
}

interface ClinicalReasoning {
  reasoning_id: string;
  type: 'symptom_analysis' | 'pattern_recognition' | 'differential_diagnosis' | 'evidence_synthesis';
  description: string;
  confidence: number;
  supporting_evidence: string[];
  conflicting_evidence: string[];
}

interface LearningProgress {
  model_version: string;
  training_accuracy: number;
  validation_accuracy: number;
  new_patterns_learned: number;
  last_updated: string;
  performance_metrics: {
    sensitivity: number;
    specificity: number;
    precision: number;
    recall: number;
  };
}

export const AutonomousDiagnosticAI: React.FC = () => {
  const [diagnosticResults, setDiagnosticResults] = useState<DiagnosticResult[]>([]);
  const [clinicalReasoning, setClinicalReasoning] = useState<ClinicalReasoning[]>([]);
  const [learningProgress, setLearningProgress] = useState<LearningProgress | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [patientInput, setPatientInput] = useState({
    symptoms: '',
    age: '',
    gender: '',
    medical_history: '',
    current_medications: ''
  });
  const [selectedReasoningType, setSelectedReasoningType] = useState('symptom_analysis');
  const toast = useToast();

  const performAutonomousDiagnosis = async () => {
    if (!patientInput.symptoms) {
      toast({
        title: 'Error',
        description: 'Please enter patient symptoms',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 4000));
      
      const result: DiagnosticResult = {
        result_id: `diagnosis_${Date.now()}`,
        patient_symptoms: patientInput.symptoms,
        primary_diagnosis: 'Acute Respiratory Infection',
        confidence_level: 87.5,
        differential_diagnoses: [
          'Viral Upper Respiratory Infection',
          'Bacterial Pneumonia',
          'Allergic Rhinitis',
          'Bronchitis'
        ],
        reasoning: 'Based on the symptom pattern of fever, cough, and fatigue, combined with the patient\'s age and presentation, the AI has identified a high probability of acute respiratory infection. The pattern recognition algorithm detected similarities with 2,847 similar cases in the database.',
        evidence: [
          'Fever pattern consistent with viral infection',
          'Cough characteristics suggest upper respiratory involvement',
          'Fatigue duration aligns with typical viral illness timeline',
          'No signs of bacterial infection markers'
        ],
        recommendations: [
          'Rest and hydration',
          'Monitor temperature',
          'Consider over-the-counter fever reducers',
          'Seek medical attention if symptoms worsen'
        ],
        learning_mode: 'supervised',
        knowledge_sources: [
          'Medical literature database',
          'Clinical guidelines',
          'Pattern recognition model',
          'Expert consultation system'
        ],
        timestamp: new Date().toISOString()
      };
      
      setDiagnosticResults([result, ...diagnosticResults]);
      
      // Generate clinical reasoning
      const reasoning: ClinicalReasoning = {
        reasoning_id: `reasoning_${Date.now()}`,
        type: 'symptom_analysis',
        description: 'Multi-modal analysis of patient symptoms using pattern recognition and evidence synthesis',
        confidence: 85.2,
        supporting_evidence: [
          'Symptom pattern matches known disease profiles',
          'Temporal progression consistent with viral infection',
          'Risk factors align with diagnosis'
        ],
        conflicting_evidence: [
          'Some symptoms overlap with other conditions'
        ]
      };
      
      setClinicalReasoning([reasoning, ...clinicalReasoning]);
      
      toast({
        title: 'Diagnosis Complete',
        description: 'Autonomous AI diagnosis performed successfully',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to perform autonomous diagnosis',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const generateClinicalReasoning = async () => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 2500));
      
      const reasoning: ClinicalReasoning = {
        reasoning_id: `reasoning_${Date.now()}`,
        type: selectedReasoningType as any,
        description: `Advanced ${selectedReasoningType.replace('_', ' ')} using multi-modal AI reasoning`,
        confidence: Math.random() * 20 + 80, // 80-100%
        supporting_evidence: [
          'Pattern recognition from 10,000+ similar cases',
          'Evidence synthesis from medical literature',
          'Differential diagnosis analysis',
          'Risk factor assessment'
        ],
        conflicting_evidence: [
          'Some atypical presentation elements',
          'Limited historical data for rare conditions'
        ]
      };
      
      setClinicalReasoning([reasoning, ...clinicalReasoning]);
      
      toast({
        title: 'Reasoning Generated',
        description: 'Clinical reasoning analysis completed',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to generate clinical reasoning',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const updateLearningProgress = async () => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const progress: LearningProgress = {
        model_version: 'v2.1.4',
        training_accuracy: 94.7,
        validation_accuracy: 92.3,
        new_patterns_learned: 156,
        last_updated: new Date().toISOString(),
        performance_metrics: {
          sensitivity: 91.5,
          specificity: 93.8,
          precision: 89.2,
          recall: 91.5
        }
      };
      
      setLearningProgress(progress);
      
      toast({
        title: 'Learning Updated',
        description: 'AI model learning progress updated',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to update learning progress',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  // Initialize sample data
  React.useEffect(() => {
    const sampleProgress: LearningProgress = {
      model_version: 'v2.1.3',
      training_accuracy: 93.2,
      validation_accuracy: 91.8,
      new_patterns_learned: 142,
      last_updated: '2024-01-20T10:30:00Z',
      performance_metrics: {
        sensitivity: 90.5,
        specificity: 92.1,
        precision: 88.7,
        recall: 90.5
      }
    };
    
    setLearningProgress(sampleProgress);
  }, []);

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 90) return 'green';
    if (confidence >= 80) return 'blue';
    if (confidence >= 70) return 'yellow';
    return 'red';
  };

  return (
    <Box p={6} bg="gray.50" minH="100vh">
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <Card>
          <CardBody>
            <HStack spacing={4} align="center">
              <Box p={3} bg="purple.100" borderRadius="full">
                <FaRobot size={24} color="#805AD5" />
              </Box>
              <VStack align="start" spacing={1}>
                <Heading size="lg" color="purple.600">Autonomous Diagnostic AI</Heading>
                <Text color="gray.600">Self-learning, multi-modal clinical reasoning and autonomous consultation</Text>
              </VStack>
            </HStack>
          </CardBody>
        </Card>

        <SimpleGrid columns={{ base: 1, lg: 2 }} spacing={6}>
          {/* Patient Input */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <Heading size="md" color="purple.600">Patient Information</Heading>
                  <Badge colorScheme="purple" variant="subtle">AI Ready</Badge>
                </HStack>

                <VStack spacing={3} align="stretch">
                  <Textarea 
                    placeholder="Describe patient symptoms in detail..."
                    value={patientInput.symptoms}
                    onChange={(e) => setPatientInput({...patientInput, symptoms: e.target.value})}
                    rows={4}
                  />
                  
                  <HStack spacing={3}>
                    <Input 
                      placeholder="Age"
                      type="number"
                      value={patientInput.age}
                      onChange={(e) => setPatientInput({...patientInput, age: e.target.value})}
                    />
                    <Select 
                      placeholder="Gender"
                      value={patientInput.gender}
                      onChange={(e) => setPatientInput({...patientInput, gender: e.target.value})}
                    >
                      <option value="male">Male</option>
                      <option value="female">Female</option>
                      <option value="other">Other</option>
                    </Select>
                  </HStack>
                  
                  <Input 
                    placeholder="Medical history (comma-separated)"
                    value={patientInput.medical_history}
                    onChange={(e) => setPatientInput({...patientInput, medical_history: e.target.value})}
                  />
                  
                  <Input 
                    placeholder="Current medications (comma-separated)"
                    value={patientInput.current_medications}
                    onChange={(e) => setPatientInput({...patientInput, current_medications: e.target.value})}
                  />

                  <Button 
                    colorScheme="purple" 
                    size="lg"
                    onClick={performAutonomousDiagnosis}
                    isLoading={isLoading}
                    leftIcon={<FaRobot />}
                  >
                    Perform Autonomous Diagnosis
                  </Button>
                </VStack>
              </VStack>
            </CardBody>
          </Card>

          {/* Clinical Reasoning */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <Heading size="md" color="purple.600">Clinical Reasoning</Heading>
                  <Button 
                    colorScheme="blue" 
                    size="sm"
                    onClick={generateClinicalReasoning}
                    isLoading={isLoading}
                    leftIcon={<FaBrain />}
                  >
                    Generate Reasoning
                  </Button>
                </HStack>

                <Select 
                  placeholder="Select reasoning type"
                  value={selectedReasoningType}
                  onChange={(e) => setSelectedReasoningType(e.target.value)}
                >
                  <option value="symptom_analysis">Symptom Analysis</option>
                  <option value="pattern_recognition">Pattern Recognition</option>
                  <option value="differential_diagnosis">Differential Diagnosis</option>
                  <option value="evidence_synthesis">Evidence Synthesis</option>
                </Select>

                <VStack spacing={3} align="stretch">
                  {clinicalReasoning.slice(0, 3).map(reasoning => (
                    <Card key={reasoning.reasoning_id} bg="blue.50" border="1px solid" borderColor="blue.200">
                      <CardBody p={3}>
                        <VStack spacing={2} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold" textTransform="capitalize">
                              {reasoning.type.replace('_', ' ')}
                            </Text>
                            <Badge colorScheme={getConfidenceColor(reasoning.confidence)}>
                              {reasoning.confidence.toFixed(1)}%
                            </Badge>
                          </HStack>
                          
                          <Text fontSize="sm" color="gray.600">{reasoning.description}</Text>
                          
                          <VStack spacing={1} align="stretch">
                            <Text fontSize="xs" fontWeight="bold">Supporting Evidence:</Text>
                            {reasoning.supporting_evidence.map((evidence, index) => (
                              <Text key={index} fontSize="xs" color="green.600">• {evidence}</Text>
                            ))}
                          </VStack>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </VStack>
              </VStack>
            </CardBody>
          </Card>
        </SimpleGrid>

        {/* Diagnostic Results */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <HStack justify="space-between">
                <Heading size="md" color="purple.600">Autonomous Diagnostic Results</Heading>
                <Badge colorScheme="purple">{diagnosticResults.length} Diagnoses</Badge>
              </HStack>

              {diagnosticResults.length > 0 ? (
                <VStack spacing={4} align="stretch">
                  {diagnosticResults.map(result => (
                    <Card key={result.result_id} bg="purple.50" border="1px solid" borderColor="purple.200">
                      <CardBody>
                        <VStack spacing={4} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold" fontSize="lg">{result.primary_diagnosis}</Text>
                            <Badge colorScheme={getConfidenceColor(result.confidence_level)}>
                              {result.confidence_level}% Confidence
                            </Badge>
                          </HStack>
                          
                          <Text fontSize="sm" color="gray.600">{result.reasoning}</Text>
                          
                          <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                            <VStack spacing={2} align="stretch">
                              <Text fontSize="sm" fontWeight="bold">Differential Diagnoses:</Text>
                              {result.differential_diagnoses.map((diagnosis, index) => (
                                <Text key={index} fontSize="sm" color="gray.600">• {diagnosis}</Text>
                              ))}
                            </VStack>
                            
                            <VStack spacing={2} align="stretch">
                              <Text fontSize="sm" fontWeight="bold">Recommendations:</Text>
                              {result.recommendations.map((rec, index) => (
                                <Text key={index} fontSize="sm" color="green.600">• {rec}</Text>
                              ))}
                            </VStack>
                          </SimpleGrid>
                          
                          <Accordion allowToggle>
                            <AccordionItem>
                              <AccordionButton>
                                <Box flex="1" textAlign="left">
                                  <Text fontSize="sm" fontWeight="bold">Evidence & Knowledge Sources</Text>
                                </Box>
                                <AccordionIcon />
                              </AccordionButton>
                              <AccordionPanel>
                                <VStack spacing={2} align="stretch">
                                  <Text fontSize="sm" fontWeight="bold">Supporting Evidence:</Text>
                                  {result.evidence.map((evidence, index) => (
                                    <Text key={index} fontSize="sm" color="blue.600">• {evidence}</Text>
                                  ))}
                                  
                                  <Text fontSize="sm" fontWeight="bold" mt={2}>Knowledge Sources:</Text>
                                  {result.knowledge_sources.map((source, index) => (
                                    <Text key={index} fontSize="sm" color="purple.600">• {source}</Text>
                                  ))}
                                </VStack>
                              </AccordionPanel>
                            </AccordionItem>
                          </Accordion>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Learning Mode: {result.learning_mode}</Text>
                            <Text fontSize="sm">{new Date(result.timestamp).toLocaleString()}</Text>
                          </HStack>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </VStack>
              ) : (
                <Box textAlign="center" py={8}>
                  <FaRobot size={48} color="#CBD5E0" />
                  <Text color="gray.500" mt={2}>No diagnostic results yet</Text>
                  <Text fontSize="sm" color="gray.400">Perform an autonomous diagnosis to see results</Text>
                </Box>
              )}
            </VStack>
          </CardBody>
        </Card>

        {/* Learning Progress */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <HStack justify="space-between">
                <Heading size="md" color="purple.600">AI Learning Progress</Heading>
                <Button 
                  colorScheme="green" 
                  size="sm"
                  onClick={updateLearningProgress}
                  isLoading={isLoading}
                  leftIcon={<FaGraduationCap />}
                >
                  Update Progress
                </Button>
              </HStack>

              {learningProgress ? (
                <>
                  <SimpleGrid columns={{ base: 1, md: 2, lg: 4 }} spacing={4}>
                  <Stat>
                    <StatLabel>Training Accuracy</StatLabel>
                    <StatNumber color="green.600">{learningProgress.training_accuracy}%</StatNumber>
                    <StatHelpText>
                      <StatArrow type="increase" />
                      Model performance
                    </StatHelpText>
                  </Stat>
                  
                  <Stat>
                    <StatLabel>Validation Accuracy</StatLabel>
                    <StatNumber color="blue.600">{learningProgress.validation_accuracy}%</StatNumber>
                    <StatHelpText>
                      <StatArrow type="increase" />
                      Generalization
                    </StatHelpText>
                  </Stat>
                  
                  <Stat>
                    <StatLabel>New Patterns</StatLabel>
                    <StatNumber color="purple.600">{learningProgress.new_patterns_learned}</StatNumber>
                    <StatHelpText>
                      <StatArrow type="increase" />
                      This week
                    </StatHelpText>
                  </Stat>
                  
                  <Stat>
                    <StatLabel>Model Version</StatLabel>
                    <StatNumber color="orange.600">{learningProgress.model_version}</StatNumber>
                    <StatHelpText>
                      <StatArrow type="increase" />
                      Latest release
                    </StatHelpText>
                  </Stat>
                </SimpleGrid>
                
                <VStack spacing={3} align="stretch">
                  <Text fontSize="sm" fontWeight="bold">Performance Metrics:</Text>
                  <SimpleGrid columns={{ base: 2, md: 4 }} spacing={3}>
                    <Box textAlign="center" p={3} bg="green.50" borderRadius="md">
                      <Text fontSize="sm" fontWeight="bold">Sensitivity</Text>
                      <Text fontSize="lg" color="green.600">{learningProgress.performance_metrics.sensitivity}%</Text>
                    </Box>
                    <Box textAlign="center" p={3} bg="blue.50" borderRadius="md">
                      <Text fontSize="sm" fontWeight="bold">Specificity</Text>
                      <Text fontSize="lg" color="blue.600">{learningProgress.performance_metrics.specificity}%</Text>
                    </Box>
                    <Box textAlign="center" p={3} bg="purple.50" borderRadius="md">
                      <Text fontSize="sm" fontWeight="bold">Precision</Text>
                      <Text fontSize="lg" color="purple.600">{learningProgress.performance_metrics.precision}%</Text>
                    </Box>
                    <Box textAlign="center" p={3} bg="orange.50" borderRadius="md">
                      <Text fontSize="sm" fontWeight="bold">Recall</Text>
                      <Text fontSize="lg" color="orange.600">{learningProgress.performance_metrics.recall}%</Text>
                    </Box>
                  </SimpleGrid>
                  
                  <HStack justify="space-between">
                    <Text fontSize="sm">Last Updated:</Text>
                    <Text fontSize="sm">{new Date(learningProgress.last_updated).toLocaleString()}</Text>
                  </HStack>
                </VStack>
                </>
              ) : (
                <Box textAlign="center" py={8}>
                  <FaGraduationCap size={48} color="#CBD5E0" />
                  <Text color="gray.500" mt={2}>No learning progress data</Text>
                  <Text fontSize="sm" color="gray.400">Update to see AI learning metrics</Text>
                </Box>
              )}
            </VStack>
          </CardBody>
        </Card>
      </VStack>
    </Box>
  );
};

export default AutonomousDiagnosticAI; 
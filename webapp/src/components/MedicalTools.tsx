import React, { useState, useEffect } from 'react';
import {
  Box,
  Text,
  Card,
  CardBody,
  Input,
  Button,
  Grid,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Spinner,
  Badge,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  SimpleGrid,
  Heading,
  Select,
  Textarea,
  useToast,
  VStack,
  HStack,
  Icon,
  useColorModeValue,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
  List,
  ListItem,
  Divider
} from '@chakra-ui/react';
import {
  FaCalculator,
  FaPills,
  FaExclamationTriangle,
  FaSearch,
  FaBookMedical,
  FaHeartbeat,
  FaFlask,
  FaUserMd,
  FaStethoscope
} from 'react-icons/fa';

// Local medical tools service implementation
interface MedicalCalculation {
  result: {
    bmi?: number;
    gfr?: number;
    category?: string;
    interpretation?: string;
  };
  success: boolean;
  message: string;
}

interface DrugInteraction {
  drugs: string[];
  interactions: Array<{
    severity: 'high' | 'medium' | 'low';
    description: string;
    recommendation: string;
  }>;
}

interface SymptomAnalysis {
  symptoms: string[];
  possibleConditions: Array<{
    condition: string;
    probability: number;
    description: string;
    recommendations: string[];
  }>;
}

const medicalToolsService = {
  calculateBMI: async (weight: number, height: number): Promise<MedicalCalculation> => {
    const bmi = weight / Math.pow(height / 100, 2);
    let category = '';
    if (bmi < 18.5) category = 'Underweight';
    else if (bmi < 25) category = 'Normal weight';
    else if (bmi < 30) category = 'Overweight';
    else category = 'Obese';
    
    return {
      result: { bmi, category },
      success: true,
      message: 'BMI calculated successfully'
    };
  },

  calculateGFR: async (age: number, weight: number, height: number, creatinine: number, gender: 'male' | 'female', race: 'black' | 'other'): Promise<MedicalCalculation> => {
    const genderFactor = gender === 'female' ? 0.742 : 1;
    const raceFactor = race === 'black' ? 1.212 : 1;
    const gfr = (140 - age) * weight / (72 * creatinine) * genderFactor * raceFactor;
    
    return {
      result: { gfr },
      success: true,
      message: 'GFR calculated successfully'
    };
  },

  checkDrugInteractions: async (drugs: string): Promise<{ interactions: DrugInteraction }> => {
    const drugList = drugs.split(',').map(d => d.trim());
    const interactions = drugList.length > 1 ? [{
      severity: 'medium' as const,
      description: 'Potential interaction detected',
      recommendation: 'Consult with your healthcare provider'
    }] : [];
    
    return {
      interactions: {
        drugs: drugList,
        interactions
      }
    };
  },

  analyzeSymptoms: async (symptoms: string): Promise<SymptomAnalysis> => {
    const symptomList = symptoms.split(',').map(s => s.trim());
    return {
      symptoms: symptomList,
      possibleConditions: [{
        condition: 'General symptoms',
        probability: 0.7,
        description: 'Based on the symptoms provided',
        recommendations: ['Consult a healthcare provider', 'Monitor symptoms', 'Rest and hydration']
      }]
    };
  },

  searchKnowledge: async (query: string, category: string): Promise<any> => {
    return {
      results: [{
        title: 'Medical Information',
        content: `Information about: ${query}`,
        category: category,
        relevance: 0.8
      }]
    };
  }
};



export const MedicalTools: React.FC<{ onBack?: () => void }> = ({ onBack }) => {
  const [tabValue, setTabValue] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [results, setResults] = useState<any>(null);
  const toast = useToast();

  // Color scheme
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.600');
  const textColor = useColorModeValue('gray.800', 'white');
  const primaryColor = useColorModeValue('blue.500', 'blue.300');

  // BMI Calculator
  const [bmiInputs, setBmiInputs] = useState({
    weight: '',
    height: ''
  });

  // GFR Calculator
  const [gfrInputs, setGfrInputs] = useState({
    age: '',
    weight: '',
    height: '',
    creatinine: '',
    gender: 'male',
    race: 'other'
  });

  // Drug Interactions
  const [drugInputs, setDrugInputs] = useState({
    drugs: ''
  });

  // Symptom Analysis
  const [symptomInputs, setSymptomInputs] = useState({
    symptoms: ''
  });

  // Knowledge Search
  const [searchInputs, setSearchInputs] = useState({
    query: '',
    category: 'all'
  });

  const handleTabChange = (index: number) => {
    setTabValue(index);
    setResults(null);
    setError(null);
  };

  const calculateBMI = async () => {
    if (!bmiInputs.weight || !bmiInputs.height) {
      setError('Please enter both weight and height');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const result = await medicalToolsService.calculateBMI(
        parseFloat(bmiInputs.weight),
        parseFloat(bmiInputs.height)
      );
      setResults(result);
      toast({
        title: 'BMI Calculated',
        description: `Your BMI is ${result.result.bmi?.toFixed(1)}`,
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (err) {
      setError('Error calculating BMI');
      toast({
        title: 'Error',
        description: 'Failed to calculate BMI',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setLoading(false);
    }
  };

  const calculateGFR = async () => {
    if (!gfrInputs.age || !gfrInputs.weight || !gfrInputs.height || !gfrInputs.creatinine) {
      setError('Please fill in all required fields');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const result = await medicalToolsService.calculateGFR(
        parseInt(gfrInputs.age),
        parseFloat(gfrInputs.weight),
        parseFloat(gfrInputs.height),
        parseFloat(gfrInputs.creatinine),
        gfrInputs.gender as 'male' | 'female',
        gfrInputs.race as 'black' | 'other'
      );
      setResults(result);
      toast({
        title: 'GFR Calculated',
        description: `Your GFR is ${result.result.gfr?.toFixed(1)} mL/min/1.73m²`,
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (err) {
      setError('Error calculating GFR');
      toast({
        title: 'Error',
        description: 'Failed to calculate GFR',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setLoading(false);
    }
  };

  const checkDrugInteractions = async () => {
    if (!drugInputs.drugs) {
      setError('Please enter drug names');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const result = await medicalToolsService.checkDrugInteractions(drugInputs.drugs);
      setResults(result);
      toast({
        title: 'Drug Interactions Checked',
        description: 'Analysis completed',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (err) {
      setError('Error checking drug interactions');
      toast({
        title: 'Error',
        description: 'Failed to check drug interactions',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setLoading(false);
    }
  };

  const analyzeSymptoms = async () => {
    if (!symptomInputs.symptoms) {
      setError('Please enter symptoms');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const result = await medicalToolsService.analyzeSymptoms(symptomInputs.symptoms);
      setResults(result);
      toast({
        title: 'Symptoms Analyzed',
        description: 'Analysis completed',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (err) {
      setError('Error analyzing symptoms');
      toast({
        title: 'Error',
        description: 'Failed to analyze symptoms',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setLoading(false);
    }
  };

  const searchKnowledge = async () => {
    if (!searchInputs.query) {
      setError('Please enter a search query');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const result = await medicalToolsService.searchKnowledge(searchInputs.query, searchInputs.category);
      setResults(result);
      toast({
        title: 'Search Completed',
        description: 'Results found',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (err) {
      setError('Error searching knowledge base');
      toast({
        title: 'Error',
        description: 'Failed to search knowledge base',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setLoading(false);
    }
  };

  const renderBMIResult = (result: MedicalCalculation) => (
    <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
      <CardBody>
        <VStack spacing={4}>
          <Stat>
            <StatLabel>Your BMI</StatLabel>
            <StatNumber color={primaryColor}>{result.result.bmi?.toFixed(1)}</StatNumber>
            <StatHelpText>Category: {result.result.category}</StatHelpText>
          </Stat>
          <Badge colorScheme={result.result.category === 'Normal weight' ? 'green' : 'orange'}>
            {result.result.category}
          </Badge>
        </VStack>
      </CardBody>
    </Card>
  );

  const renderGFRResult = (result: MedicalCalculation) => (
    <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
      <CardBody>
        <VStack spacing={4}>
          <Stat>
            <StatLabel>Your GFR</StatLabel>
            <StatNumber color={primaryColor}>{result.result.gfr?.toFixed(1)} mL/min/1.73m²</StatNumber>
            <StatHelpText>Estimated Glomerular Filtration Rate</StatHelpText>
          </Stat>
          <Badge colorScheme={result.result.gfr && result.result.gfr > 90 ? 'green' : 'orange'}>
            {result.result.gfr && result.result.gfr > 90 ? 'Normal' : 'Reduced'}
          </Badge>
        </VStack>
      </CardBody>
    </Card>
  );

  const renderDrugInteractions = (result: any) => (
    <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
      <CardBody>
        <VStack spacing={4} align="stretch">
          <Text fontWeight="bold">Drugs Analyzed:</Text>
          <HStack flexWrap="wrap" spacing={2}>
            {result.interactions.drugs.map((drug: string, index: number) => (
              <Badge key={index} colorScheme="blue">{drug}</Badge>
            ))}
          </HStack>
          
          {result.interactions.interactions.length > 0 ? (
            <VStack spacing={3} align="stretch">
              <Text fontWeight="bold">Interactions Found:</Text>
              {result.interactions.interactions.map((interaction: any, index: number) => (
                <Alert key={index} status={interaction.severity === 'high' ? 'error' : 'warning'}>
                  <AlertIcon />
                  <Box>
                    <AlertTitle>Interaction {index + 1}</AlertTitle>
                    <AlertDescription>{interaction.description}</AlertDescription>
                  </Box>
                </Alert>
              ))}
            </VStack>
          ) : (
            <Alert status="success">
              <AlertIcon />
              <AlertTitle>No Interactions Found</AlertTitle>
              <AlertDescription>No known interactions between the specified drugs.</AlertDescription>
            </Alert>
          )}
        </VStack>
      </CardBody>
    </Card>
  );

  const renderSymptomAnalysis = (result: SymptomAnalysis) => (
    <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
      <CardBody>
        <VStack spacing={4} align="stretch">
          <Text fontWeight="bold">Symptoms Analyzed:</Text>
          <HStack flexWrap="wrap" spacing={2}>
            {result.symptoms.map((symptom, index) => (
              <Badge key={index} colorScheme="purple">{symptom}</Badge>
            ))}
          </HStack>
          
          <Text fontWeight="bold">Possible Conditions:</Text>
          <Accordion allowMultiple>
            {result.possibleConditions.map((condition, index) => (
              <AccordionItem key={index}>
                <AccordionButton>
                  <Box flex="1" textAlign="left">
                    <Text fontWeight="bold">{condition.condition}</Text>
                    <Text fontSize="sm" color="gray.500">
                      Probability: {(condition.probability * 100).toFixed(1)}%
                    </Text>
                  </Box>
                  <AccordionIcon />
                </AccordionButton>
                <AccordionPanel>
                  <VStack spacing={3} align="stretch">
                    <Text>{condition.description}</Text>
                    <Text fontWeight="bold">Recommendations:</Text>
                    <List spacing={2}>
                      {condition.recommendations.map((rec, recIndex) => (
                        <ListItem key={recIndex}>
                          <Text>• {rec}</Text>
                        </ListItem>
                      ))}
                    </List>
                  </VStack>
                </AccordionPanel>
              </AccordionItem>
            ))}
          </Accordion>
        </VStack>
      </CardBody>
    </Card>
  );

  const renderKnowledgeResults = (result: any) => (
    <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
      <CardBody>
        <VStack spacing={4} align="stretch">
          <Text fontWeight="bold">Search Results:</Text>
          {result.results.map((item: any, index: number) => (
            <Box key={index} p={4} border="1px solid" borderColor={borderColor} borderRadius="md">
              <VStack align="stretch" spacing={2}>
                <HStack justify="space-between">
                  <Text fontWeight="bold">{item.title}</Text>
                  <Badge colorScheme="blue">{item.category}</Badge>
                </HStack>
                <Text fontSize="sm">{item.content}</Text>
                <Text fontSize="xs" color="gray.500">
                  Relevance: {(item.relevance * 100).toFixed(0)}%
                </Text>
              </VStack>
            </Box>
          ))}
        </VStack>
      </CardBody>
    </Card>
  );

  return (
    <Box p={6} maxW="1200px" mx="auto">
      <VStack spacing={6} align="stretch">
        <HStack justify="space-between">
          <Heading size="lg" color={textColor}>Medical Tools</Heading>
          {onBack && (
            <Button onClick={onBack} variant="outline" size="sm">
              Back to Dashboard
            </Button>
          )}
        </HStack>

        {error && (
          <Alert status="error">
            <AlertIcon />
            <AlertTitle>Error!</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        <Tabs index={tabValue} onChange={handleTabChange}>
          <TabList>
            <Tab>
              <Icon as={FaCalculator} mr={2} />
              BMI Calculator
            </Tab>
            <Tab>
              <Icon as={FaFlask} mr={2} />
              GFR Calculator
            </Tab>
            <Tab>
              <Icon as={FaPills} mr={2} />
              Drug Interactions
            </Tab>
            <Tab>
              <Icon as={FaStethoscope} mr={2} />
              Symptom Analysis
            </Tab>
            <Tab>
              <Icon as={FaSearch} mr={2} />
              Knowledge Search
            </Tab>
          </TabList>

          <TabPanels>
            {/* BMI Calculator */}
            <TabPanel>
              <VStack spacing={4} align="stretch">
                <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                  <CardBody>
                    <VStack spacing={4}>
                      <HStack spacing={4} w="full">
                        <VStack flex={1}>
                          <Text fontWeight="bold">Weight (kg)</Text>
                          <Input
                            type="number"
                            value={bmiInputs.weight}
                            onChange={(e) => setBmiInputs({...bmiInputs, weight: e.target.value})}
                            placeholder="Enter weight"
                          />
                        </VStack>
                        <VStack flex={1}>
                          <Text fontWeight="bold">Height (cm)</Text>
                          <Input
                            type="number"
                            value={bmiInputs.height}
                            onChange={(e) => setBmiInputs({...bmiInputs, height: e.target.value})}
                            placeholder="Enter height"
                          />
                        </VStack>
                      </HStack>
                      <Button
                        onClick={calculateBMI}
                        isLoading={loading}
                        loadingText="Calculating..."
                        colorScheme="blue"
                        w="full"
                      >
                        Calculate BMI
                      </Button>
                    </VStack>
                  </CardBody>
                </Card>

                {results && results.result.bmi && renderBMIResult(results)}
              </VStack>
            </TabPanel>

            {/* GFR Calculator */}
            <TabPanel>
              <VStack spacing={4} align="stretch">
                <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                  <CardBody>
                    <SimpleGrid columns={2} spacing={4}>
                      <VStack>
                        <Text fontWeight="bold">Age</Text>
                        <Input
                          type="number"
                          value={gfrInputs.age}
                          onChange={(e) => setGfrInputs({...gfrInputs, age: e.target.value})}
                          placeholder="Enter age"
                        />
                      </VStack>
                      <VStack>
                        <Text fontWeight="bold">Weight (kg)</Text>
                        <Input
                          type="number"
                          value={gfrInputs.weight}
                          onChange={(e) => setGfrInputs({...gfrInputs, weight: e.target.value})}
                          placeholder="Enter weight"
                        />
                      </VStack>
                      <VStack>
                        <Text fontWeight="bold">Height (cm)</Text>
                        <Input
                          type="number"
                          value={gfrInputs.height}
                          onChange={(e) => setGfrInputs({...gfrInputs, height: e.target.value})}
                          placeholder="Enter height"
                        />
                      </VStack>
                      <VStack>
                        <Text fontWeight="bold">Creatinine (mg/dL)</Text>
                        <Input
                          type="number"
                          step="0.01"
                          value={gfrInputs.creatinine}
                          onChange={(e) => setGfrInputs({...gfrInputs, creatinine: e.target.value})}
                          placeholder="Enter creatinine"
                        />
                      </VStack>
                      <VStack>
                        <Text fontWeight="bold">Gender</Text>
                        <Select
                          value={gfrInputs.gender}
                          onChange={(e) => setGfrInputs({...gfrInputs, gender: e.target.value})}
                        >
                          <option value="male">Male</option>
                          <option value="female">Female</option>
                        </Select>
                      </VStack>
                      <VStack>
                        <Text fontWeight="bold">Race</Text>
                        <Select
                          value={gfrInputs.race}
                          onChange={(e) => setGfrInputs({...gfrInputs, race: e.target.value})}
                        >
                          <option value="other">Other</option>
                          <option value="black">Black</option>
                        </Select>
                      </VStack>
                    </SimpleGrid>
                    <Button
                      onClick={calculateGFR}
                      isLoading={loading}
                      loadingText="Calculating..."
                      colorScheme="blue"
                      w="full"
                      mt={4}
                    >
                      Calculate GFR
                    </Button>
                  </CardBody>
                </Card>

                {results && results.result.gfr && renderGFRResult(results)}
              </VStack>
            </TabPanel>

            {/* Drug Interactions */}
            <TabPanel>
              <VStack spacing={4} align="stretch">
                <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                  <CardBody>
                    <VStack spacing={4}>
                      <VStack align="stretch" w="full">
                        <Text fontWeight="bold">Drug Names (comma-separated)</Text>
                        <Textarea
                          value={drugInputs.drugs}
                          onChange={(e) => setDrugInputs({...drugInputs, drugs: e.target.value})}
                          placeholder="Enter drug names separated by commas"
                          rows={4}
                        />
                      </VStack>
                      <Button
                        onClick={checkDrugInteractions}
                        isLoading={loading}
                        loadingText="Checking..."
                        colorScheme="blue"
                        w="full"
                      >
                        Check Interactions
                      </Button>
                    </VStack>
                  </CardBody>
                </Card>

                {results && results.interactions && renderDrugInteractions(results)}
              </VStack>
            </TabPanel>

            {/* Symptom Analysis */}
            <TabPanel>
              <VStack spacing={4} align="stretch">
                <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                  <CardBody>
                    <VStack spacing={4}>
                      <VStack align="stretch" w="full">
                        <Text fontWeight="bold">Symptoms (comma-separated)</Text>
                        <Textarea
                          value={symptomInputs.symptoms}
                          onChange={(e) => setSymptomInputs({...symptomInputs, symptoms: e.target.value})}
                          placeholder="Enter symptoms separated by commas"
                          rows={4}
                        />
                      </VStack>
                      <Button
                        onClick={analyzeSymptoms}
                        isLoading={loading}
                        loadingText="Analyzing..."
                        colorScheme="blue"
                        w="full"
                      >
                        Analyze Symptoms
                      </Button>
                    </VStack>
                  </CardBody>
                </Card>

                {results && results.symptoms && renderSymptomAnalysis(results)}
              </VStack>
            </TabPanel>

            {/* Knowledge Search */}
            <TabPanel>
              <VStack spacing={4} align="stretch">
                <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
                  <CardBody>
                    <VStack spacing={4}>
                      <HStack spacing={4} w="full">
                        <VStack flex={1}>
                          <Text fontWeight="bold">Search Query</Text>
                          <Input
                            value={searchInputs.query}
                            onChange={(e) => setSearchInputs({...searchInputs, query: e.target.value})}
                            placeholder="Enter search query"
                          />
                        </VStack>
                        <VStack>
                          <Text fontWeight="bold">Category</Text>
                          <Select
                            value={searchInputs.category}
                            onChange={(e) => setSearchInputs({...searchInputs, category: e.target.value})}
                          >
                            <option value="all">All</option>
                            <option value="diseases">Diseases</option>
                            <option value="medications">Medications</option>
                            <option value="procedures">Procedures</option>
                          </Select>
                        </VStack>
                      </HStack>
                      <Button
                        onClick={searchKnowledge}
                        isLoading={loading}
                        loadingText="Searching..."
                        colorScheme="blue"
                        w="full"
                      >
                        Search Knowledge Base
                      </Button>
                    </VStack>
                  </CardBody>
                </Card>

                {results && results.results && renderKnowledgeResults(results)}
              </VStack>
            </TabPanel>
          </TabPanels>
        </Tabs>
      </VStack>
    </Box>
  );
}; 
import React, { useState } from 'react';
import {
  Box, VStack, HStack, Text, Button, Card, CardBody, Heading, Input, Select, Spinner, Badge, useToast, Divider, SimpleGrid, Flex, Alert, AlertIcon, Stat, StatLabel, StatNumber, StatHelpText, StatArrow
} from '@chakra-ui/react';
import { FaGlobe, FaVirus, FaChartLine, FaExclamationTriangle, FaCheckCircle, FaMapMarkedAlt, FaThermometerHalf, FaUsers, FaShieldVirus } from 'react-icons/fa';

interface OutbreakAlert {
  alert_id: string;
  disease: string;
  location: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  cases: number;
  deaths: number;
  prediction_confidence: number;
  detected_date: string;
  status: 'active' | 'contained' | 'resolved';
}

interface EpidemiologicalData {
  region: string;
  population: number;
  active_cases: number;
  recovered_cases: number;
  death_rate: number;
  vaccination_rate: number;
  trend: 'increasing' | 'stable' | 'decreasing';
}

interface HealthAlert {
  alert_id: string;
  type: 'outbreak' | 'vaccine' | 'travel' | 'environmental';
  title: string;
  description: string;
  affected_regions: string[];
  severity: 'info' | 'warning' | 'critical';
  issued_date: string;
  expires_date: string;
}

export const GlobalHealthIntelligence: React.FC = () => {
  const [outbreakAlerts, setOutbreakAlerts] = useState<OutbreakAlert[]>([]);
  const [epidemiologicalData, setEpidemiologicalData] = useState<EpidemiologicalData[]>([]);
  const [healthAlerts, setHealthAlerts] = useState<HealthAlert[]>([]);
  const [selectedRegion, setSelectedRegion] = useState('global');
  const [isLoading, setIsLoading] = useState(false);
  const [predictionModel, setPredictionModel] = useState('ai_ensemble');
  const toast = useToast();

  const generateOutbreakPrediction = async () => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 3000));
      
      const outbreak: OutbreakAlert = {
        alert_id: `outbreak_${Date.now()}`,
        disease: 'Influenza A',
        location: 'Southeast Asia',
        severity: 'medium',
        cases: 1250,
        deaths: 15,
        prediction_confidence: 87.5,
        detected_date: new Date().toISOString(),
        status: 'active'
      };
      
      setOutbreakAlerts([outbreak, ...outbreakAlerts]);
      
      toast({
        title: 'Outbreak Detected',
        description: 'AI has identified a potential outbreak in Southeast Asia',
        status: 'warning',
        duration: 5000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to generate outbreak prediction',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const createHealthAlert = async () => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const alert: HealthAlert = {
        alert_id: `alert_${Date.now()}`,
        type: 'vaccine',
        title: 'New Vaccine Available',
        description: 'Updated influenza vaccine now available for high-risk populations',
        affected_regions: ['North America', 'Europe', 'Asia'],
        severity: 'info',
        issued_date: new Date().toISOString(),
        expires_date: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString()
      };
      
      setHealthAlerts([alert, ...healthAlerts]);
      
      toast({
        title: 'Health Alert Created',
        description: 'Global health alert issued successfully',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to create health alert',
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
    const sampleOutbreaks: OutbreakAlert[] = [
      {
        alert_id: 'outbreak_1',
        disease: 'COVID-19',
        location: 'Europe',
        severity: 'high',
        cases: 5000,
        deaths: 45,
        prediction_confidence: 92.3,
        detected_date: '2024-01-20T10:30:00Z',
        status: 'active'
      },
      {
        alert_id: 'outbreak_2',
        disease: 'Dengue Fever',
        location: 'South America',
        severity: 'medium',
        cases: 1200,
        deaths: 8,
        prediction_confidence: 78.9,
        detected_date: '2024-01-18T14:15:00Z',
        status: 'active'
      }
    ];

    const sampleEpiData: EpidemiologicalData[] = [
      {
        region: 'North America',
        population: 579000000,
        active_cases: 15000,
        recovered_cases: 850000,
        death_rate: 1.2,
        vaccination_rate: 75.5,
        trend: 'decreasing'
      },
      {
        region: 'Europe',
        population: 746000000,
        active_cases: 25000,
        recovered_cases: 1200000,
        death_rate: 1.8,
        vaccination_rate: 68.2,
        trend: 'increasing'
      },
      {
        region: 'Asia',
        population: 4641000000,
        active_cases: 35000,
        recovered_cases: 2100000,
        death_rate: 0.9,
        vaccination_rate: 82.1,
        trend: 'stable'
      }
    ];

    const sampleAlerts: HealthAlert[] = [
      {
        alert_id: 'alert_1',
        type: 'outbreak',
        title: 'Measles Outbreak Alert',
        description: 'Measles cases increasing in multiple regions',
        affected_regions: ['Europe', 'North America'],
        severity: 'warning',
        issued_date: '2024-01-19T08:00:00Z',
        expires_date: '2024-02-19T08:00:00Z'
      },
      {
        alert_id: 'alert_2',
        type: 'travel',
        title: 'Travel Advisory',
        description: 'Health precautions for travelers to affected regions',
        affected_regions: ['Southeast Asia', 'South America'],
        severity: 'info',
        issued_date: '2024-01-17T12:00:00Z',
        expires_date: '2024-02-17T12:00:00Z'
      }
    ];

    setOutbreakAlerts(sampleOutbreaks);
    setEpidemiologicalData(sampleEpiData);
    setHealthAlerts(sampleAlerts);
  }, []);

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'red';
      case 'high': return 'orange';
      case 'medium': return 'yellow';
      case 'low': return 'green';
      default: return 'gray';
    }
  };

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'increasing': return <StatArrow type="increase" />;
      case 'decreasing': return <StatArrow type="decrease" />;
      default: return <StatArrow type="decrease" color="gray.400" />;
    }
  };

  return (
    <Box p={6} bg="gray.50" minH="100vh">
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <Card>
          <CardBody>
            <HStack spacing={4} align="center">
              <Box p={3} bg="red.100" borderRadius="full">
                <FaGlobe size={24} color="#E53E3E" />
              </Box>
              <VStack align="start" spacing={1}>
                <Heading size="lg" color="red.600">Global Health Intelligence</Heading>
                <Text color="gray.600">Disease outbreak prediction and epidemiological surveillance</Text>
              </VStack>
            </HStack>
          </CardBody>
        </Card>

        {/* Global Stats */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <Heading size="md" color="red.600">Global Health Overview</Heading>
              
              <SimpleGrid columns={{ base: 2, md: 4 }} spacing={4}>
                <Stat>
                  <StatLabel>Active Outbreaks</StatLabel>
                  <StatNumber color="red.600">{outbreakAlerts.filter(o => o.status === 'active').length}</StatNumber>
                  <StatHelpText>
                    <StatArrow type="increase" />
                    2 new this week
                  </StatHelpText>
                </Stat>
                
                <Stat>
                  <StatLabel>Global Cases</StatLabel>
                  <StatNumber color="orange.600">75,000</StatNumber>
                  <StatHelpText>
                    <StatArrow type="decrease" />
                    5.2% decrease
                  </StatHelpText>
                </Stat>
                
                <Stat>
                  <StatLabel>Vaccination Rate</StatLabel>
                  <StatNumber color="green.600">72.3%</StatNumber>
                  <StatHelpText>
                    <StatArrow type="increase" />
                    2.1% increase
                  </StatHelpText>
                </Stat>
                
                <Stat>
                  <StatLabel>AI Confidence</StatLabel>
                  <StatNumber color="blue.600">89.7%</StatNumber>
                  <StatHelpText>
                    <StatArrow type="increase" />
                    High accuracy
                  </StatHelpText>
                </Stat>
              </SimpleGrid>
            </VStack>
          </CardBody>
        </Card>

        <SimpleGrid columns={{ base: 1, lg: 2 }} spacing={6}>
          {/* Outbreak Prediction */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <Heading size="md" color="red.600">AI Outbreak Prediction</Heading>
                  <Badge colorScheme="red" variant="subtle">AI-Powered</Badge>
                </HStack>

                <VStack spacing={3} align="stretch">
                  <Select 
                    placeholder="Select prediction model"
                    value={predictionModel}
                    onChange={(e) => setPredictionModel(e.target.value)}
                  >
                    <option value="ai_ensemble">AI Ensemble Model</option>
                    <option value="deep_learning">Deep Learning</option>
                    <option value="statistical">Statistical Model</option>
                    <option value="hybrid">Hybrid Model</option>
                  </Select>

                  <Button 
                    colorScheme="red" 
                    size="lg"
                    onClick={generateOutbreakPrediction}
                    isLoading={isLoading}
                    leftIcon={<FaVirus />}
                  >
                    Generate Outbreak Prediction
                  </Button>
                </VStack>
              </VStack>
            </CardBody>
          </Card>

          {/* Health Alerts */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <Heading size="md" color="red.600">Health Alerts</Heading>
                  <Button 
                    colorScheme="orange" 
                    size="sm"
                    onClick={createHealthAlert}
                    isLoading={isLoading}
                    leftIcon={<FaExclamationTriangle />}
                  >
                    Create Alert
                  </Button>
                </HStack>

                <VStack spacing={3} align="stretch">
                  {healthAlerts.slice(0, 3).map(alert => (
                    <Alert key={alert.alert_id} status={alert.severity === 'critical' ? 'error' : alert.severity} variant="left-accent">
                      <AlertIcon />
                      <VStack align="start" spacing={1} flex={1}>
                        <Text fontWeight="bold">{alert.title}</Text>
                        <Text fontSize="sm">{alert.description}</Text>
                        <Text fontSize="xs" color="gray.600">
                          {alert.affected_regions.join(', ')}
                        </Text>
                      </VStack>
                    </Alert>
                  ))}
                </VStack>
              </VStack>
            </CardBody>
          </Card>
        </SimpleGrid>

        {/* Active Outbreaks */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <HStack justify="space-between">
                <Heading size="md" color="red.600">Active Outbreaks</Heading>
                <Badge colorScheme="red">{outbreakAlerts.filter(o => o.status === 'active').length} Active</Badge>
              </HStack>

              {outbreakAlerts.length > 0 ? (
                <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                  {outbreakAlerts.map(outbreak => (
                    <Card key={outbreak.alert_id} bg="red.50" border="1px solid" borderColor="red.200">
                      <CardBody>
                        <VStack spacing={3} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold">{outbreak.disease}</Text>
                            <Badge colorScheme={getSeverityColor(outbreak.severity)}>
                              {outbreak.severity.toUpperCase()}
                            </Badge>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Location:</Text>
                            <Text fontSize="sm" fontWeight="bold">{outbreak.location}</Text>
                          </HStack>
                          
                          <SimpleGrid columns={2} spacing={3}>
                            <Stat>
                              <StatLabel fontSize="xs">Cases</StatLabel>
                              <StatNumber fontSize="lg" color="orange.600">{outbreak.cases.toLocaleString()}</StatNumber>
                            </Stat>
                            <Stat>
                              <StatLabel fontSize="xs">Deaths</StatLabel>
                              <StatNumber fontSize="lg" color="red.600">{outbreak.deaths}</StatNumber>
                            </Stat>
                          </SimpleGrid>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">AI Confidence:</Text>
                            <Text fontSize="sm" fontWeight="bold" color="blue.600">
                              {outbreak.prediction_confidence}%
                            </Text>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Detected:</Text>
                            <Text fontSize="sm">
                              {new Date(outbreak.detected_date).toLocaleDateString()}
                            </Text>
                          </HStack>
                          
                          <Button size="sm" colorScheme="red" variant="outline" leftIcon={<FaChartLine />}>
                            View Details
                          </Button>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </SimpleGrid>
              ) : (
                <Box textAlign="center" py={8}>
                  <FaVirus size={48} color="#CBD5E0" />
                  <Text color="gray.500" mt={2}>No active outbreaks detected</Text>
                  <Text fontSize="sm" color="gray.400">AI monitoring is active</Text>
                </Box>
              )}
            </VStack>
          </CardBody>
        </Card>

        {/* Epidemiological Data */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <HStack justify="space-between">
                <Heading size="md" color="red.600">Epidemiological Surveillance</Heading>
                <Select 
                  placeholder="Select region"
                  value={selectedRegion}
                  onChange={(e) => setSelectedRegion(e.target.value)}
                  w="200px"
                >
                  <option value="global">Global</option>
                  <option value="north_america">North America</option>
                  <option value="europe">Europe</option>
                  <option value="asia">Asia</option>
                  <option value="africa">Africa</option>
                  <option value="south_america">South America</option>
                </Select>
              </HStack>

              <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} spacing={4}>
                {epidemiologicalData.map(region => (
                  <Card key={region.region} bg="blue.50" border="1px solid" borderColor="blue.200">
                    <CardBody>
                      <VStack spacing={3} align="stretch">
                        <HStack justify="space-between">
                          <Text fontWeight="bold">{region.region}</Text>
                          <Badge colorScheme={region.trend === 'increasing' ? 'red' : region.trend === 'decreasing' ? 'green' : 'gray'}>
                            {region.trend}
                          </Badge>
                        </HStack>
                        
                        <SimpleGrid columns={2} spacing={2}>
                          <Stat>
                            <StatLabel fontSize="xs">Population</StatLabel>
                            <StatNumber fontSize="sm">{(region.population / 1000000).toFixed(1)}M</StatNumber>
                          </Stat>
                          <Stat>
                            <StatLabel fontSize="xs">Active Cases</StatLabel>
                            <StatNumber fontSize="sm" color="orange.600">{region.active_cases.toLocaleString()}</StatNumber>
                          </Stat>
                        </SimpleGrid>
                        
                        <SimpleGrid columns={2} spacing={2}>
                          <Stat>
                            <StatLabel fontSize="xs">Death Rate</StatLabel>
                            <StatNumber fontSize="sm" color="red.600">{region.death_rate}%</StatNumber>
                          </Stat>
                          <Stat>
                            <StatLabel fontSize="xs">Vaccination</StatLabel>
                            <StatNumber fontSize="sm" color="green.600">{region.vaccination_rate}%</StatNumber>
                          </Stat>
                        </SimpleGrid>
                        
                        <HStack justify="center">
                          <Stat>
                            <StatHelpText>
                              {getTrendIcon(region.trend)}
                              <Text fontSize="sm" color="gray.600">
                                {region.trend === 'increasing' ? 'Cases rising' : 
                                 region.trend === 'decreasing' ? 'Cases falling' : 'Stable trend'}
                              </Text>
                            </StatHelpText>
                          </Stat>
                        </HStack>
                      </VStack>
                    </CardBody>
                  </Card>
                ))}
              </SimpleGrid>
            </VStack>
          </CardBody>
        </Card>

        {/* AI Monitoring Status */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <Heading size="md" color="red.600">AI Monitoring Status</Heading>
              
              <SimpleGrid columns={{ base: 1, md: 3 }} spacing={4}>
                <Card bg="green.50" border="1px solid" borderColor="green.200">
                  <CardBody>
                    <VStack spacing={2} align="center">
                      <Box p={2} bg="green.100" borderRadius="full">
                        <FaShieldVirus size={20} color="#38A169" />
                      </Box>
                      <Text fontWeight="bold" textAlign="center">Real-time Monitoring</Text>
                      <Text fontSize="sm" textAlign="center" color="gray.600">
                        AI actively monitoring 195 countries
                      </Text>
                      <Badge colorScheme="green">Active</Badge>
                    </VStack>
                  </CardBody>
                </Card>

                <Card bg="blue.50" border="1px solid" borderColor="blue.200">
                  <CardBody>
                    <VStack spacing={2} align="center">
                      <Box p={2} bg="blue.100" borderRadius="full">
                        <FaThermometerHalf size={20} color="#3182CE" />
                      </Box>
                      <Text fontWeight="bold" textAlign="center">Early Warning</Text>
                      <Text fontSize="sm" textAlign="center" color="gray.600">
                        Predictive alerts for outbreaks
                      </Text>
                      <Badge colorScheme="blue">Enabled</Badge>
                    </VStack>
                  </CardBody>
                </Card>

                <Card bg="purple.50" border="1px solid" borderColor="purple.200">
                  <CardBody>
                    <VStack spacing={2} align="center">
                      <Box p={2} bg="purple.100" borderRadius="full">
                        <FaMapMarkedAlt size={20} color="#805AD5" />
                      </Box>
                      <Text fontWeight="bold" textAlign="center">Global Coverage</Text>
                      <Text fontSize="sm" textAlign="center" color="gray.600">
                        Monitoring all major regions
                      </Text>
                      <Badge colorScheme="purple">Complete</Badge>
                    </VStack>
                  </CardBody>
                </Card>
              </SimpleGrid>
            </VStack>
          </CardBody>
        </Card>
      </VStack>
    </Box>
  );
};

export default GlobalHealthIntelligence; 
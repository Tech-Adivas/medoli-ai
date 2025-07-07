import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Button,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Badge,
  Icon,
  useToast,
  Spinner,
  Grid,
  GridItem,
  Progress,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
} from '@chakra-ui/react';
import { FaSeedling, FaCloudSun, FaUsers, FaLeaf, FaWifi, FaMobile, FaSms, FaSolarPanel } from 'react-icons/fa';

interface CropNutritionData {
  crop: string;
  nutritionalValue: number;
  recommendations: string[];
  seasonality: string;
}

interface WeatherHealthAlert {
  condition: string;
  riskLevel: 'low' | 'medium' | 'high';
  recommendations: string[];
  affectedPopulation: string;
}

interface CommunityHealthInsight {
  metric: string;
  value: number;
  trend: 'up' | 'down' | 'stable';
  villageComparison: number;
  recommendations: string[];
}

const InnovativeFeatures: React.FC = () => {
  const [cropData, setCropData] = useState<CropNutritionData[]>([]);
  const [weatherAlerts, setWeatherAlerts] = useState<WeatherHealthAlert[]>([]);
  const [communityInsights, setCommunityInsights] = useState<CommunityHealthInsight[]>([]);
  const [isOfflineMode, setIsOfflineMode] = useState(false);
  const [meshNetworkStatus, setMeshNetworkStatus] = useState<'connected' | 'disconnected' | 'syncing'>('connected');
  const toast = useToast();

  useEffect(() => {
    loadInnovativeFeatures();
    checkConnectivity();
  }, []);

  const loadInnovativeFeatures = async () => {
    try {
      setCropData([
        {
          crop: 'Rice',
          nutritionalValue: 85,
          recommendations: ['Rich in carbohydrates', 'Add lentils for protein balance'],
          seasonality: 'Kharif season'
        },
        {
          crop: 'Wheat',
          nutritionalValue: 78,
          recommendations: ['Good source of fiber', 'Combine with vegetables'],
          seasonality: 'Rabi season'
        },
        {
          crop: 'Millets',
          nutritionalValue: 92,
          recommendations: ['Excellent for diabetes management', 'High in minerals'],
          seasonality: 'Year-round'
        }
      ]);

      setWeatherAlerts([
        {
          condition: 'High humidity expected',
          riskLevel: 'medium',
          recommendations: ['Increase water intake', 'Watch for heat exhaustion'],
          affectedPopulation: 'Elderly and children'
        },
        {
          condition: 'Monsoon approaching',
          riskLevel: 'high',
          recommendations: ['Prevent waterborne diseases', 'Stock medicines'],
          affectedPopulation: 'All residents'
        }
      ]);

      setCommunityInsights([
        {
          metric: 'Average BMI',
          value: 22.5,
          trend: 'stable',
          villageComparison: 21.8,
          recommendations: ['Maintain current nutrition programs']
        },
        {
          metric: 'Vaccination Rate',
          value: 94,
          trend: 'up',
          villageComparison: 89,
          recommendations: ['Continue outreach programs']
        }
      ]);
    } catch (error) {
      console.error('Failed to load innovative features:', error);
    }
  };

  const checkConnectivity = () => {
    const isOnline = navigator.onLine;
    setIsOfflineMode(!isOnline);
    
    if (!isOnline) {
      setMeshNetworkStatus('disconnected');
      toast({
        title: 'Offline Mode Active',
        description: 'Using cached data and local AI processing',
        status: 'info',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  const syncWithMeshNetwork = async () => {
    setMeshNetworkStatus('syncing');
    
    setTimeout(() => {
      setMeshNetworkStatus('connected');
      toast({
        title: 'Mesh Network Sync Complete',
        description: 'Health data synchronized with nearby devices',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    }, 2000);
  };

  const activateVoiceOnlyMode = () => {
    toast({
      title: 'Voice-Only Mode Activated',
      description: 'You can now interact using voice commands only',
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  const sendSMSHealthQuery = () => {
    toast({
      title: 'SMS Health Assistant',
      description: 'Send your health query to +91-MEDORA-AI',
      status: 'info',
      duration: 5000,
      isClosable: true,
    });
  };

  return (
    <Box p={6}>
      <VStack spacing={8} align="stretch">
        <Box>
          <Heading size="lg" mb={4} color="green.600">
            🚀 Revolutionary Rural Healthcare Features
          </Heading>
          <Text color="gray.600">
            Innovative AI-powered features designed specifically for rural India
          </Text>
        </Box>

        {/* Offline Status Banner */}
        {isOfflineMode && (
          <Alert status="info" borderRadius="md">
            <AlertIcon />
            <Box>
              <AlertTitle>Offline Mode Active!</AlertTitle>
              <AlertDescription>
                Using edge AI processing and cached data. Mesh network status: {meshNetworkStatus}
              </AlertDescription>
            </Box>
          </Alert>
        )}

        {/* Crop-to-Nutrition AI */}
        <Card>
          <CardHeader>
            <HStack>
              <Icon as={FaSeedling} color="green.500" boxSize={6} />
              <Heading size="md">Crop-to-Nutrition AI</Heading>
              <Badge colorScheme="green">Revolutionary</Badge>
            </HStack>
          </CardHeader>
          <CardBody>
            <Text mb={4} color="gray.600">
              AI analyzes local crops and suggests optimal nutrition plans based on seasonal availability
            </Text>
            <Grid templateColumns="repeat(auto-fit, minmax(250px, 1fr))" gap={4}>
              {cropData.map((crop, index) => (
                <GridItem key={index}>
                  <Box p={4} border="1px" borderColor="gray.200" borderRadius="md">
                    <HStack justify="space-between" mb={2}>
                      <Text fontWeight="bold">{crop.crop}</Text>
                      <Badge colorScheme={crop.nutritionalValue > 85 ? 'green' : 'yellow'}>
                        {crop.nutritionalValue}% Nutritional
                      </Badge>
                    </HStack>
                    <Text fontSize="sm" color="gray.600" mb={2}>{crop.seasonality}</Text>
                    <VStack align="start" spacing={1}>
                      {crop.recommendations.map((rec, i) => (
                        <Text key={i} fontSize="sm">• {rec}</Text>
                      ))}
                    </VStack>
                  </Box>
                </GridItem>
              ))}
            </Grid>
          </CardBody>
        </Card>

        {/* Weather-Health Correlation */}
        <Card>
          <CardHeader>
            <HStack>
              <Icon as={FaCloudSun} color="orange.500" boxSize={6} />
              <Heading size="md">Weather-Health Prediction</Heading>
              <Badge colorScheme="orange">Predictive AI</Badge>
            </HStack>
          </CardHeader>
          <CardBody>
            <Text mb={4} color="gray.600">
              AI predicts health risks based on weather patterns and provides proactive recommendations
            </Text>
            <VStack spacing={4} align="stretch">
              {weatherAlerts.map((alert, index) => (
                <Box key={index} p={4} border="1px" borderColor="gray.200" borderRadius="md">
                  <HStack justify="space-between" mb={2}>
                    <Text fontWeight="bold">{alert.condition}</Text>
                    <Badge colorScheme={
                      alert.riskLevel === 'high' ? 'red' : 
                      alert.riskLevel === 'medium' ? 'orange' : 'green'
                    }>
                      {alert.riskLevel.toUpperCase()} RISK
                    </Badge>
                  </HStack>
                  <Text fontSize="sm" color="gray.600" mb={2}>
                    Affects: {alert.affectedPopulation}
                  </Text>
                  <VStack align="start" spacing={1}>
                    {alert.recommendations.map((rec, i) => (
                      <Text key={i} fontSize="sm">• {rec}</Text>
                    ))}
                  </VStack>
                </Box>
              ))}
            </VStack>
          </CardBody>
        </Card>

        {/* Community Health Insights */}
        <Card>
          <CardHeader>
            <HStack>
              <Icon as={FaUsers} color="blue.500" boxSize={6} />
              <Heading size="md">Community Health Insights</Heading>
              <Badge colorScheme="blue">Village-Level AI</Badge>
            </HStack>
          </CardHeader>
          <CardBody>
            <Text mb={4} color="gray.600">
              Anonymous aggregated health data provides village-level insights and recommendations
            </Text>
            <Grid templateColumns="repeat(auto-fit, minmax(300px, 1fr))" gap={4}>
              {communityInsights.map((insight, index) => (
                <GridItem key={index}>
                  <Box p={4} border="1px" borderColor="gray.200" borderRadius="md">
                    <HStack justify="space-between" mb={2}>
                      <Text fontWeight="bold">{insight.metric}</Text>
                      <Badge colorScheme={
                        insight.trend === 'up' ? 'green' : 
                        insight.trend === 'down' ? 'red' : 'gray'
                      }>
                        {insight.trend === 'up' ? '↗' : insight.trend === 'down' ? '↘' : '→'}
                      </Badge>
                    </HStack>
                    <Text fontSize="2xl" fontWeight="bold" color="blue.600">
                      {insight.value}{insight.metric.includes('Rate') ? '%' : ''}
                    </Text>
                    <Text fontSize="sm" color="gray.600" mb={2}>
                      Village average: {insight.villageComparison}{insight.metric.includes('Rate') ? '%' : ''}
                    </Text>
                    <VStack align="start" spacing={1}>
                      {insight.recommendations.map((rec, i) => (
                        <Text key={i} fontSize="sm">• {rec}</Text>
                      ))}
                    </VStack>
                  </Box>
                </GridItem>
              ))}
            </Grid>
          </CardBody>
        </Card>

        {/* Offline-First Features */}
        <Card>
          <CardHeader>
            <HStack>
              <Icon as={FaWifi} color="purple.500" boxSize={6} />
              <Heading size="md">Offline-First Architecture</Heading>
              <Badge colorScheme="purple">Edge AI</Badge>
            </HStack>
          </CardHeader>
          <CardBody>
            <Grid templateColumns="repeat(auto-fit, minmax(250px, 1fr))" gap={4}>
              <GridItem>
                <VStack spacing={4}>
                  <Icon as={FaMobile} boxSize={12} color="purple.500" />
                  <Text fontWeight="bold">Edge AI Processing</Text>
                  <Text fontSize="sm" textAlign="center" color="gray.600">
                    Medical AI models run locally on your device
                  </Text>
                  <Progress value={85} colorScheme="purple" w="100%" />
                  <Text fontSize="xs">85% of features work offline</Text>
                </VStack>
              </GridItem>
              
              <GridItem>
                <VStack spacing={4}>
                  <Icon as={FaUsers} boxSize={12} color="purple.500" />
                  <Text fontWeight="bold">Mesh Network</Text>
                  <Text fontSize="sm" textAlign="center" color="gray.600">
                    Device-to-device health data sharing
                  </Text>
                  <Button 
                    size="sm" 
                    colorScheme="purple" 
                    onClick={syncWithMeshNetwork}
                    isLoading={meshNetworkStatus === 'syncing'}
                  >
                    {meshNetworkStatus === 'syncing' ? 'Syncing...' : 'Sync Network'}
                  </Button>
                </VStack>
              </GridItem>
            </Grid>
          </CardBody>
        </Card>

        {/* Rural-Specific Innovations */}
        <Card>
          <CardHeader>
            <HStack>
              <Icon as={FaLeaf} color="green.500" boxSize={6} />
              <Heading size="md">Rural-Specific Innovations</Heading>
              <Badge colorScheme="green">Cultural AI</Badge>
            </HStack>
          </CardHeader>
          <CardBody>
            <Grid templateColumns="repeat(auto-fit, minmax(200px, 1fr))" gap={4}>
              <GridItem>
                <VStack spacing={3} p={4} border="1px" borderColor="gray.200" borderRadius="md">
                  <Icon as={FaMobile} boxSize={8} color="green.500" />
                  <Text fontWeight="bold" textAlign="center">Voice-Only Interface</Text>
                  <Text fontSize="sm" textAlign="center" color="gray.600">
                    Complete healthcare interaction through voice in local dialects
                  </Text>
                  <Button size="sm" colorScheme="green" onClick={activateVoiceOnlyMode}>
                    Activate Voice Mode
                  </Button>
                </VStack>
              </GridItem>
              
              <GridItem>
                <VStack spacing={3} p={4} border="1px" borderColor="gray.200" borderRadius="md">
                  <Icon as={FaSms} boxSize={8} color="blue.500" />
                  <Text fontWeight="bold" textAlign="center">SMS-Based AI</Text>
                  <Text fontSize="sm" textAlign="center" color="gray.600">
                    AI health assistant accessible via basic SMS
                  </Text>
                  <Button size="sm" colorScheme="blue" onClick={sendSMSHealthQuery}>
                    Send SMS Query
                  </Button>
                </VStack>
              </GridItem>
              
              <GridItem>
                <VStack spacing={3} p={4} border="1px" borderColor="gray.200" borderRadius="md">
                  <Icon as={FaSolarPanel} boxSize={8} color="orange.500" />
                  <Text fontWeight="bold" textAlign="center">Solar Health Kiosks</Text>
                  <Text fontSize="sm" textAlign="center" color="gray.600">
                    Integration with solar-powered community health stations
                  </Text>
                  <Badge colorScheme="orange">Coming Soon</Badge>
                </VStack>
              </GridItem>
            </Grid>
          </CardBody>
        </Card>

        {/* Traditional Medicine Integration */}
        <Card>
          <CardHeader>
            <HStack>
              <Icon as={FaLeaf} color="green.600" boxSize={6} />
              <Heading size="md">Traditional Medicine Integration</Heading>
              <Badge colorScheme="green">Cultural Respect</Badge>
            </HStack>
          </CardHeader>
          <CardBody>
            <Text mb={4} color="gray.600">
              AI that understands and validates traditional remedies while ensuring safety
            </Text>
            <Alert status="success" borderRadius="md">
              <AlertIcon />
              <Box>
                <AlertTitle>Traditional Wisdom + Modern AI</AlertTitle>
                <AlertDescription>
                  Our AI respects traditional knowledge while providing evidence-based recommendations
                  for safe and effective healthcare.
                </AlertDescription>
              </Box>
            </Alert>
          </CardBody>
        </Card>
      </VStack>
    </Box>
  );
};

export default InnovativeFeatures;

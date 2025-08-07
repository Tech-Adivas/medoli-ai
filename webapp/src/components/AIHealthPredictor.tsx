import React, { useState, useEffect } from 'react';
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
  Progress,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  Avatar,
} from '@chakra-ui/react';
import { 
  FaBrain, 
  FaArrowLeft, 
  FaChartLine, 
  FaCrown,
  FaShieldAlt,
  FaClock,
  FaCheckCircle,
  FaExclamationTriangle,
  FaUserMd,
  FaHeartbeat,
  FaThermometerHalf,
  FaChartBar,
} from 'react-icons/fa';
import { FiTrendingUp, FiTrendingDown } from 'react-icons/fi';
import './AIHealthPredictor.css';

interface AIHealthPredictorProps {
  onBack?: () => void;
}

interface HealthMetric {
  name: string;
  current: number;
  predicted: number;
  trend: 'up' | 'down' | 'stable';
  unit: string;
  risk: 'low' | 'medium' | 'high';
}

export const AIHealthPredictor: React.FC<AIHealthPredictorProps> = ({ onBack }) => {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisComplete, setAnalysisComplete] = useState(false);
  const [healthMetrics, setHealthMetrics] = useState<HealthMetric[]>([
    {
      name: 'Blood Pressure',
      current: 120,
      predicted: 118,
      trend: 'down',
      unit: 'mmHg',
      risk: 'low'
    },
    {
      name: 'Heart Rate',
      current: 72,
      predicted: 70,
      trend: 'down',
      unit: 'bpm',
      risk: 'low'
    },
    {
      name: 'Blood Sugar',
      current: 95,
      predicted: 92,
      trend: 'down',
      unit: 'mg/dL',
      risk: 'low'
    },
    {
      name: 'Cholesterol',
      current: 180,
      predicted: 175,
      trend: 'down',
      unit: 'mg/dL',
      risk: 'medium'
    },
    {
      name: 'BMI',
      current: 24.5,
      predicted: 24.2,
      trend: 'down',
      unit: '',
      risk: 'low'
    },
    {
      name: 'Sleep Quality',
      current: 7.5,
      predicted: 7.8,
      trend: 'up',
      unit: 'hours',
      risk: 'low'
    }
  ]);
  const toast = useToast();

  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'gray.100');

  const startAnalysis = () => {
    setIsAnalyzing(true);
    setAnalysisComplete(false);
    
    // Simulate AI analysis
    setTimeout(() => {
      setIsAnalyzing(false);
      setAnalysisComplete(true);
      toast({
        title: 'AI Analysis Complete',
        description: 'Health predictions generated successfully',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    }, 3000);
  };

  const getRiskColor = (risk: HealthMetric['risk']) => {
    switch (risk) {
      case 'low': return 'green';
      case 'medium': return 'yellow';
      case 'high': return 'red';
      default: return 'gray';
    }
  };

  const getTrendIcon = (trend: HealthMetric['trend']) => {
    switch (trend) {
      case 'up': return FiTrendingUp;
      case 'down': return FiTrendingDown;
      default: return FaChartLine;
    }
  };

  const getTrendColor = (trend: HealthMetric['trend']) => {
    switch (trend) {
      case 'up': return 'green.500';
      case 'down': return 'blue.500';
      default: return 'gray.500';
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
              <Avatar size="sm" bg="purple.500" icon={<FaBrain />} />
              <VStack spacing={0} align="start">
                <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                  AI Health Predictor
                </Text>
                <Badge size="sm" variant="premium" fontSize="xs">
                  Predictive Analytics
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
          {/* Analysis Control */}
          <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
            <CardBody p={3}>
              <VStack spacing={3} align="stretch">
                <HStack justify="space-between">
                  <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                    AI Health Prediction
                  </Text>
                  <Badge size="sm" variant="premium">
                    Machine Learning
                  </Badge>
                </HStack>
                
                <Text fontSize="xs" color="gray.600">
                  Analyze your health data and predict future trends using advanced AI algorithms
                </Text>
                
                {!analysisComplete && (
                  <Button
                    size="sm"
                    variant="premium"
                    leftIcon={<FaBrain />}
                    onClick={startAnalysis}
                    isLoading={isAnalyzing}
                    loadingText="Analyzing..."
                  >
                    Start AI Analysis
                  </Button>
                )}
                
                {isAnalyzing && (
                  <VStack spacing={2}>
                    <Text fontSize="xs" color="gray.600">
                      AI is analyzing your health patterns...
                    </Text>
                    <Progress size="sm" isIndeterminate colorScheme="primary" w="full" />
                  </VStack>
                )}
              </VStack>
            </CardBody>
          </Card>

          {/* Health Metrics Grid */}
          {analysisComplete && (
            <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
              <CardBody p={3}>
                <VStack spacing={3} align="stretch">
                  <HStack justify="space-between">
                    <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                      Health Predictions (30 Days)
                    </Text>
                    <Badge size="sm" colorScheme="green" variant="subtle">
                      AI Generated
                    </Badge>
                  </HStack>
                  
                  <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} spacing={3}>
                    {healthMetrics.map((metric, index) => (
                      <Card key={index} size="sm" variant="holographic">
                        <CardBody p={3}>
                          <VStack spacing={2} align="stretch">
                            <HStack justify="space-between">
                              <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                                {metric.name}
                              </Text>
                              <Badge size="sm" colorScheme={getRiskColor(metric.risk)} variant="subtle">
                                {metric.risk}
                              </Badge>
                            </HStack>
                            
                            <HStack justify="space-between">
                              <VStack spacing={0} align="start">
                                <Text fontSize="xs" color="gray.500">Current</Text>
                                <Text fontSize="sm" fontWeight="bold" color={textColor}>
                                  {metric.current}{metric.unit}
                                </Text>
                              </VStack>
                              
                              <VStack spacing={0} align="end">
                                <Text fontSize="xs" color="gray.500">Predicted</Text>
                                <Text fontSize="sm" fontWeight="bold" color={getTrendColor(metric.trend)}>
                                  {metric.predicted}{metric.unit}
                                </Text>
                              </VStack>
                            </HStack>
                            
                            <HStack spacing={1} justify="center">
                              <Icon as={getTrendIcon(metric.trend)} color={getTrendColor(metric.trend)} boxSize={3} />
                              <Text fontSize="xs" color={getTrendColor(metric.trend)} fontWeight="medium">
                                {metric.trend === 'up' ? 'Improving' : metric.trend === 'down' ? 'Decreasing' : 'Stable'}
                              </Text>
                            </HStack>
                          </VStack>
                        </CardBody>
                      </Card>
                    ))}
                  </SimpleGrid>
                </VStack>
              </CardBody>
            </Card>
          )}

          {/* Health Score */}
          {analysisComplete && (
            <Card variant="premium">
              <CardBody p={3}>
                <VStack spacing={3}>
                  <HStack spacing={2}>
                    <Icon as={FaChartBar} color="premium.600" boxSize={5} />
                    <Text fontSize="sm" fontWeight="semibold" color="premium.800">
                      Overall Health Score
                    </Text>
                  </HStack>
                  
                  <HStack spacing={4}>
                    <Stat>
                      <StatLabel fontSize="xs" color="premium.700">Current Score</StatLabel>
                      <StatNumber fontSize="2xl" color="premium.800">92</StatNumber>
                      <StatHelpText fontSize="xs" color="premium.700">
                        Excellent
                      </StatHelpText>
                    </Stat>
                    
                    <Stat>
                      <StatLabel fontSize="xs" color="premium.700">Predicted Score</StatLabel>
                      <StatNumber fontSize="2xl" color="premium.800">94</StatNumber>
                      <StatHelpText fontSize="xs" color="premium.700">
                        <StatArrow type="increase" />
                        +2 points
                      </StatHelpText>
                    </Stat>
                  </HStack>
                </VStack>
              </CardBody>
            </Card>
          )}

          {/* Recommendations */}
          {analysisComplete && (
            <Card bg={bgColor} border="1px solid" borderColor={borderColor}>
              <CardBody p={3}>
                <VStack spacing={3} align="stretch">
                  <HStack spacing={2}>
                    <Icon as={FaUserMd} color="blue.600" boxSize={4} />
                    <Text fontSize="sm" fontWeight="semibold" color="blue.800">
                      AI Recommendations
                    </Text>
                  </HStack>
                  
                  <SimpleGrid columns={{ base: 1, md: 2 }} spacing={3}>
                    <Card size="sm" variant="outline">
                      <CardBody p={2}>
                        <VStack spacing={1} align="start">
                          <HStack spacing={1}>
                            <Icon as={FaHeartbeat} color="green.600" boxSize={3} />
                            <Text fontSize="xs" fontWeight="semibold" color="green.800">
                              Exercise
                            </Text>
                          </HStack>
                          <Text fontSize="xs" color="gray.600">
                            Continue current routine, consider adding 10 min cardio
                          </Text>
                        </VStack>
                      </CardBody>
                    </Card>
                    
                    <Card size="sm" variant="outline">
                      <CardBody p={2}>
                        <VStack spacing={1} align="start">
                          <HStack spacing={1}>
                            <Icon as={FaThermometerHalf} color="blue.600" boxSize={3} />
                            <Text fontSize="xs" fontWeight="semibold" color="blue.800">
                              Diet
                            </Text>
                          </HStack>
                          <Text fontSize="xs" color="gray.600">
                            Reduce sodium intake, increase fiber consumption
                          </Text>
                        </VStack>
                      </CardBody>
                    </Card>
                  </SimpleGrid>
                </VStack>
              </CardBody>
            </Card>
          )}

          {/* Premium Features */}
          <SimpleGrid columns={{ base: 1, md: 3 }} spacing={3}>
            <Card variant="holographic">
              <CardBody p={3}>
                <VStack spacing={2}>
                  <Icon as={FaBrain} color="blue.600" boxSize={4} />
                  <Text fontSize="sm" fontWeight="semibold" color="blue.800">
                    Machine Learning
                  </Text>
                  <Text fontSize="xs" color="blue.700" textAlign="center">
                    Advanced predictive algorithms
                  </Text>
                </VStack>
              </CardBody>
            </Card>
            
            <Card variant="holographic">
              <CardBody p={3}>
                <VStack spacing={2}>
                  <Icon as={FaShieldAlt} color="green.600" boxSize={4} />
                  <Text fontSize="sm" fontWeight="semibold" color="green.800">
                    Data Privacy
                  </Text>
                  <Text fontSize="xs" color="green.700" textAlign="center">
                    Your health data is secure
                  </Text>
                </VStack>
              </CardBody>
            </Card>
            
            <Card variant="holographic">
              <CardBody p={3}>
                <VStack spacing={2}>
                  <Icon as={FaClock} color="purple.600" boxSize={4} />
                  <Text fontSize="sm" fontWeight="semibold" color="purple.800">
                    Real-time Updates
                  </Text>
                  <Text fontSize="xs" color="purple.700" textAlign="center">
                    Continuous health monitoring
                  </Text>
                </VStack>
              </CardBody>
            </Card>
          </SimpleGrid>
        </VStack>
      </Container>
    </Box>
  );
}; 
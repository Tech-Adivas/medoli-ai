import React, { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Text,
  Progress,
  Badge,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  VStack,
  HStack,
  Select,
  Button,
  useColorModeValue,
  Spinner,
  Alert,
  AlertIcon,
  Flex,
  Icon
} from '@chakra-ui/react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadialBarChart,
  RadialBar
} from 'recharts';
import {
  FaHeartbeat,
  FaBrain,
  FaLungs,
  FaEye,
  FaChartLine,
  FaChartBar,
  FaExclamationTriangle,
  FaCheckCircle,
  FaClock
} from 'react-icons/fa';
import { mcpService } from '../services/mcpService';
import { useNotification } from './NotificationSystem';
import { LoadingSpinner } from './LoadingStates';
import { GlassMorphismCard } from './UltimateUIPolish';

interface PredictiveData {
  diseaseRisk: {
    cardiovascular: number;
    diabetes: number;
    cancer: number;
    respiratory: number;
    neurological: number;
  };
  treatmentOutcome: {
    success_probability: number;
    recovery_time: number;
    complications_risk: number;
  };
  deteriorationRisk: {
    level: 'low' | 'moderate' | 'high' | 'critical';
    probability: number;
    timeframe: string;
    indicators: string[];
  };
  healthTrends: Array<{
    date: string;
    overall_health: number;
    vitals_score: number;
    symptoms_score: number;
    medication_adherence: number;
  }>;
  recommendations: Array<{
    type: 'lifestyle' | 'medication' | 'monitoring' | 'specialist';
    priority: 'low' | 'medium' | 'high' | 'urgent';
    description: string;
    impact: number;
  }>;
}

const MotionCard = motion(Card);

export const PredictiveAnalyticsDashboard: React.FC<{
  patientId?: string;
  timeframe?: string;
}> = ({ patientId, timeframe = '30_days' }) => {
  const [data, setData] = useState<PredictiveData | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedTimeframe, setSelectedTimeframe] = useState(timeframe);
  const [analysisType, setAnalysisType] = useState<'comprehensive' | 'focused'>('comprehensive');
  const [refreshing, setRefreshing] = useState(false);

  const { showNotification } = useNotification();
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.600');

  useEffect(() => {
    loadPredictiveData();
  }, [patientId, selectedTimeframe, analysisType]);

  const loadPredictiveData = async () => {
    try {
      setLoading(true);
      
      // Simulate health data (in real app, this would come from patient records)
      const healthData = {
        vitals: {
          heart_rate: [72, 75, 68, 80, 73],
          blood_pressure: [[120, 80], [118, 78], [125, 82], [115, 75]],
          temperature: [98.6, 98.4, 99.1, 98.8],
          oxygen_saturation: [98, 97, 99, 98]
        },
        symptoms: ['mild headache', 'fatigue', 'occasional dizziness'],
        medications: ['lisinopril', 'metformin'],
        lifestyle: {
          exercise_frequency: 3,
          sleep_hours: 7,
          stress_level: 6,
          diet_quality: 7
        },
        medical_history: ['hypertension', 'type_2_diabetes'],
        lab_results: {
          glucose: 145,
          cholesterol: 220,
          hba1c: 7.2
        }
      };

      // Get predictive analysis from MCP service
      const results = await mcpService.predictiveAnalysis(
        healthData,
        'disease_risk',
        {
          timeframe: selectedTimeframe,
          ensembleMode: analysisType === 'comprehensive'
        }
      );

      setData(results);
      
    } catch (error) {
      console.error('Failed to load predictive data:', error);
      showNotification({
        type: 'error',
        title: 'Analysis Failed',
        message: 'Unable to load predictive analytics. Please try again.'
      });
    } finally {
      setLoading(false);
    }
  };

  const refreshData = async () => {
    setRefreshing(true);
    await loadPredictiveData();
    setRefreshing(false);
    
    showNotification({
      type: 'success',
      title: 'Data Refreshed',
      message: 'Predictive analytics have been updated with latest data.'
    });
  };

  const getRiskColor = (risk: number): string => {
    if (risk < 0.3) return 'green';
    if (risk < 0.6) return 'yellow';
    if (risk < 0.8) return 'orange';
    return 'red';
  };

  const getRiskLevel = (risk: number): string => {
    if (risk < 0.3) return 'Low';
    if (risk < 0.6) return 'Moderate';
    if (risk < 0.8) return 'High';
    return 'Critical';
  };

  const getDeteriorationIcon = (level: string) => {
    switch (level) {
      case 'low': return FaCheckCircle;
      case 'moderate': return FaClock;
      case 'high': return FaExclamationTriangle;
      case 'critical': return FaExclamationTriangle;
      default: return FaCheckCircle;
    }
  };

  if (loading) {
    return <LoadingSpinner text="Loading predictive analytics..." />;
  }

  if (!data) {
    return (
      <Alert status="error">
        <AlertIcon />
        Failed to load predictive analytics data.
      </Alert>
    );
  }

  const diseaseRiskData = Object.entries(data.diseaseRisk).map(([disease, risk]) => ({
    name: disease.charAt(0).toUpperCase() + disease.slice(1),
    risk: Math.round(risk * 100),
    color: getRiskColor(risk)
  }));

  const COLORS = ['#4CAF50', '#FFC107', '#FF9800', '#F44336'];

  return (
    <Box p={6}>
      <Flex justify="space-between" align="center" mb={6}>
        <Heading size="lg" color="blue.600">
          🔮 Predictive Health Analytics
        </Heading>
        
        <HStack spacing={4}>
          <Select
            value={selectedTimeframe}
            onChange={(e) => setSelectedTimeframe(e.target.value)}
            w="150px"
          >
            <option value="7_days">7 Days</option>
            <option value="30_days">30 Days</option>
            <option value="90_days">90 Days</option>
            <option value="1_year">1 Year</option>
          </Select>
          
          <Select
            value={analysisType}
            onChange={(e) => setAnalysisType(e.target.value as 'comprehensive' | 'focused')}
            w="150px"
          >
            <option value="comprehensive">Comprehensive</option>
            <option value="focused">Focused</option>
          </Select>
          
          <Button
            colorScheme="blue"
            onClick={refreshData}
            isLoading={refreshing}
            leftIcon={<FaChartLine />}
          >
            Refresh
          </Button>
        </HStack>
      </Flex>

      <Grid templateColumns={{ base: '1fr', lg: 'repeat(3, 1fr)' }} gap={6} mb={6}>
        {/* Disease Risk Overview */}
        <GlassMorphismCard>
          <CardHeader>
            <Heading size="md" color="red.500">
              <Icon as={FaHeartbeat} mr={2} />
              Disease Risk Assessment
            </Heading>
          </CardHeader>
          <CardBody>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={diseaseRiskData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" fontSize={12} />
                <YAxis />
                <Tooltip formatter={(value) => [`${value}%`, 'Risk Level']} />
                <Bar dataKey="risk" fill="#8884d8" />
              </BarChart>
            </ResponsiveContainer>
          </CardBody>
        </GlassMorphismCard>

        {/* Treatment Outcome Prediction */}
        <GlassMorphismCard>
          <CardHeader>
            <Heading size="md" color="green.500">
              <Icon as={FaChartLine} mr={2} />
              Treatment Outcomes
            </Heading>
          </CardHeader>
          <CardBody>
            <VStack spacing={4}>
              <Stat>
                <StatLabel>Success Probability</StatLabel>
                <StatNumber color="green.500">
                  {Math.round(data.treatmentOutcome.success_probability * 100)}%
                </StatNumber>
                <StatHelpText>
                  <StatArrow type="increase" />
                  High confidence
                </StatHelpText>
              </Stat>
              
              <Stat>
                <StatLabel>Recovery Time</StatLabel>
                <StatNumber>{data.treatmentOutcome.recovery_time} days</StatNumber>
              </Stat>
              
              <Box w="100%">
                <Text fontSize="sm" mb={2}>Complications Risk</Text>
                <Progress
                  value={data.treatmentOutcome.complications_risk * 100}
                  colorScheme={getRiskColor(data.treatmentOutcome.complications_risk)}
                  size="lg"
                />
                <Text fontSize="xs" mt={1}>
                  {getRiskLevel(data.treatmentOutcome.complications_risk)} Risk
                </Text>
              </Box>
            </VStack>
          </CardBody>
        </GlassMorphismCard>

        {/* Deterioration Risk */}
        <GlassMorphismCard>
          <CardHeader>
            <Heading size="md" color="orange.500">
              <Icon as={getDeteriorationIcon(data.deteriorationRisk.level)} mr={2} />
              Deterioration Risk
            </Heading>
          </CardHeader>
          <CardBody>
            <VStack spacing={4}>
              <Badge
                colorScheme={getRiskColor(data.deteriorationRisk.probability)}
                fontSize="lg"
                p={2}
                borderRadius="md"
              >
                {data.deteriorationRisk.level.toUpperCase()}
              </Badge>
              
              <Text fontSize="2xl" fontWeight="bold" color={`${getRiskColor(data.deteriorationRisk.probability)}.500`}>
                {Math.round(data.deteriorationRisk.probability * 100)}%
              </Text>
              
              <Text fontSize="sm" color="gray.600">
                in next {data.deteriorationRisk.timeframe}
              </Text>
              
              <Box w="100%">
                <Text fontSize="sm" fontWeight="semibold" mb={2}>Key Indicators:</Text>
                {data.deteriorationRisk.indicators.map((indicator, index) => (
                  <Badge key={index} variant="outline" mr={1} mb={1}>
                    {indicator}
                  </Badge>
                ))}
              </Box>
            </VStack>
          </CardBody>
        </GlassMorphismCard>
      </Grid>

      <Grid templateColumns={{ base: '1fr', lg: '2fr 1fr' }} gap={6} mb={6}>
        {/* Health Trends Chart */}
        <GlassMorphismCard>
          <CardHeader>
            <Heading size="md" color="blue.500">
              📈 Health Trends Over Time
            </Heading>
          </CardHeader>
          <CardBody>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={data.healthTrends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis domain={[0, 100]} />
                <Tooltip />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="overall_health"
                  stroke="#8884d8"
                  strokeWidth={2}
                  name="Overall Health"
                />
                <Line
                  type="monotone"
                  dataKey="vitals_score"
                  stroke="#82ca9d"
                  strokeWidth={2}
                  name="Vitals Score"
                />
                <Line
                  type="monotone"
                  dataKey="symptoms_score"
                  stroke="#ffc658"
                  strokeWidth={2}
                  name="Symptoms Score"
                />
                <Line
                  type="monotone"
                  dataKey="medication_adherence"
                  stroke="#ff7300"
                  strokeWidth={2}
                  name="Medication Adherence"
                />
              </LineChart>
            </ResponsiveContainer>
          </CardBody>
        </GlassMorphismCard>

        {/* AI Recommendations */}
        <GlassMorphismCard>
          <CardHeader>
            <Heading size="md" color="purple.500">
              🤖 AI Recommendations
            </Heading>
          </CardHeader>
          <CardBody>
            <VStack spacing={3} align="stretch">
              {data.recommendations.map((rec, index) => (
                <MotionCard
                  key={index}
                  size="sm"
                  variant="outline"
                  borderColor={borderColor}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                >
                  <CardBody p={3}>
                    <HStack justify="space-between" mb={2}>
                      <Badge colorScheme={
                        rec.priority === 'urgent' ? 'red' :
                        rec.priority === 'high' ? 'orange' :
                        rec.priority === 'medium' ? 'yellow' : 'green'
                      }>
                        {rec.priority}
                      </Badge>
                      <Badge variant="outline">
                        {rec.type}
                      </Badge>
                    </HStack>
                    <Text fontSize="sm" mb={2}>
                      {rec.description}
                    </Text>
                    <Progress
                      value={rec.impact * 100}
                      size="sm"
                      colorScheme="blue"
                    />
                    <Text fontSize="xs" color="gray.500" mt={1}>
                      Impact: {Math.round(rec.impact * 100)}%
                    </Text>
                  </CardBody>
                </MotionCard>
              ))}
            </VStack>
          </CardBody>
        </GlassMorphismCard>
      </Grid>

      {/* Detailed Risk Breakdown */}
      <GlassMorphismCard>
        <CardHeader>
          <Heading size="md" color="indigo.500">
            🎯 Detailed Risk Analysis
          </Heading>
        </CardHeader>
        <CardBody>
          <Grid templateColumns={{ base: '1fr', md: 'repeat(2, 1fr)', lg: 'repeat(5, 1fr)' }} gap={4}>
            {Object.entries(data.diseaseRisk).map(([disease, risk]) => (
              <Box key={disease} textAlign="center">
                <Icon
                  as={
                    disease === 'cardiovascular' ? FaHeartbeat :
                    disease === 'neurological' ? FaBrain :
                    disease === 'respiratory' ? FaLungs :
                    disease === 'cancer' ? FaEye : FaHeartbeat
                  }
                  size="2xl"
                  color={`${getRiskColor(risk)}.500`}
                  mb={2}
                />
                <Text fontWeight="semibold" textTransform="capitalize">
                  {disease}
                </Text>
                <Text fontSize="2xl" fontWeight="bold" color={`${getRiskColor(risk)}.500`}>
                  {Math.round(risk * 100)}%
                </Text>
                <Badge colorScheme={getRiskColor(risk)} variant="subtle">
                  {getRiskLevel(risk)} Risk
                </Badge>
              </Box>
            ))}
          </Grid>
        </CardBody>
      </GlassMorphismCard>
    </Box>
  );
}; 
import React, { useState, useEffect } from 'react';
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
  Progress,
  useColorModeValue,
  Flex,
  Icon,
  SimpleGrid,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  CircularProgress,
  CircularProgressLabel,
  Divider,
  List,
  ListItem,
  ListIcon,
  Tooltip,
  Button,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Table,
  Thead,
  Tbody,
  Tr,
  Th,
  Td,
  TableContainer,
} from '@chakra-ui/react';
import { motion } from 'framer-motion';
import {
  FaChartLine,
  FaChartBar,
  FaChartPie,
  FaHeart,
  FaBrain,
  FaExclamationTriangle,
  FaCheckCircle,
  FaInfoCircle,
  FaUserMd,
  FaClock,
  FaThermometerHalf,
  FaEye,
  FaShieldAlt,
  FaStar,
  FaArrowUp,
  FaArrowDown,
  FaMinus,
  FaLightbulb,
  FaCalendarAlt,
  FaMapMarkerAlt,
  FaPhone,
  FaVideo,
  FaComment,
} from 'react-icons/fa';

interface SymptomData {
  name: string;
  severity: number;
  location: string[];
  duration: string;
  trend: 'improving' | 'stable' | 'worsening';
  confidence: number;
}

interface AnalysisResult {
  overallScore: number;
  riskLevel: 'low' | 'medium' | 'high' | 'critical';
  primaryConcerns: string[];
  recommendations: Array<{
    type: 'immediate' | 'short-term' | 'long-term';
    action: string;
    priority: 'high' | 'medium' | 'low';
    timeframe: string;
  }>;
  symptoms: SymptomData[];
  specialistRecommendations: Array<{
    specialty: string;
    urgency: 'immediate' | 'within-24h' | 'within-week' | 'routine';
    reason: string;
  }>;
  followUpSchedule: Array<{
    timeframe: string;
    action: string;
    type: 'self-monitor' | 'consultation' | 'test';
  }>;
}

interface EnhancedResultsVisualizationProps {
  analysisResult: AnalysisResult;
  selectedBodyParts: string[];
  symptomSeverities: Record<string, number>;
  onScheduleConsultation?: (specialty: string) => void;
  onExportReport?: () => void;
}

const MotionBox = motion(Box);
const MotionCard = motion(Card);

const EnhancedResultsVisualization: React.FC<EnhancedResultsVisualizationProps> = ({
  analysisResult,
  selectedBodyParts,
  symptomSeverities,
  onScheduleConsultation,
  onExportReport,
}) => {
  const [activeTab, setActiveTab] = useState(0);
  const [animationComplete, setAnimationComplete] = useState(false);
  
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedColor = useColorModeValue('gray.600', 'gray.400');
  const cardBg = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.600');
  const successColor = useColorModeValue('green.500', 'green.400');
  const warningColor = useColorModeValue('orange.500', 'orange.400');
  const errorColor = useColorModeValue('red.500', 'red.400');
  
  useEffect(() => {
    const timer = setTimeout(() => setAnimationComplete(true), 1000);
    return () => clearTimeout(timer);
  }, []);
  
  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'low': return 'green';
      case 'medium': return 'yellow';
      case 'high': return 'orange';
      case 'critical': return 'red';
      default: return 'gray';
    }
  };
  
  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'improving': return FaArrowDown;
      case 'worsening': return FaArrowUp;
      case 'stable': return FaMinus;
      default: return FaMinus;
    }
  };
  
  const getTrendColor = (trend: string) => {
    switch (trend) {
      case 'improving': return 'green';
      case 'worsening': return 'red';
      case 'stable': return 'blue';
      default: return 'gray';
    }
  };
  
  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': return 'red';
      case 'medium': return 'orange';
      case 'low': return 'green';
      default: return 'gray';
    }
  };
  
  const getUrgencyColor = (urgency: string) => {
    switch (urgency) {
      case 'immediate': return 'red';
      case 'within-24h': return 'orange';
      case 'within-week': return 'yellow';
      case 'routine': return 'green';
      default: return 'gray';
    }
  };
  
  return (
    <VStack spacing={8} align="stretch">
      {/* Header Section */}
      <MotionBox
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <Card bg={cardBg} borderRadius="2xl" boxShadow="xl" border="1px solid" borderColor={borderColor}>
          <CardHeader>
            <HStack spacing={4} justify="space-between">
              <HStack spacing={3}>
                <Icon as={FaChartLine} color="blue.500" boxSize={8} />
                <VStack align="start" spacing={0}>
                  <Heading size="lg" color={textColor}>
                    Analysis Results
                  </Heading>
                  <Text fontSize="sm" color={mutedColor}>
                    AI-powered comprehensive health assessment
                  </Text>
                </VStack>
              </HStack>
              <VStack align="end" spacing={1}>
                <Badge colorScheme={getRiskColor(analysisResult.riskLevel)} variant="solid" px={3} py={1} borderRadius="full">
                  {analysisResult.riskLevel.toUpperCase()} RISK
                </Badge>
                <Text fontSize="xs" color={mutedColor}>
                  Confidence: {Math.round(analysisResult.overallScore)}%
                </Text>
              </VStack>
            </HStack>
          </CardHeader>
        </Card>
      </MotionBox>
      
      {/* Main Dashboard */}
      <SimpleGrid columns={{ base: 1, md: 2, lg: 4 }} spacing={6}>
        {/* Overall Health Score */}
        <MotionCard
          bg={cardBg}
          borderRadius="xl"
          border="1px solid"
          borderColor={borderColor}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, delay: 0.1 }}
        >
          <CardBody textAlign="center">
            <CircularProgress
              value={analysisResult.overallScore}
              size="80px"
              color={getRiskColor(analysisResult.riskLevel) + '.500'}
              thickness="8px"
            >
              <CircularProgressLabel fontSize="lg" fontWeight="bold">
                {analysisResult.overallScore}%
              </CircularProgressLabel>
            </CircularProgress>
            <Text fontWeight="semibold" color={textColor} mt={2}>
              Health Score
            </Text>
            <Text fontSize="xs" color={mutedColor}>
              Based on AI analysis
            </Text>
          </CardBody>
        </MotionCard>
        
        {/* Symptoms Count */}
        <MotionCard
          bg={cardBg}
          borderRadius="xl"
          border="1px solid"
          borderColor={borderColor}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          <CardBody>
            <Stat>
              <StatLabel color={mutedColor}>Symptoms Analyzed</StatLabel>
              <StatNumber color={textColor}>{analysisResult.symptoms.length}</StatNumber>
              <StatHelpText color="blue.500">
                <StatArrow type="increase" />
                Comprehensive review
              </StatHelpText>
            </Stat>
          </CardBody>
        </MotionCard>
        
        {/* Body Areas */}
        <MotionCard
          bg={cardBg}
          borderRadius="xl"
          border="1px solid"
          borderColor={borderColor}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, delay: 0.3 }}
        >
          <CardBody>
            <Stat>
              <StatLabel color={mutedColor}>Affected Areas</StatLabel>
              <StatNumber color={textColor}>{selectedBodyParts.length}</StatNumber>
              <StatHelpText color="purple.500">
                <Icon as={FaMapMarkerAlt} mr={1} />
                Body regions
              </StatHelpText>
            </Stat>
          </CardBody>
        </MotionCard>
        
        {/* Recommendations */}
        <MotionCard
          bg={cardBg}
          borderRadius="xl"
          border="1px solid"
          borderColor={borderColor}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, delay: 0.4 }}
        >
          <CardBody>
            <Stat>
              <StatLabel color={mutedColor}>Recommendations</StatLabel>
              <StatNumber color={textColor}>{analysisResult.recommendations.length}</StatNumber>
              <StatHelpText color="green.500">
                <Icon as={FaLightbulb} mr={1} />
                Actionable insights
              </StatHelpText>
            </Stat>
          </CardBody>
        </MotionCard>
      </SimpleGrid>
      
      {/* Detailed Analysis Tabs */}
      <MotionBox
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.5 }}
      >
        <Card bg={cardBg} borderRadius="2xl" boxShadow="xl" border="1px solid" borderColor={borderColor}>
          <CardBody p={0}>
            <Tabs variant="enclosed" colorScheme="blue" index={activeTab} onChange={setActiveTab}>
              <TabList px={6} pt={4}>
                <Tab>
                  <HStack spacing={2}>
                    <Icon as={FaChartBar} />
                    <Text>📊 Symptom Analysis</Text>
                  </HStack>
                </Tab>
                <Tab>
                  <HStack spacing={2}>
                    <Icon as={FaUserMd} />
                    <Text>👨‍⚕️ Specialist Recommendations</Text>
                  </HStack>
                </Tab>
                <Tab>
                  <HStack spacing={2}>
                    <Icon as={FaCalendarAlt} />
                    <Text>📅 Follow-up Plan</Text>
                  </HStack>
                </Tab>
                <Tab>
                  <HStack spacing={2}>
                    <Icon as={FaLightbulb} />
                    <Text>💡 Action Items</Text>
                  </HStack>
                </Tab>
              </TabList>
              
              <TabPanels>
                {/* Symptom Analysis Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Heading size="md" color={textColor} mb={4}>
                        Symptom Severity Analysis
                      </Heading>
                      <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                        {analysisResult.symptoms.map((symptom, index) => (
                          <Card key={index} bg={useColorModeValue('gray.50', 'gray.700')} borderRadius="lg">
                            <CardBody>
                              <HStack justify="space-between" mb={2}>
                                <Text fontWeight="semibold" color={textColor}>
                                  {symptom.name}
                                </Text>
                                <Badge colorScheme={symptom.severity > 7 ? 'red' : symptom.severity > 4 ? 'orange' : 'green'}>
                                  {symptom.severity}/10
                                </Badge>
                              </HStack>
                              <Progress
                                value={symptom.severity * 10}
                                colorScheme={symptom.severity > 7 ? 'red' : symptom.severity > 4 ? 'orange' : 'green'}
                                size="sm"
                                borderRadius="full"
                                mb={2}
                              />
                              <HStack spacing={2} fontSize="xs">
                                <Icon as={getTrendIcon(symptom.trend)} color={getTrendColor(symptom.trend) + '.500'} />
                                <Text color={mutedColor}>{symptom.trend}</Text>
                                <Text color={mutedColor}>•</Text>
                                <Text color={mutedColor}>{symptom.duration}</Text>
                              </HStack>
                            </CardBody>
                          </Card>
                        ))}
                      </SimpleGrid>
                    </Box>
                    
                    {/* Primary Concerns */}
                    <Box>
                      <Heading size="md" color={textColor} mb={4}>
                        Primary Concerns
                      </Heading>
                      <List spacing={3}>
                        {analysisResult.primaryConcerns.map((concern, index) => (
                          <ListItem key={index}>
                            <ListIcon as={FaExclamationTriangle} color="orange.500" />
                            <Text display="inline" color={textColor}>
                              {concern}
                            </Text>
                          </ListItem>
                        ))}
                      </List>
                    </Box>
                  </VStack>
                </TabPanel>
                
                {/* Specialist Recommendations Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Heading size="md" color={textColor} mb={4}>
                        Recommended Specialists
                      </Heading>
                      <TableContainer>
                        <Table variant="simple">
                          <Thead>
                            <Tr>
                              <Th>Specialty</Th>
                              <Th>Urgency</Th>
                              <Th>Reason</Th>
                              <Th>Action</Th>
                            </Tr>
                          </Thead>
                          <Tbody>
                            {analysisResult.specialistRecommendations.map((rec, index) => (
                              <Tr key={index}>
                                <Td>
                                  <Text fontWeight="semibold" color={textColor}>
                                    {rec.specialty}
                                  </Text>
                                </Td>
                                <Td>
                                  <Badge colorScheme={getUrgencyColor(rec.urgency)} variant="solid">
                                    {rec.urgency}
                                  </Badge>
                                </Td>
                                <Td>
                                  <Text fontSize="sm" color={mutedColor}>
                                    {rec.reason}
                                  </Text>
                                </Td>
                                <Td>
                                  <Button
                                    size="sm"
                                    colorScheme="blue"
                                    variant="outline"
                                    leftIcon={<FaPhone />}
                                    onClick={() => onScheduleConsultation?.(rec.specialty)}
                                  >
                                    Schedule
                                  </Button>
                                </Td>
                              </Tr>
                            ))}
                          </Tbody>
                        </Table>
                      </TableContainer>
                    </Box>
                  </VStack>
                </TabPanel>
                
                {/* Follow-up Plan Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Heading size="md" color={textColor} mb={4}>
                        Follow-up Schedule
                      </Heading>
                      <VStack spacing={4} align="stretch">
                        {analysisResult.followUpSchedule.map((item, index) => (
                          <Card key={index} bg={useColorModeValue('blue.50', 'blue.900')} borderRadius="lg">
                            <CardBody>
                              <HStack justify="space-between">
                                <VStack align="start" spacing={1}>
                                  <Text fontWeight="semibold" color={textColor}>
                                    {item.action}
                                  </Text>
                                  <Text fontSize="sm" color={mutedColor}>
                                    {item.timeframe}
                                  </Text>
                                </VStack>
                                <Badge colorScheme={item.type === 'consultation' ? 'blue' : item.type === 'test' ? 'purple' : 'green'}>
                                  {item.type}
                                </Badge>
                              </HStack>
                            </CardBody>
                          </Card>
                        ))}
                      </VStack>
                    </Box>
                  </VStack>
                </TabPanel>
                
                {/* Action Items Tab */}
                <TabPanel>
                  <VStack spacing={6} align="stretch">
                    <Box>
                      <Heading size="md" color={textColor} mb={4}>
                        Recommended Actions
                      </Heading>
                      <VStack spacing={4} align="stretch">
                        {analysisResult.recommendations.map((rec, index) => (
                          <Card key={index} bg={useColorModeValue('gray.50', 'gray.700')} borderRadius="lg">
                            <CardBody>
                              <HStack justify="space-between" mb={2}>
                                <Badge colorScheme={getPriorityColor(rec.priority)} variant="solid">
                                  {rec.priority} priority
                                </Badge>
                                <Badge colorScheme="blue" variant="outline">
                                  {rec.type}
                                </Badge>
                              </HStack>
                              <Text fontWeight="semibold" color={textColor} mb={1}>
                                {rec.action}
                              </Text>
                              <Text fontSize="sm" color={mutedColor}>
                                Timeframe: {rec.timeframe}
                              </Text>
                            </CardBody>
                          </Card>
                        ))}
                      </VStack>
                    </Box>
                  </VStack>
                </TabPanel>
              </TabPanels>
            </Tabs>
          </CardBody>
        </Card>
      </MotionBox>
      
      {/* Action Buttons */}
      <MotionBox
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.8 }}
      >
        <HStack spacing={4} justify="center">
          <Button
            colorScheme="blue"
            size="lg"
            leftIcon={<FaVideo />}
            onClick={() => onScheduleConsultation?.('general')}
          >
            Schedule Consultation
          </Button>
          <Button
            colorScheme="green"
            variant="outline"
            size="lg"
            leftIcon={<FaChartLine />}
            onClick={onExportReport}
          >
            Export Report
          </Button>
        </HStack>
      </MotionBox>
    </VStack>
  );
};

export default EnhancedResultsVisualization; 
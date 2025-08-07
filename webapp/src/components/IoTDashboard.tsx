import React, { useState, useEffect, useCallback } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Button,
  Card,
  CardBody,
  Badge,
  Progress,
  useColorModeValue,
  SimpleGrid,
  Icon,
  Tooltip,
  useToast,
  Spinner,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Divider,
  CircularProgress,
  CircularProgressLabel,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  Tag,
  TagLabel,
  TagLeftIcon,
  Avatar,
  AvatarBadge,
  Switch,
  FormControl,
  FormLabel,
  Select,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  useDisclosure,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
  Flex,
  Center,
  Container,
  Heading,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
} from '@chakra-ui/react';
import {
  FaApple,
  FaHeartbeat,
  FaRunning,
  FaWeight,
  FaThermometerHalf,
  FaTint,
  FaBed,
  FaWifi,
  FaBatteryFull,
  FaBatteryHalf,
  FaBatteryQuarter,
  FaExclamationTriangle,
  FaCheckCircle,
  FaClock,
  FaChartLine,
  FaSync,
  FaPlus,
  FaSearch,
  FaCog,
  FaBell,
  FaShieldAlt,
  FaRocket,
  FaGem,
  FaFire,
  FaLightbulb,
  FaUserMd,
  FaStethoscope,
  FaMedkit,
  FaAmbulance,
  FaEye,
  FaLungs,
  FaHeart,
  FaBrain,
  FaFlask,
  FaAtom,
  FaCube,
  FaNetworkWired,
} from 'react-icons/fa';
import { AIService } from '../services/aiService';
// Chart.js imports removed due to missing dependencies
// import { Line, Bar, Doughnut } from 'react-chartjs-2';
// import {
//   Chart as ChartJS,
//   CategoryScale,
//   LinearScale,
//   PointElement,
//   LineElement,
//   BarElement,
//   Title,
//   Tooltip as ChartTooltip,
//   Legend,
//   ArcElement,
// } from 'chart.js';

// Register Chart.js components
// ChartJS.register(
//   CategoryScale,
//   LinearScale,
//   PointElement,
//   LineElement,
//   BarElement,
//   Title,
//   ChartTooltip,
//   Legend,
//   ArcElement
// );

interface IoTDevice {
  device_id: string;
  name: string;
  type: string;
  manufacturer: string;
  model: string;
  battery_level?: number;
  status: string;
  last_sync?: string;
  data_points_today: number;
  recent_alerts: number;
}

interface HealthMetric {
  timestamp: string;
  value: number | any;
  unit: string;
  confidence: number;
  metadata?: any;
}

interface HealthAlert {
  alert_id: string;
  device_id: string;
  device_name: string;
  timestamp: string;
  severity: string;
  metric_type: string;
  message: string;
  value: any;
  recommendations: string[];
  requires_immediate_attention: boolean;
}

interface IoTDashboardProps {
  onBack?: () => void;
}

export const IoTDashboard: React.FC<IoTDashboardProps> = ({ onBack }) => {
  const [devices, setDevices] = useState<IoTDevice[]>([]);
  const [selectedDevice, setSelectedDevice] = useState<IoTDevice | null>(null);
  const [deviceData, setDeviceData] = useState<{ [key: string]: HealthMetric[] }>({});
  const [healthAlerts, setHealthAlerts] = useState<HealthAlert[]>([]);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState<string | null>(null);
  const [realTimeEnabled, setRealTimeEnabled] = useState(true);
  const [selectedTimeRange, setSelectedTimeRange] = useState('24h');
  const [aiService] = useState(() => AIService.getInstance());
  
  const { isOpen, onOpen, onClose } = useDisclosure();
  const toast = useToast();

  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.600');
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedColor = useColorModeValue('gray.600', 'gray.400');
  const cardBg = useColorModeValue('white', 'gray.700');

  useEffect(() => {
    loadDevices();
    loadHealthAlerts();
    
    // Set up real-time updates
    const interval = setInterval(() => {
      if (realTimeEnabled) {
        refreshDeviceData();
      }
    }, 30000); // Update every 30 seconds

    return () => clearInterval(interval);
  }, [realTimeEnabled]);

  const loadDevices = async () => {
    setLoading(true);
    try {
      // Mock IoT devices data
      const mockDevices: IoTDevice[] = [
        {
          device_id: 'apple_watch_001',
          name: 'Apple Watch Series 9',
          type: 'smartwatch',
          manufacturer: 'Apple',
          model: 'Series 9',
          battery_level: 85,
          status: 'connected',
          last_sync: new Date().toISOString(),
          data_points_today: 1440,
          recent_alerts: 2
        },
        {
          device_id: 'fitbit_charge_001',
          name: 'Fitbit Charge 5',
          type: 'fitness_tracker',
          manufacturer: 'Fitbit',
          model: 'Charge 5',
          battery_level: 72,
          status: 'connected',
          last_sync: new Date(Date.now() - 5 * 60 * 1000).toISOString(),
          data_points_today: 1200,
          recent_alerts: 0
        },
        {
          device_id: 'omron_bp_001',
          name: 'Omron HeartGuide',
          type: 'blood_pressure_monitor',
          manufacturer: 'Omron',
          model: 'HeartGuide',
          battery_level: 45,
          status: 'connected',
          last_sync: new Date(Date.now() - 15 * 60 * 1000).toISOString(),
          data_points_today: 24,
          recent_alerts: 1
        },
        {
          device_id: 'freestyle_cgm_001',
          name: 'FreeStyle Libre 3',
          type: 'continuous_glucose_monitor',
          manufacturer: 'Abbott',
          model: 'Libre 3',
          battery_level: undefined,
          status: 'connected',
          last_sync: new Date(Date.now() - 2 * 60 * 1000).toISOString(),
          data_points_today: 288,
          recent_alerts: 3
        }
      ];

      setDevices(mockDevices);
      
      // Load data for each device
      for (const device of mockDevices) {
        await loadDeviceData(device.device_id);
      }

    } catch (error) {
      console.error('Failed to load devices:', error);
      toast({
        title: 'Error Loading Devices',
        description: 'Failed to load IoT devices. Please try again.',
        status: 'error',
        duration: 3000,
      });
    } finally {
      setLoading(false);
    }
  };

  const loadDeviceData = async (deviceId: string) => {
    try {
      // Generate mock health data
      const mockData = generateMockHealthData(deviceId);
      setDeviceData(prev => ({ ...prev, [deviceId]: mockData }));
    } catch (error) {
      console.error(`Failed to load data for device ${deviceId}:`, error);
    }
  };

  const generateMockHealthData = (deviceId: string): HealthMetric[] => {
    const data: HealthMetric[] = [];
    const now = new Date();
    
    // Generate data points for the last 24 hours
    for (let i = 0; i < 24; i++) {
      const timestamp = new Date(now.getTime() - i * 60 * 60 * 1000);
      
      if (deviceId.includes('apple_watch') || deviceId.includes('fitbit')) {
        // Heart rate data
        data.push({
          timestamp: timestamp.toISOString(),
          value: Math.floor(Math.random() * 40) + 60, // 60-100 bpm
          unit: 'bpm',
          confidence: 0.95
        });
        
        // Steps data
        data.push({
          timestamp: timestamp.toISOString(),
          value: Math.floor(Math.random() * 1000) + 500,
          unit: 'steps',
          confidence: 0.99
        });
      } else if (deviceId.includes('omron')) {
        // Blood pressure data
        data.push({
          timestamp: timestamp.toISOString(),
          value: {
            systolic: Math.floor(Math.random() * 40) + 110,
            diastolic: Math.floor(Math.random() * 20) + 70
          },
          unit: 'mmHg',
          confidence: 0.92
        });
      } else if (deviceId.includes('freestyle')) {
        // Blood glucose data
        data.push({
          timestamp: timestamp.toISOString(),
          value: Math.floor(Math.random() * 100) + 80,
          unit: 'mg/dL',
          confidence: 0.94
        });
      }
    }
    
    return data.reverse(); // Chronological order
  };

  const loadHealthAlerts = async () => {
    try {
      // Mock health alerts
      const mockAlerts: HealthAlert[] = [
        {
          alert_id: 'alert_001',
          device_id: 'apple_watch_001',
          device_name: 'Apple Watch Series 9',
          timestamp: new Date(Date.now() - 30 * 60 * 1000).toISOString(),
          severity: 'medium',
          metric_type: 'heart_rate',
          message: 'Elevated heart rate detected: 105 bpm',
          value: 105,
          recommendations: [
            'Take a few deep breaths and relax',
            'Check if you are experiencing stress',
            'Consider light exercise if feeling anxious'
          ],
          requires_immediate_attention: false
        },
        {
          alert_id: 'alert_002',
          device_id: 'freestyle_cgm_001',
          device_name: 'FreeStyle Libre 3',
          timestamp: new Date(Date.now() - 45 * 60 * 1000).toISOString(),
          severity: 'high',
          metric_type: 'blood_glucose',
          message: 'High blood glucose detected: 180 mg/dL',
          value: 180,
          recommendations: [
            'Check ketones if available',
            'Increase fluid intake',
            'Contact healthcare provider if levels persist'
          ],
          requires_immediate_attention: true
        },
        {
          alert_id: 'alert_003',
          device_id: 'omron_bp_001',
          device_name: 'Omron HeartGuide',
          timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
          severity: 'medium',
          metric_type: 'blood_pressure',
          message: 'Elevated blood pressure: 145/92 mmHg',
          value: { systolic: 145, diastolic: 92 },
          recommendations: [
            'Rest for 5 minutes and retake measurement',
            'Reduce sodium intake today',
            'Consider stress management techniques'
          ],
          requires_immediate_attention: false
        }
      ];

      setHealthAlerts(mockAlerts);
    } catch (error) {
      console.error('Failed to load health alerts:', error);
    }
  };

  const refreshDeviceData = async () => {
    for (const device of devices) {
      if (device.status === 'connected') {
        await loadDeviceData(device.device_id);
      }
    }
  };

  const syncDevice = async (deviceId: string) => {
    setSyncing(deviceId);
    try {
      await new Promise(resolve => setTimeout(resolve, 2000)); // Simulate sync
      await loadDeviceData(deviceId);
      
      toast({
        title: 'Sync Complete',
        description: 'Device data has been synchronized successfully.',
        status: 'success',
        duration: 3000,
      });
    } catch (error) {
      toast({
        title: 'Sync Failed',
        description: 'Failed to sync device data. Please try again.',
        status: 'error',
        duration: 3000,
      });
    } finally {
      setSyncing(null);
    }
  };

  const getDeviceIcon = (type: string) => {
    switch (type) {
      case 'smartwatch':
        return FaApple;
      case 'fitness_tracker':
        return FaRunning;
      case 'blood_pressure_monitor':
        return FaHeartbeat;
      case 'continuous_glucose_monitor':
        return FaTint;
      case 'smart_scale':
        return FaWeight;
      default:
        return FaStethoscope;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'connected':
        return 'green';
      case 'syncing':
        return 'blue';
      case 'disconnected':
        return 'red';
      case 'low_battery':
        return 'orange';
      default:
        return 'gray';
    }
  };

  const getBatteryIcon = (level?: number) => {
    if (!level) return null;
    if (level > 75) return FaBatteryFull;
    if (level > 25) return FaBatteryHalf;
    return FaBatteryQuarter;
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'red';
      case 'high':
        return 'orange';
      case 'medium':
        return 'yellow';
      case 'low':
        return 'blue';
      default:
        return 'gray';
    }
  };

  const formatTimeAgo = (timestamp: string) => {
    const now = new Date();
    const time = new Date(timestamp);
    const diffInMinutes = Math.floor((now.getTime() - time.getTime()) / (1000 * 60));
    
    if (diffInMinutes < 1) return 'Just now';
    if (diffInMinutes < 60) return `${diffInMinutes}m ago`;
    if (diffInMinutes < 1440) return `${Math.floor(diffInMinutes / 60)}h ago`;
    return `${Math.floor(diffInMinutes / 1440)}d ago`;
  };

  const createChartData = (data: HealthMetric[], metricType: string) => {
    const filteredData = data.filter(d => 
      typeof d.value === 'number' || (typeof d.value === 'object' && d.value.systolic)
    );
    
    const labels = filteredData.map(d => 
      new Date(d.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    );
    
    let values: number[];
    if (metricType === 'blood_pressure') {
      values = filteredData.map(d => d.value.systolic || 0);
    } else {
      values = filteredData.map(d => typeof d.value === 'number' ? d.value : 0);
    }

    return {
      labels,
      datasets: [
        {
          label: metricType.replace('_', ' ').toUpperCase(),
          data: values,
          borderColor: 'rgb(59, 130, 246)',
          backgroundColor: 'rgba(59, 130, 246, 0.1)',
          tension: 0.4,
        },
      ],
    };
  };

  if (loading) {
    return (
      <Container maxW="6xl" py={8}>
        <Center>
          <VStack spacing={4}>
            <Spinner size="xl" color="blue.500" />
            <Text color={mutedColor}>Loading IoT devices...</Text>
          </VStack>
        </Center>
      </Container>
    );
  }

  return (
    <Container maxW="6xl" py={6}>
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <HStack justify="space-between" align="center">
          <HStack spacing={3}>
            {onBack && (
              <Button variant="ghost" onClick={onBack} size="sm">
                ← Back
              </Button>
            )}
            <Box>
              <Heading size="lg" color={textColor}>
                IoT Health Dashboard
              </Heading>
              <Text color={mutedColor} fontSize="sm">
                Real-time monitoring from your connected devices
              </Text>
            </Box>
          </HStack>
          
          <HStack spacing={2}>
            <FormControl display="flex" alignItems="center">
              <FormLabel htmlFor="real-time" mb="0" fontSize="sm">
                Real-time
              </FormLabel>
              <Switch
                id="real-time"
                isChecked={realTimeEnabled}
                onChange={(e) => setRealTimeEnabled(e.target.checked)}
                colorScheme="green"
              />
            </FormControl>
            <Button
              leftIcon={<FaSync />}
              onClick={refreshDeviceData}
              size="sm"
              colorScheme="blue"
              variant="outline"
            >
              Refresh
            </Button>
          </HStack>
        </HStack>

        {/* Device Overview Cards */}
        <SimpleGrid columns={{ base: 1, md: 2, lg: 4 }} spacing={4}>
          {devices.map((device) => (
            <Card
              key={device.device_id}
              bg={cardBg}
              border="1px solid"
              borderColor={borderColor}
              borderRadius="xl"
              cursor="pointer"
              onClick={() => setSelectedDevice(device)}
              _hover={{
                transform: 'translateY(-2px)',
                boxShadow: 'lg',
                borderColor: 'blue.300'
              }}
              transition="all 0.2s"
            >
              <CardBody p={4}>
                <VStack spacing={3} align="stretch">
                  <HStack justify="space-between">
                    <HStack spacing={2}>
                      <Box
                        p={2}
                        bg="blue.100"
                        borderRadius="lg"
                        display="flex"
                        alignItems="center"
                        justifyContent="center"
                      >
                        <Icon as={getDeviceIcon(device.type)} color="blue.600" boxSize={5} />
                      </Box>
                      <VStack spacing={0} align="start">
                        <Text fontSize="sm" fontWeight="bold" color={textColor}>
                          {device.name}
                        </Text>
                        <Text fontSize="xs" color={mutedColor}>
                          {device.manufacturer}
                        </Text>
                      </VStack>
                    </HStack>
                    
                    <VStack spacing={1} align="end">
                      <Badge
                        colorScheme={getStatusColor(device.status)}
                        variant="solid"
                        fontSize="xs"
                      >
                        {device.status}
                      </Badge>
                      {device.battery_level && getBatteryIcon(device.battery_level) && (
                        <HStack spacing={1}>
                          <Icon
                            as={getBatteryIcon(device.battery_level)!}
                            color={device.battery_level > 25 ? 'green.500' : 'red.500'}
                            boxSize={3}
                          />
                          <Text fontSize="xs" color={mutedColor}>
                            {device.battery_level}%
                          </Text>
                        </HStack>
                      )}
                    </VStack>
                  </HStack>

                  <Divider />

                  <SimpleGrid columns={2} spacing={3}>
                    <Stat>
                      <StatLabel fontSize="xs">Data Points</StatLabel>
                      <StatNumber fontSize="lg">{device.data_points_today}</StatNumber>
                      <StatHelpText fontSize="xs">Today</StatHelpText>
                    </Stat>
                    <Stat>
                      <StatLabel fontSize="xs">Alerts</StatLabel>
                      <StatNumber fontSize="lg" color={device.recent_alerts > 0 ? 'red.500' : 'green.500'}>
                        {device.recent_alerts}
                      </StatNumber>
                      <StatHelpText fontSize="xs">Recent</StatHelpText>
                    </Stat>
                  </SimpleGrid>

                  <HStack justify="space-between" align="center">
                    <Text fontSize="xs" color={mutedColor}>
                      Last sync: {device.last_sync ? formatTimeAgo(device.last_sync) : 'Never'}
                    </Text>
                    <Button
                      size="xs"
                      variant="outline"
                      colorScheme="blue"
                      onClick={(e) => {
                        e.stopPropagation();
                        syncDevice(device.device_id);
                      }}
                      isLoading={syncing === device.device_id}
                      loadingText="Syncing"
                    >
                      Sync
                    </Button>
                  </HStack>
                </VStack>
              </CardBody>
            </Card>
          ))}
        </SimpleGrid>

        {/* Health Alerts */}
        {healthAlerts.length > 0 && (
          <Card bg={cardBg} border="1px solid" borderColor={borderColor} borderRadius="xl">
            <CardBody p={4}>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <HStack spacing={2}>
                    <Icon as={FaBell} color="red.500" boxSize={5} />
                    <Text fontSize="lg" fontWeight="bold" color={textColor}>
                      Health Alerts
                    </Text>
                    <Badge colorScheme="red" variant="solid">
                      {healthAlerts.filter(a => a.requires_immediate_attention).length} Critical
                    </Badge>
                  </HStack>
                  <Button size="sm" variant="outline" colorScheme="red">
                    View All
                  </Button>
                </HStack>

                <VStack spacing={3} align="stretch">
                  {healthAlerts.slice(0, 3).map((alert) => (
                    <Alert
                      key={alert.alert_id}
                      status={alert.severity === 'critical' ? 'error' : 'warning'}
                      borderRadius="lg"
                      variant="left-accent"
                    >
                      <AlertIcon />
                      <Box flex="1">
                        <AlertTitle fontSize="sm">
                          {alert.device_name} - {alert.message}
                        </AlertTitle>
                        <AlertDescription fontSize="xs">
                          {formatTimeAgo(alert.timestamp)} • {alert.recommendations[0]}
                        </AlertDescription>
                      </Box>
                      <HStack spacing={2}>
                        <Badge
                          colorScheme={getSeverityColor(alert.severity)}
                          variant="solid"
                          fontSize="xs"
                        >
                          {alert.severity}
                        </Badge>
                        {alert.requires_immediate_attention && (
                          <Icon as={FaExclamationTriangle} color="red.500" boxSize={4} />
                        )}
                      </HStack>
                    </Alert>
                  ))}
                </VStack>
              </VStack>
            </CardBody>
          </Card>
        )}

        {/* Device Details Modal */}
        <Modal isOpen={!!selectedDevice} onClose={() => setSelectedDevice(null)} size="6xl">
          <ModalOverlay />
          <ModalContent>
            <ModalHeader>
              <HStack spacing={3}>
                <Icon as={getDeviceIcon(selectedDevice?.type || '')} color="blue.600" boxSize={6} />
                <VStack spacing={0} align="start">
                  <Text>{selectedDevice?.name}</Text>
                  <Text fontSize="sm" color={mutedColor}>
                    {selectedDevice?.manufacturer} {selectedDevice?.model}
                  </Text>
                </VStack>
              </HStack>
            </ModalHeader>
            <ModalCloseButton />
            <ModalBody pb={6}>
              {selectedDevice && deviceData[selectedDevice.device_id] && (
                <Tabs>
                  <TabList>
                    <Tab>Real-time Data</Tab>
                    <Tab>Historical Trends</Tab>
                    <Tab>Device Info</Tab>
                  </TabList>

                  <TabPanels>
                    <TabPanel>
                      <VStack spacing={6} align="stretch">
                        {/* Current Metrics */}
                        <SimpleGrid columns={{ base: 1, md: 3 }} spacing={4}>
                          <Stat textAlign="center" p={4} bg="blue.50" borderRadius="lg">
                            <StatLabel>Current Heart Rate</StatLabel>
                            <StatNumber fontSize="3xl" color="blue.600">
                              {deviceData[selectedDevice.device_id]?.slice(-1)[0]?.value || 'N/A'}
                            </StatNumber>
                            <StatHelpText>
                              <StatArrow type="increase" />
                              Normal range
                            </StatHelpText>
                          </Stat>

                          <Stat textAlign="center" p={4} bg="green.50" borderRadius="lg">
                            <StatLabel>Steps Today</StatLabel>
                            <StatNumber fontSize="3xl" color="green.600">
                              8,432
                            </StatNumber>
                            <StatHelpText>
                              <StatArrow type="increase" />
                              84% of goal
                            </StatHelpText>
                          </Stat>

                          <Stat textAlign="center" p={4} bg="purple.50" borderRadius="lg">
                            <StatLabel>Sleep Score</StatLabel>
                            <StatNumber fontSize="3xl" color="purple.600">
                              85
                            </StatNumber>
                            <StatHelpText>
                              <StatArrow type="increase" />
                              Excellent
                            </StatHelpText>
                          </Stat>
                        </SimpleGrid>

                        {/* Real-time Chart */}
                        <Card>
                          <CardBody>
                            <Text fontSize="lg" fontWeight="bold" mb={4}>
                              Heart Rate Trend (Last 24 Hours)
                            </Text>
                            <Box h="300px" display="flex" alignItems="center" justifyContent="center">
                              <Text color="gray.500">Chart component not available</Text>
                            </Box>
                          </CardBody>
                        </Card>
                      </VStack>
                    </TabPanel>

                    <TabPanel>
                      <VStack spacing={6} align="stretch">
                        <HStack justify="space-between">
                          <Text fontSize="lg" fontWeight="bold">
                            Historical Analysis
                          </Text>
                          <Select value={selectedTimeRange} onChange={(e) => setSelectedTimeRange(e.target.value)} w="200px">
                            <option value="24h">Last 24 Hours</option>
                            <option value="7d">Last 7 Days</option>
                            <option value="30d">Last 30 Days</option>
                            <option value="90d">Last 90 Days</option>
                          </Select>
                        </HStack>

                        <SimpleGrid columns={{ base: 1, md: 2 }} spacing={6}>
                          <Card>
                            <CardBody>
                              <Text fontSize="md" fontWeight="bold" mb={4}>
                                Activity Distribution
                              </Text>
                              <Box h="250px" display="flex" alignItems="center" justifyContent="center">
                                <Text color="gray.500">Chart component not available</Text>
                              </Box>
                            </CardBody>
                          </Card>

                          <Card>
                            <CardBody>
                              <Text fontSize="md" fontWeight="bold" mb={4}>
                                Weekly Progress
                              </Text>
                              <Box h="250px" display="flex" alignItems="center" justifyContent="center">
                                <Text color="gray.500">Chart component not available</Text>
                              </Box>
                            </CardBody>
                          </Card>
                        </SimpleGrid>
                      </VStack>
                    </TabPanel>

                    <TabPanel>
                      <VStack spacing={6} align="stretch">
                        <SimpleGrid columns={{ base: 1, md: 2 }} spacing={6}>
                          <Card>
                            <CardBody>
                              <Text fontSize="lg" fontWeight="bold" mb={4}>
                                Device Information
                              </Text>
                              <VStack spacing={3} align="stretch">
                                <HStack justify="space-between">
                                  <Text color={mutedColor}>Model:</Text>
                                  <Text fontWeight="medium">{selectedDevice.model}</Text>
                                </HStack>
                                <HStack justify="space-between">
                                  <Text color={mutedColor}>Manufacturer:</Text>
                                  <Text fontWeight="medium">{selectedDevice.manufacturer}</Text>
                                </HStack>
                                <HStack justify="space-between">
                                  <Text color={mutedColor}>Status:</Text>
                                  <Badge colorScheme={getStatusColor(selectedDevice.status)}>
                                    {selectedDevice.status}
                                  </Badge>
                                </HStack>
                                <HStack justify="space-between">
                                  <Text color={mutedColor}>Battery Level:</Text>
                                  <HStack spacing={2}>
                                    <Progress
                                      value={selectedDevice.battery_level || 0}
                                      colorScheme={selectedDevice.battery_level && selectedDevice.battery_level > 25 ? 'green' : 'red'}
                                      size="sm"
                                      w="100px"
                                    />
                                    <Text fontSize="sm">{selectedDevice.battery_level || 'N/A'}%</Text>
                                  </HStack>
                                </HStack>
                                <HStack justify="space-between">
                                  <Text color={mutedColor}>Last Sync:</Text>
                                  <Text fontWeight="medium">
                                    {selectedDevice.last_sync ? formatTimeAgo(selectedDevice.last_sync) : 'Never'}
                                  </Text>
                                </HStack>
                              </VStack>
                            </CardBody>
                          </Card>

                          <Card>
                            <CardBody>
                              <Text fontSize="lg" fontWeight="bold" mb={4}>
                                Health Insights
                              </Text>
                              <VStack spacing={3} align="stretch">
                                <Alert status="success" borderRadius="lg">
                                  <AlertIcon />
                                  <Box>
                                    <AlertTitle fontSize="sm">Great Activity Level!</AlertTitle>
                                    <AlertDescription fontSize="xs">
                                      You're averaging 9,200 steps per day this week.
                                    </AlertDescription>
                                  </Box>
                                </Alert>
                                
                                <Alert status="info" borderRadius="lg">
                                  <AlertIcon />
                                  <Box>
                                    <AlertTitle fontSize="sm">Sleep Pattern</AlertTitle>
                                    <AlertDescription fontSize="xs">
                                      Your sleep quality has improved by 15% this month.
                                    </AlertDescription>
                                  </Box>
                                </Alert>
                                
                                <Alert status="warning" borderRadius="lg">
                                  <AlertIcon />
                                  <Box>
                                    <AlertTitle fontSize="sm">Heart Rate Variability</AlertTitle>
                                    <AlertDescription fontSize="xs">
                                      Consider stress management techniques.
                                    </AlertDescription>
                                  </Box>
                                </Alert>
                              </VStack>
                            </CardBody>
                          </Card>
                        </SimpleGrid>
                      </VStack>
                    </TabPanel>
                  </TabPanels>
                </Tabs>
              )}
            </ModalBody>
          </ModalContent>
        </Modal>
      </VStack>
    </Container>
  );
}; 
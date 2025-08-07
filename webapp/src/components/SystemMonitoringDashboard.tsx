import React, { useState, useEffect, useCallback, useMemo } from 'react';
import {
  Box,
  Grid,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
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
  Badge,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Card,
  CardHeader,
  CardBody,
  Heading,
  Text,
  Progress,
  Switch,
  FormControl,
  FormLabel,
  Select,
  Button,
  useToast,
  useColorModeValue,
  Flex,
  Spacer,
  Icon,
  Tooltip,
  Divider,
  VStack,
  HStack,
  SimpleGrid,
  Skeleton,
} from '@chakra-ui/react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  Legend,
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  AreaChart,
  Area,
} from 'recharts';
import {
  FaServer,
  FaExclamationTriangle,
  FaCheckCircle,
  FaTimesCircle,
  FaClock,
  FaDollarSign,
  FaChartLine,
  FaBell,
  FaCog,
  FaRedo,
  FaDownload,
  FaPlay,
  FaPause,
} from 'react-icons/fa';
import { motion, AnimatePresence } from 'framer-motion';

// Types
interface ProviderMetrics {
  provider: string;
  responseTime: number;
  successRate: number;
  errorRate: number;
  costPerQuery: number;
  availability: number;
  accuracy: number;
  status: 'online' | 'offline' | 'degraded';
  lastCheck: Date;
  incidents: number;
  weight: number;
  activeRequests: number;
  queueLength: number;
  circuitBreakerState: 'open' | 'closed' | 'half_open';
}

interface Alert {
  id: string;
  type: string;
  severity: 'info' | 'warning' | 'error' | 'critical';
  title: string;
  message: string;
  provider?: string;
  timestamp: Date;
  status: 'active' | 'acknowledged' | 'resolved';
  acknowledgedBy?: string;
}

interface AnalyticsData {
  performanceTrends: Record<string, any>;
  anomalies: Array<any>;
  predictiveInsights: Array<any>;
  costEfficiency: Record<string, any>;
  qualityMetrics: Record<string, number>;
}

interface ScalingData {
  providerWeights: Record<string, number>;
  scalingActions: Array<any>;
  recommendations: Array<any>;
}

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8'];

const SystemMonitoringDashboard: React.FC = () => {
  // State management
  const [metrics, setMetrics] = useState<ProviderMetrics[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
  const [scalingData, setScalingData] = useState<ScalingData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isRealTimeEnabled, setIsRealTimeEnabled] = useState(true);
  const [selectedTimeRange, setSelectedTimeRange] = useState('1h');
  const [selectedProvider, setSelectedProvider] = useState('all');


  const toast = useToast();
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.600');





  // Handle real-time updates
  const handleRealtimeUpdate = useCallback((data: any) => {
    switch (data.type) {
      case 'metrics':
        setMetrics(data.metrics);
        break;
      case 'alert':
        setAlerts(prev => [data.alert, ...prev.slice(0, 49)]); // Keep last 50 alerts
        handleNewAlert(data.alert);
        break;
      case 'analytics':
        setAnalytics(data.analytics);
        break;
      case 'scaling':
        setScalingData(data.scaling);
        break;
    }
  }, []);

  // Helper function for showing toasts
  const showToast = useCallback((title: string, description: string, status: 'info' | 'warning' | 'error' | 'success', duration: number | null = 5000) => {
    toast({
      title,
      description,
      status,
      duration,
      isClosable: true,
    });
  }, [toast]);

  // Handle new alerts
  const handleNewAlert = useCallback((alert: Alert) => {
    if (alert.severity === 'critical') {
      showToast('Critical Alert', alert.message, 'error', null);
    } else if (alert.severity === 'error') {
      showToast('Error Alert', alert.message, 'warning', 8000);
    }
  }, [showToast]);

  // Fetch initial data
  const fetchData = useCallback(async () => {
    setIsLoading(true);
    try {
      const [metricsRes, alertsRes, analyticsRes, scalingRes] = await Promise.all([
        fetch(`/api/v1/ps4-ps5-ps6/ps4/metrics?timeRange=${selectedTimeRange}&provider=${selectedProvider}`),
        fetch('/api/v1/ps4-ps5-ps6/ps4/alerts'),
        fetch(`/api/v1/ps4-ps5-ps6/ps4/analytics?timeRange=${selectedTimeRange}`),
        fetch('/api/v1/ps4-ps5-ps6/ps4/scaling'),
      ]);

      if (!metricsRes.ok || !alertsRes.ok || !analyticsRes.ok || !scalingRes.ok) {
        throw new Error('One or more API requests failed');
      }

      const [metricsData, alertsData, analyticsData, scalingDataRes] = await Promise.all([
        metricsRes.json(),
        alertsRes.json(),
        analyticsRes.json(),
        scalingRes.json(),
      ]);

      setMetrics(metricsData.metrics || []);
      setAlerts(alertsData.alerts || []);
      setAnalytics(analyticsData);
      setScalingData(scalingDataRes);
    } catch (error) {
      console.error('Failed to fetch data:', error);
      showToast('Data Fetch Error', 'Failed to load monitoring data', 'error');
    } finally {
      setIsLoading(false);
    }
  }, [selectedTimeRange, selectedProvider, toast]);

  // Initial data fetch and polling setup
  useEffect(() => {
    fetchData(); // Initial fetch
    
    // Use polling instead of WebSocket
    const interval = setInterval(() => {
      fetchData();
    }, isRealTimeEnabled ? 5000 : 60000); // Poll every 5 seconds when real-time is enabled, otherwise every minute
    
    return () => {
      clearInterval(interval);
    };
  }, [fetchData, isRealTimeEnabled]);

  // Computed values
  const systemHealth = useMemo(() => {
    if (!metrics.length) return 'unknown';
    
    const onlineCount = metrics.filter(m => m.status === 'online').length;
    const totalCount = metrics.length;
    const healthRatio = onlineCount / totalCount;
    
    if (healthRatio >= 0.8) return 'healthy';
    if (healthRatio >= 0.6) return 'degraded';
    return 'critical';
  }, [metrics]);

  const aggregatedMetrics = useMemo(() => {
    if (!metrics.length) return {
      avgResponseTime: 0,
      totalSuccessRate: 0,
      totalErrorRate: 0,
      totalCost: 0,
      totalRequests: 0,
    };

    return {
      avgResponseTime: metrics.reduce((sum, m) => sum + m.responseTime, 0) / metrics.length,
      totalSuccessRate: metrics.reduce((sum, m) => sum + m.successRate, 0) / metrics.length,
      totalErrorRate: metrics.reduce((sum, m) => sum + m.errorRate, 0) / metrics.length,
      totalCost: metrics.reduce((sum, m) => sum + m.costPerQuery, 0),
      totalRequests: metrics.reduce((sum, m) => sum + m.activeRequests, 0),
    };
  }, [metrics]);

  // Event handlers
  const handleAcknowledgeAlert = async (alertId: string) => {
    try {
      await fetch(`/api/v1/ps4-ps5-ps6/ps4/alerts/${alertId}/acknowledge`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ userId: 'current-user' }),
      });
      
      setAlerts(prev => 
        prev.map(alert => 
          alert.id === alertId 
            ? { ...alert, status: 'acknowledged' as const }
            : alert
        )
      );
    } catch (error) {
      showToast('Error', 'Failed to acknowledge alert', 'error', 3000);
    }
  };

  const handleResolveAlert = async (alertId: string) => {
    try {
      await fetch(`/api/v1/ps4-ps5-ps6/ps4/alerts/${alertId}/resolve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ userId: 'current-user' }),
      });
      
      setAlerts(prev => prev.filter(alert => alert.id !== alertId));
    } catch (error) {
      showToast('Error', 'Failed to resolve alert', 'error', 3000);
    }
  };

  const exportData = () => {
    const data = {
      metrics,
      alerts,
      analytics,
      scalingData,
      timestamp: new Date().toISOString(),
    };
    
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `monitoring-data-${new Date().toISOString().split('T')[0]}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  // Render functions
  const renderProviderStatus = (provider: ProviderMetrics) => {
    const statusColor = {
      online: 'green',
      degraded: 'yellow',
      offline: 'red',
    }[provider.status];

    return (
      <Badge colorScheme={statusColor} variant="solid">
        {provider.status}
      </Badge>
    );
  };

  const renderCircuitBreakerStatus = (state: string) => {
    const stateColor = {
      closed: 'green',
      'half_open': 'yellow',
      open: 'red',
    }[state] || 'gray';

    return (
      <Badge colorScheme={stateColor}>
        {state.replace('_', '-')}
      </Badge>
    );
  };

  const renderSystemHealthCard = () => (
    <Card>
      <CardHeader>
        <Heading size="md">
          <Icon as={FaServer} mr={2} />
          System Health
        </Heading>
      </CardHeader>
      <CardBody>
        <VStack spacing={4}>
          <Box textAlign="center">
            <Text fontSize="3xl" fontWeight="bold" color={
              systemHealth === 'healthy' ? 'green.500' :
              systemHealth === 'degraded' ? 'yellow.500' : 'red.500'
            }>
              {systemHealth.toUpperCase()}
            </Text>
            <Text color="gray.500">
              {metrics.filter(m => m.status === 'online').length} of {metrics.length} providers online
            </Text>
          </Box>
          
          <SimpleGrid columns={2} spacing={4} w="100%">
            <Stat>
              <StatLabel>Avg Response Time</StatLabel>
              <StatNumber>{aggregatedMetrics.avgResponseTime.toFixed(0)}ms</StatNumber>
              <StatHelpText>
                <StatArrow type={aggregatedMetrics.avgResponseTime > 2000 ? 'decrease' : 'increase'} />
                {aggregatedMetrics.avgResponseTime > 2000 ? 'High' : 'Good'}
              </StatHelpText>
            </Stat>
            
            <Stat>
              <StatLabel>Success Rate</StatLabel>
              <StatNumber>{(aggregatedMetrics.totalSuccessRate * 100).toFixed(1)}%</StatNumber>
              <StatHelpText>
                <StatArrow type={aggregatedMetrics.totalSuccessRate > 0.95 ? 'increase' : 'decrease'} />
                {aggregatedMetrics.totalSuccessRate > 0.95 ? 'Excellent' : 'Needs Attention'}
              </StatHelpText>
            </Stat>
          </SimpleGrid>
        </VStack>
      </CardBody>
    </Card>
  );

  const renderMetricsOverview = () => (
    <SimpleGrid columns={{ base: 1, md: 2, lg: 4 }} spacing={6}>
      <Card>
        <CardBody>
          <Stat>
            <StatLabel>Total Requests</StatLabel>
            <StatNumber>{aggregatedMetrics.totalRequests}</StatNumber>
            <StatHelpText>
              <Icon as={FaChartLine} mr={1} />
              Active requests
            </StatHelpText>
          </Stat>
        </CardBody>
      </Card>

      <Card>
        <CardBody>
          <Stat>
            <StatLabel>Error Rate</StatLabel>
            <StatNumber>{(aggregatedMetrics.totalErrorRate * 100).toFixed(2)}%</StatNumber>
            <StatHelpText>
              <StatArrow type={aggregatedMetrics.totalErrorRate > 0.05 ? 'decrease' : 'increase'} />
              {aggregatedMetrics.totalErrorRate > 0.05 ? 'High' : 'Normal'}
            </StatHelpText>
          </Stat>
        </CardBody>
      </Card>

      <Card>
        <CardBody>
          <Stat>
            <StatLabel>Total Cost</StatLabel>
            <StatNumber>${aggregatedMetrics.totalCost.toFixed(4)}</StatNumber>
            <StatHelpText>
              <Icon as={FaDollarSign} mr={1} />
              Per request
            </StatHelpText>
          </Stat>
        </CardBody>
      </Card>

      <Card>
        <CardBody>
          <Stat>
            <StatLabel>Active Alerts</StatLabel>
            <StatNumber color={alerts.filter(a => a.status === 'active').length > 0 ? 'red.500' : 'green.500'}>
              {alerts.filter(a => a.status === 'active').length}
            </StatNumber>
            <StatHelpText>
              <Icon as={FaBell} mr={1} />
              Unresolved
            </StatHelpText>
          </Stat>
        </CardBody>
      </Card>
    </SimpleGrid>
  );

  const renderProviderTable = () => (
    <Card>
      <CardHeader>
        <Heading size="md">Provider Performance</Heading>
      </CardHeader>
      <CardBody>
        <Box overflowX="auto">
          <Table variant="simple">
            <Thead>
              <Tr>
                <Th>Provider</Th>
                <Th>Status</Th>
                <Th>Response Time</Th>
                <Th>Success Rate</Th>
                <Th>Error Rate</Th>
                <Th>Cost/Query</Th>
                <Th>Weight</Th>
                <Th>Circuit Breaker</Th>
                <Th>Queue</Th>
              </Tr>
            </Thead>
            <Tbody>
              {metrics.map((provider) => (
                <Tr key={provider.provider}>
                  <Td fontWeight="bold">{provider.provider}</Td>
                  <Td>{renderProviderStatus(provider)}</Td>
                  <Td>
                    <Text color={provider.responseTime > 2000 ? 'red.500' : 'inherit'}>
                      {provider.responseTime.toFixed(0)}ms
                    </Text>
                  </Td>
                  <Td>
                    <Text color={provider.successRate < 0.95 ? 'red.500' : 'green.500'}>
                      {(provider.successRate * 100).toFixed(1)}%
                    </Text>
                  </Td>
                  <Td>
                    <Text color={provider.errorRate > 0.05 ? 'red.500' : 'inherit'}>
                      {(provider.errorRate * 100).toFixed(1)}%
                    </Text>
                  </Td>
                  <Td>${provider.costPerQuery.toFixed(4)}</Td>
                  <Td>
                    <Progress
                      value={provider.weight * 100}
                      size="sm"
                      colorScheme={provider.weight > 0.5 ? 'green' : 'yellow'}
                    />
                    <Text fontSize="xs">{(provider.weight * 100).toFixed(0)}%</Text>
                  </Td>
                  <Td>{renderCircuitBreakerStatus(provider.circuitBreakerState)}</Td>
                  <Td>
                    <Text color={provider.queueLength > 50 ? 'red.500' : 'inherit'}>
                      {provider.queueLength}
                    </Text>
                  </Td>
                </Tr>
              ))}
            </Tbody>
          </Table>
        </Box>
      </CardBody>
    </Card>
  );

  const renderAlertsPanel = () => (
    <Card>
      <CardHeader>
        <Heading size="md">
          <Icon as={FaBell} mr={2} />
          Active Alerts
        </Heading>
      </CardHeader>
      <CardBody>
        <VStack spacing={3} align="stretch">
          {alerts.filter(a => a.status === 'active').slice(0, 10).map((alert) => (
            <motion.div
              key={alert.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
            >
              <Alert status={
                alert.severity === 'critical' ? 'error' :
                alert.severity === 'error' ? 'warning' :
                alert.severity === 'warning' ? 'warning' : 'info'
              }>
                <AlertIcon />
                <Box flex="1">
                  <AlertTitle>{alert.title}</AlertTitle>
                  <AlertDescription>
                    {alert.message}
                    {alert.provider && (
                      <Badge ml={2} colorScheme="blue">
                        {alert.provider}
                      </Badge>
                    )}
                  </AlertDescription>
                </Box>
                <VStack>
                  <Button
                    size="xs"
                    colorScheme="blue"
                    onClick={() => handleAcknowledgeAlert(alert.id)}
                  >
                    Acknowledge
                  </Button>
                  <Button
                    size="xs"
                    colorScheme="green"
                    onClick={() => handleResolveAlert(alert.id)}
                  >
                    Resolve
                  </Button>
                </VStack>
              </Alert>
            </motion.div>
          ))}
          {alerts.filter(a => a.status === 'active').length === 0 && (
            <Text textAlign="center" color="gray.500">
              No active alerts
            </Text>
          )}
        </VStack>
      </CardBody>
    </Card>
  );

  const renderPerformanceChart = () => {
    if (!analytics?.performanceTrends) return null;

    const chartData = Object.entries(analytics.performanceTrends).map(([provider, data]: [string, any]) => ({
      provider,
      responseTime: data.responseTime || 0,
      successRate: (data.successRate || 0) * 100,
      errorRate: (data.errorRate || 0) * 100,
    }));

    return (
      <Card>
        <CardHeader>
          <Heading size="md">Performance Trends</Heading>
        </CardHeader>
        <CardBody>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="provider" />
              <YAxis />
              <RechartsTooltip />
              <Legend />
              <Bar dataKey="responseTime" fill="#8884d8" name="Response Time (ms)" />
              <Bar dataKey="successRate" fill="#82ca9d" name="Success Rate (%)" />
              <Bar dataKey="errorRate" fill="#ffc658" name="Error Rate (%)" />
            </BarChart>
          </ResponsiveContainer>
        </CardBody>
      </Card>
    );
  };

  const renderControls = () => (
    <Card>
      <CardBody>
        <Flex wrap="wrap" gap={4} align="center">
          <FormControl maxW="200px">
            <FormLabel>Time Range</FormLabel>
            <Select
              value={selectedTimeRange}
              onChange={(e) => setSelectedTimeRange(e.target.value)}
            >
              <option value="1h">Last Hour</option>
              <option value="24h">Last 24 Hours</option>
              <option value="7d">Last 7 Days</option>
              <option value="30d">Last 30 Days</option>
            </Select>
          </FormControl>

          <FormControl maxW="200px">
            <FormLabel>Provider</FormLabel>
            <Select
              value={selectedProvider}
              onChange={(e) => setSelectedProvider(e.target.value)}
            >
              <option value="all">All Providers</option>
              {metrics.map((metric) => (
                <option key={metric.provider} value={metric.provider}>
                  {metric.provider}
                </option>
              ))}
            </Select>
          </FormControl>

          <FormControl display="flex" alignItems="center">
            <FormLabel mb="0">Real-time Updates</FormLabel>
            <Switch
              isChecked={isRealTimeEnabled}
              onChange={(e) => setIsRealTimeEnabled(e.target.checked)}
            />
          </FormControl>

          <Spacer />

          <HStack>
            <Tooltip label="Refresh Data">
              <Button
                leftIcon={<FaRedo />}
                onClick={fetchData}
                isLoading={isLoading}
                size="sm"
              >
                Refresh
              </Button>
            </Tooltip>

            <Tooltip label="Export Data">
              <Button
                leftIcon={<FaDownload />}
                onClick={exportData}
                size="sm"
                variant="outline"
              >
                Export
              </Button>
            </Tooltip>

            <Tooltip label={isRealTimeEnabled ? 'Pause Updates' : 'Resume Updates'}>
              <Button
                leftIcon={isRealTimeEnabled ? <FaPause /> : <FaPlay />}
                onClick={() => setIsRealTimeEnabled(!isRealTimeEnabled)}
                size="sm"
                colorScheme={isRealTimeEnabled ? 'red' : 'green'}
              >
                {isRealTimeEnabled ? 'Pause' : 'Resume'}
              </Button>
            </Tooltip>
          </HStack>
        </Flex>
      </CardBody>
    </Card>
  );

  if (isLoading && !metrics.length) {
    return (
      <Box p={6}>
        <VStack spacing={6}>
          <Skeleton height="100px" />
          <SimpleGrid columns={{ base: 1, md: 2, lg: 4 }} spacing={6} w="100%">
            {[...Array(4)].map((_, i) => (
              <Skeleton key={i} height="120px" />
            ))}
          </SimpleGrid>
          <Skeleton height="400px" w="100%" />
        </VStack>
      </Box>
    );
  }

  return (
    <Box p={6} minH="100vh">
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <Flex justify="space-between" align="center">
          <Heading size="lg">System Monitoring Dashboard</Heading>
          <HStack>
            <Badge
              colorScheme={isRealTimeEnabled ? 'green' : 'yellow'}
              variant="solid"
            >
              {isRealTimeEnabled ? 'Real-time' : 'Polling'}
            </Badge>
            <Text fontSize="sm" color="gray.500">
              Last updated: {new Date().toLocaleTimeString()}
            </Text>
          </HStack>
        </Flex>

        {/* Controls */}
        {renderControls()}

        {/* System Health Overview */}
        <Grid templateColumns={{ base: '1fr', lg: '1fr 2fr' }} gap={6}>
          {renderSystemHealthCard()}
          <Box>
            {renderMetricsOverview()}
          </Box>
        </Grid>

        {/* Main Content Tabs */}
        <Tabs>
          <TabList>
            <Tab>Providers</Tab>
            <Tab>Alerts</Tab>
            <Tab>Analytics</Tab>
            <Tab>Scaling</Tab>
            <Tab>Performance</Tab>
          </TabList>

          <TabPanels>
            <TabPanel px={0}>
              {renderProviderTable()}
            </TabPanel>

            <TabPanel px={0}>
              {renderAlertsPanel()}
            </TabPanel>

            <TabPanel px={0}>
              <VStack spacing={6} align="stretch">
                {renderPerformanceChart()}
                {analytics?.anomalies && analytics.anomalies.length > 0 && (
                  <Card>
                    <CardHeader>
                      <Heading size="md">Detected Anomalies</Heading>
                    </CardHeader>
                    <CardBody>
                      <Text>Anomaly detection results would be displayed here</Text>
                    </CardBody>
                  </Card>
                )}
              </VStack>
            </TabPanel>

            <TabPanel px={0}>
              <VStack spacing={6} align="stretch">
                {scalingData && (
                  <Card>
                    <CardHeader>
                      <Heading size="md">Provider Scaling Status</Heading>
                    </CardHeader>
                    <CardBody>
                      <Text>Scaling information and controls would be displayed here</Text>
                    </CardBody>
                  </Card>
                )}
              </VStack>
            </TabPanel>

            <TabPanel px={0}>
              <Card>
                <CardHeader>
                  <Heading size="md">Performance Analytics</Heading>
                </CardHeader>
                <CardBody>
                  <Text>Detailed performance analytics would be displayed here</Text>
                </CardBody>
              </Card>
            </TabPanel>
          </TabPanels>
        </Tabs>
      </VStack>
    </Box>
  );
};

export default SystemMonitoringDashboard; 
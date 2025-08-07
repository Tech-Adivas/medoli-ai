import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Switch,
  Select,
  Slider,
  SliderTrack,
  SliderFilledTrack,
  SliderThumb,
  Checkbox,
  Badge,
  Progress,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  SimpleGrid,
  Divider,
  Button,
  IconButton,
  Tooltip,
  Alert,
  AlertIcon,
  Card,
  CardBody,
  CardHeader,
  Heading,
  FormControl,
  FormLabel,
  FormHelperText,
  NumberInput,
  NumberInputField,
  NumberInputStepper,
  NumberIncrementStepper,
  NumberDecrementStepper,
  Flex,
  Circle,
  Icon
} from '@chakra-ui/react';
import { 
  FaRobot, 
  FaCog, 
  FaChartLine, 
  FaCheck, 
  FaTimes, 
  FaExclamationTriangle,
  FaInfoCircle,
  FaSync,
  FaEye,
  FaEyeSlash
} from 'react-icons/fa';

export interface EnsembleConfig {
  enabled: boolean;
  providers: string[];
  strategy: 'majority_vote' | 'weighted_average' | 'best_confidence' | 'consensus_threshold';
  threshold: number;
  maxProviders: number;
  fallbackProvider: string;
  timeout: number;
  enableCaching: boolean;
  enablePerformanceTracking: boolean;
}

export interface ProviderMetrics {
  name: string;
  status: 'online' | 'offline' | 'degraded';
  responseTime: number;
  accuracy: number;
  reliability: number;
  costPerRequest: number;
  totalRequests: number;
  successRate: number;
}

interface MCPEnsembleSelectorProps {
  currentConfig: EnsembleConfig;
  onConfigChange: (config: EnsembleConfig) => void;
  compact?: boolean;
  showPerformanceMetrics?: boolean;
  availableProviders?: string[];
}

export const MCPEnsembleSelector: React.FC<MCPEnsembleSelectorProps> = ({
  currentConfig,
  onConfigChange,
  compact = false,
  showPerformanceMetrics = false,
  availableProviders = ['openai', 'anthropic', 'google', 'cohere', 'mistral']
}) => {
  const [providerMetrics, setProviderMetrics] = useState<ProviderMetrics[]>([]);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);

  // Mock provider metrics (in real app, this would come from API)
  useEffect(() => {
    const mockMetrics: ProviderMetrics[] = [
      {
        name: 'openai',
        status: 'online',
        responseTime: 1200,
        accuracy: 0.92,
        reliability: 0.98,
        costPerRequest: 0.002,
        totalRequests: 1250,
        successRate: 0.97
      },
      {
        name: 'anthropic',
        status: 'online',
        responseTime: 1800,
        accuracy: 0.94,
        reliability: 0.96,
        costPerRequest: 0.0015,
        totalRequests: 980,
        successRate: 0.98
      },
      {
        name: 'google',
        status: 'online',
        responseTime: 900,
        accuracy: 0.89,
        reliability: 0.99,
        costPerRequest: 0.001,
        totalRequests: 2100,
        successRate: 0.95
      },
      {
        name: 'cohere',
        status: 'degraded',
        responseTime: 2200,
        accuracy: 0.87,
        reliability: 0.93,
        costPerRequest: 0.0008,
        totalRequests: 650,
        successRate: 0.92
      },
      {
        name: 'mistral',
        status: 'online',
        responseTime: 1500,
        accuracy: 0.91,
        reliability: 0.97,
        costPerRequest: 0.0012,
        totalRequests: 850,
        successRate: 0.96
      }
    ];
    setProviderMetrics(mockMetrics);
  }, []);

  const handleConfigChange = (updates: Partial<EnsembleConfig>) => {
    onConfigChange({ ...currentConfig, ...updates });
  };

  const handleProviderToggle = (provider: string) => {
    const newProviders = currentConfig.providers.includes(provider)
      ? currentConfig.providers.filter(p => p !== provider)
      : [...currentConfig.providers, provider];
    
    handleConfigChange({ providers: newProviders });
  };

  const refreshMetrics = async () => {
    setIsRefreshing(true);
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 1000));
    setIsRefreshing(false);
  };

  const getProviderStatusColor = (status: string) => {
    switch (status) {
      case 'online': return 'green';
      case 'degraded': return 'yellow';
      case 'offline': return 'red';
      default: return 'gray';
    }
  };

  const getProviderStatusIcon = (status: string) => {
    switch (status) {
      case 'online': return FaCheck;
      case 'degraded': return FaExclamationTriangle;
      case 'offline': return FaTimes;
      default: return FaInfoCircle;
    }
  };

  if (compact) {
    return (
      <Box p={4} bg="white" borderRadius="md" border="1px solid" borderColor="gray.200">
        <VStack spacing={3} align="stretch">
          <HStack justify="space-between">
            <Text fontWeight="medium" fontSize="sm">AI Ensemble Mode</Text>
            <Switch
              isChecked={currentConfig.enabled}
              onChange={(e) => handleConfigChange({ enabled: e.target.checked })}
              colorScheme="purple"
              size="sm"
            />
          </HStack>
          
          {currentConfig.enabled && (
            <>
              <FormControl>
                <FormLabel fontSize="xs">Strategy</FormLabel>
                <Select
                  size="sm"
                  value={currentConfig.strategy}
                  onChange={(e) => handleConfigChange({ strategy: e.target.value as any })}
                >
                  <option value="majority_vote">Majority Vote</option>
                  <option value="weighted_average">Weighted Average</option>
                  <option value="best_confidence">Best Confidence</option>
                  <option value="consensus_threshold">Consensus Threshold</option>
                </Select>
              </FormControl>
              
              <SimpleGrid columns={2} spacing={2}>
                {availableProviders.slice(0, 4).map(provider => {
                  const metrics = providerMetrics.find(m => m.name === provider);
                  const isSelected = currentConfig.providers.includes(provider);
                  
                  return (
                    <Box
                      key={provider}
                      p={2}
                      border="1px solid"
                      borderColor={isSelected ? 'purple.300' : 'gray.200'}
                      borderRadius="md"
                      bg={isSelected ? 'purple.50' : 'white'}
                      cursor="pointer"
                      onClick={() => handleProviderToggle(provider)}
                      _hover={{ borderColor: 'purple.400' }}
                    >
                      <HStack justify="space-between" align="center">
                        <VStack align="start" spacing={0}>
                          <Text fontSize="xs" fontWeight="medium" textTransform="capitalize">
                            {provider}
                          </Text>
                          {metrics && (
                            <Text fontSize="xs" color="gray.500">
                              {Math.round(metrics.accuracy * 100)}%
                            </Text>
                          )}
                        </VStack>
                        <Circle
                          size="8px"
                          bg={metrics ? `${getProviderStatusColor(metrics.status)}.500` : 'gray.300'}
                        />
                      </HStack>
                    </Box>
                  );
                })}
              </SimpleGrid>
            </>
          )}
        </VStack>
      </Box>
    );
  }

  return (
    <Card>
      <CardHeader pb={3}>
        <HStack justify="space-between" align="center">
          <HStack spacing={3}>
            <Icon as={FaRobot} color="purple.500" boxSize={5} />
            <Heading size="md" color="purple.600">
              AI Ensemble Configuration
            </Heading>
          </HStack>
          <HStack spacing={2}>
            <IconButton
              aria-label="Refresh metrics"
              icon={<FaSync />}
              size="sm"
              variant="ghost"
              isLoading={isRefreshing}
              onClick={refreshMetrics}
            />
            <IconButton
              aria-label={showAdvanced ? "Hide advanced" : "Show advanced"}
              icon={showAdvanced ? <FaEyeSlash /> : <FaEye />}
              size="sm"
              variant="ghost"
              onClick={() => setShowAdvanced(!showAdvanced)}
            />
          </HStack>
        </HStack>
      </CardHeader>

      <CardBody pt={0}>
        <VStack spacing={6} align="stretch">
          {/* Enable/Disable Ensemble */}
          <HStack justify="space-between" align="center">
            <VStack align="start" spacing={1}>
              <Text fontWeight="medium">Enable Ensemble Mode</Text>
              <Text fontSize="sm" color="gray.600">
                Use multiple AI providers for improved accuracy and reliability
              </Text>
            </VStack>
            <Switch
              isChecked={currentConfig.enabled}
              onChange={(e) => handleConfigChange({ enabled: e.target.checked })}
              colorScheme="purple"
              size="lg"
            />
          </HStack>

          {currentConfig.enabled && (
            <>
              <Divider />

              {/* Provider Selection */}
              <Box>
                <Text fontWeight="medium" mb={4}>AI Provider Selection</Text>
                <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} spacing={4}>
                  {availableProviders.map(provider => {
                    const metrics = providerMetrics.find(m => m.name === provider);
                    const isSelected = currentConfig.providers.includes(provider);
                    const StatusIcon = metrics ? getProviderStatusIcon(metrics.status) : FaInfoCircle;
                    
                    return (
                      <Box
                        key={provider}
                        p={4}
                        border="2px solid"
                        borderColor={isSelected ? 'purple.300' : 'gray.200'}
                        borderRadius="lg"
                        bg={isSelected ? 'purple.50' : 'white'}
                        cursor="pointer"
                        onClick={() => handleProviderToggle(provider)}
                        _hover={{ 
                          borderColor: isSelected ? 'purple.400' : 'gray.300',
                          transform: 'translateY(-2px)',
                          shadow: 'md'
                        }}
                        transition="all 0.2s ease"
                      >
                        <VStack spacing={3} align="stretch">
                          <HStack justify="space-between" align="center">
                            <HStack spacing={2}>
                              <Text fontWeight="medium" textTransform="capitalize">
                                {provider}
                              </Text>
                              <Checkbox
                                isChecked={isSelected}
                                colorScheme="purple"
                                size="sm"
                                readOnly
                              />
                            </HStack>
                            {metrics && (
                              <Badge
                                colorScheme={getProviderStatusColor(metrics.status)}
                                variant="subtle"
                                fontSize="xs"
                                display="flex"
                                alignItems="center"
                                gap={1}
                              >
                                <Icon as={StatusIcon} boxSize={2} />
                                {metrics.status}
                              </Badge>
                            )}
                          </HStack>
                          
                          {metrics && (
                            <VStack spacing={2} align="stretch">
                              <HStack justify="space-between">
                                <Text fontSize="xs" color="gray.600">Accuracy</Text>
                                <Text fontSize="xs" fontWeight="medium">
                                  {Math.round(metrics.accuracy * 100)}%
                                </Text>
                              </HStack>
                              <Progress
                                value={metrics.accuracy * 100}
                                colorScheme="green"
                                size="sm"
                                borderRadius="full"
                              />
                              <HStack justify="space-between">
                                <Text fontSize="xs" color="gray.600">Response Time</Text>
                                <Text fontSize="xs" fontWeight="medium">
                                  {metrics.responseTime}ms
                                </Text>
                              </HStack>
                            </VStack>
                          )}
                        </VStack>
                      </Box>
                    );
                  })}
                </SimpleGrid>
              </Box>

              <Divider />

              {/* Ensemble Strategy */}
              <Box>
                <Text fontWeight="medium" mb={4}>Ensemble Strategy</Text>
                <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                  <FormControl>
                    <FormLabel>Strategy Type</FormLabel>
                    <Select
                      value={currentConfig.strategy}
                      onChange={(e) => handleConfigChange({ strategy: e.target.value as any })}
                    >
                      <option value="majority_vote">Majority Vote</option>
                      <option value="weighted_average">Weighted Average</option>
                      <option value="best_confidence">Best Confidence</option>
                      <option value="consensus_threshold">Consensus Threshold</option>
                    </Select>
                    <FormHelperText>
                      How to combine responses from multiple providers
                    </FormHelperText>
                  </FormControl>

                  <FormControl>
                    <FormLabel>Fallback Provider</FormLabel>
                    <Select
                      value={currentConfig.fallbackProvider}
                      onChange={(e) => handleConfigChange({ fallbackProvider: e.target.value })}
                    >
                      {availableProviders.map(provider => (
                        <option key={provider} value={provider}>
                          {provider.charAt(0).toUpperCase() + provider.slice(1)}
                        </option>
                      ))}
                    </Select>
                    <FormHelperText>
                      Provider to use if ensemble fails
                    </FormHelperText>
                  </FormControl>
                </SimpleGrid>
              </Box>

              {/* Advanced Settings */}
              {showAdvanced && (
                <>
                  <Divider />
                  <Box>
                    <Text fontWeight="medium" mb={4}>Advanced Settings</Text>
                    <VStack spacing={4} align="stretch">
                      <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                        <FormControl>
                          <FormLabel>Consensus Threshold</FormLabel>
                          <Slider
                            value={currentConfig.threshold}
                            onChange={(value) => handleConfigChange({ threshold: value })}
                            min={0.5}
                            max={1.0}
                            step={0.05}
                            colorScheme="purple"
                          >
                            <SliderTrack>
                              <SliderFilledTrack />
                            </SliderTrack>
                            <SliderThumb />
                          </Slider>
                          <FormHelperText>
                            Minimum agreement required: {Math.round(currentConfig.threshold * 100)}%
                          </FormHelperText>
                        </FormControl>

                        <FormControl>
                          <FormLabel>Max Providers</FormLabel>
                          <NumberInput
                            value={currentConfig.maxProviders}
                            onChange={(_, value) => handleConfigChange({ maxProviders: value })}
                            min={1}
                            max={availableProviders.length}
                          >
                            <NumberInputField />
                            <NumberInputStepper>
                              <NumberIncrementStepper />
                              <NumberDecrementStepper />
                            </NumberInputStepper>
                          </NumberInput>
                          <FormHelperText>
                            Maximum providers to use simultaneously
                          </FormHelperText>
                        </FormControl>

                        <FormControl>
                          <FormLabel>Timeout (seconds)</FormLabel>
                          <NumberInput
                            value={currentConfig.timeout}
                            onChange={(_, value) => handleConfigChange({ timeout: value })}
                            min={5}
                            max={120}
                          >
                            <NumberInputField />
                            <NumberInputStepper>
                              <NumberIncrementStepper />
                              <NumberDecrementStepper />
                            </NumberInputStepper>
                          </NumberInput>
                          <FormHelperText>
                            Maximum wait time for provider responses
                          </FormHelperText>
                        </FormControl>

                        <VStack align="start" spacing={3}>
                          <FormControl display="flex" alignItems="center">
                            <FormLabel mb="0">Enable Caching</FormLabel>
                            <Switch
                              isChecked={currentConfig.enableCaching}
                              onChange={(e) => handleConfigChange({ enableCaching: e.target.checked })}
                              colorScheme="purple"
                            />
                          </FormControl>
                          
                          <FormControl display="flex" alignItems="center">
                            <FormLabel mb="0">Performance Tracking</FormLabel>
                            <Switch
                              isChecked={currentConfig.enablePerformanceTracking}
                              onChange={(e) => handleConfigChange({ enablePerformanceTracking: e.target.checked })}
                              colorScheme="purple"
                            />
                          </FormControl>
                        </VStack>
                      </SimpleGrid>
                    </VStack>
                  </Box>
                </>
              )}

              {/* Performance Metrics */}
              {showPerformanceMetrics && (
                <>
                  <Divider />
                  <Box>
                    <HStack justify="space-between" align="center" mb={4}>
                      <Text fontWeight="medium">Performance Metrics</Text>
                      <Badge colorScheme="blue" variant="subtle">
                        Last 24 hours
                      </Badge>
                    </HStack>
                    <SimpleGrid columns={{ base: 2, md: 4 }} spacing={4}>
                      <Stat size="sm">
                        <StatLabel>Total Requests</StatLabel>
                        <StatNumber>
                          {providerMetrics.reduce((sum, m) => sum + m.totalRequests, 0)}
                        </StatNumber>
                        <StatHelpText>
                          <StatArrow type="increase" />
                          12%
                        </StatHelpText>
                      </Stat>
                      
                      <Stat size="sm">
                        <StatLabel>Avg Response Time</StatLabel>
                        <StatNumber>
                          {Math.round(providerMetrics.reduce((sum, m) => sum + m.responseTime, 0) / providerMetrics.length)}ms
                        </StatNumber>
                        <StatHelpText>
                          <StatArrow type="decrease" />
                          5%
                        </StatHelpText>
                      </Stat>
                      
                      <Stat size="sm">
                        <StatLabel>Success Rate</StatLabel>
                        <StatNumber>
                          {Math.round(providerMetrics.reduce((sum, m) => sum + m.successRate, 0) / providerMetrics.length * 100)}%
                        </StatNumber>
                        <StatHelpText>
                          <StatArrow type="increase" />
                          2%
                        </StatHelpText>
                      </Stat>
                      
                      <Stat size="sm">
                        <StatLabel>Cost Efficiency</StatLabel>
                        <StatNumber>
                          ${(providerMetrics.reduce((sum, m) => sum + m.costPerRequest, 0) / providerMetrics.length).toFixed(4)}
                        </StatNumber>
                        <StatHelpText>
                          <StatArrow type="decrease" />
                          8%
                        </StatHelpText>
                      </Stat>
                    </SimpleGrid>
                  </Box>
                </>
              )}

              {/* Warning for configuration issues */}
              {currentConfig.providers.length === 0 && (
                <Alert status="warning" borderRadius="md">
                  <AlertIcon />
                  Please select at least one AI provider to enable ensemble mode.
                </Alert>
              )}

              {currentConfig.providers.length === 1 && (
                <Alert status="info" borderRadius="md">
                  <AlertIcon />
                  Ensemble mode works best with 2 or more providers. Consider adding more providers for better results.
                </Alert>
              )}
            </>
          )}
        </VStack>
      </CardBody>
    </Card>
  );
};

export default MCPEnsembleSelector; 
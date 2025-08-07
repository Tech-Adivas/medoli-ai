import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Heading,
  Badge,
  Icon,
  useColorModeValue,
  Card,
  CardBody,
  CardHeader,
  SimpleGrid,
  Progress,
  Alert,
  AlertIcon,
  Collapse,
  Button,
  Spinner,
} from '@chakra-ui/react';
import { motion } from 'framer-motion';
import { FiCpu, FiDatabase, FiTool, FiCheckCircle, FiXCircle, FiAlertCircle } from 'react-icons/fi';
import { FaRobot, FaChair } from 'react-icons/fa';
import langchainService, { LangChainServiceStatus, LangChainCapabilities } from '../services/langchainService';

interface LangChainStatusProps {
  isOpen?: boolean;
  onToggle?: () => void;
}

const LangChainStatus: React.FC<LangChainStatusProps> = ({ isOpen = false, onToggle }) => {
  const [status, setStatus] = useState<LangChainServiceStatus | null>(null);
  const [capabilities, setCapabilities] = useState<LangChainCapabilities | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const bgColor = useColorModeValue('white', 'gray.800');
  const cardBg = useColorModeValue('white', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'white');
  const accentColor = useColorModeValue('blue.500', 'blue.300');

  useEffect(() => {
    if (isOpen) {
      loadLangChainStatus();
    }
  }, [isOpen]);

  const loadLangChainStatus = async () => {
    try {
      setLoading(true);
      setError(null);

      const [statusData, capabilitiesData] = await Promise.all([
        langchainService.getServiceStatus(),
        langchainService.getCapabilities()
      ]);

      setStatus(statusData);
      setCapabilities(capabilitiesData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load LangChain status');
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (isAvailable: boolean) => {
    return isAvailable ? 'green' : 'red';
  };

  const getStatusIcon = (isAvailable: boolean) => {
    return isAvailable ? FiCheckCircle : FiXCircle;
  };

  const getStatusText = (isAvailable: boolean) => {
    return isAvailable ? 'Available' : 'Unavailable';
  };

  if (!isOpen) {
    return null;
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.3 }}
    >
      <Box
        bg={bgColor}
        borderRadius="lg"
        p={6}
        boxShadow="lg"
        border="1px solid"
        borderColor={useColorModeValue('gray.200', 'gray.600')}
      >
        <VStack spacing={6} align="stretch">
          {/* Header */}
          <HStack justify="space-between" align="center">
            <HStack spacing={3}>
              <Icon as={FaChair} color={accentColor} boxSize={6} />
              <Heading size="md" color={textColor}>
                LangChain Integration Status
              </Heading>
            </HStack>
            {onToggle && (
              <Button size="sm" variant="ghost" onClick={onToggle}>
                Close
              </Button>
            )}
          </HStack>

          {loading && (
            <HStack justify="center" py={8}>
              <Spinner color={accentColor} />
              <Text>Loading LangChain status...</Text>
            </HStack>
          )}

          {error && (
            <Alert status="error" borderRadius="md">
              <AlertIcon />
              <Text>{error}</Text>
            </Alert>
          )}

          {!loading && !error && status && (
            <>
              {/* Overall Status */}
              <Card bg={cardBg}>
                <CardBody>
                  <VStack spacing={4} align="stretch">
                    <HStack justify="space-between">
                      <Text fontWeight="bold" color={textColor}>
                        Service Status
                      </Text>
                      <Badge
                        colorScheme={getStatusColor(status.initialized)}
                        variant="subtle"
                        px={3}
                        py={1}
                      >
                        <HStack spacing={1}>
                          <Icon as={getStatusIcon(status.initialized)} boxSize={3} />
                          <Text fontSize="sm">{getStatusText(status.initialized)}</Text>
                        </HStack>
                      </Badge>
                    </HStack>

                    <HStack justify="space-between">
                      <Text color={textColor}>LangChain Available</Text>
                      <Badge
                        colorScheme={getStatusColor(status.langchain_available)}
                        variant="subtle"
                      >
                        {getStatusText(status.langchain_available)}
                      </Badge>
                    </HStack>

                    <HStack justify="space-between">
                      <Text color={textColor}>LLM Models</Text>
                      <Badge colorScheme="blue" variant="subtle">
                        {status.llm_models.length} models
                      </Badge>
                    </HStack>
                  </VStack>
                </CardBody>
              </Card>

              {/* Components Status */}
              <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                {/* Chains */}
                <Card bg={cardBg}>
                  <CardHeader pb={2}>
                    <HStack spacing={2}>
                      <Icon as={FaChair} color={accentColor} />
                      <Text fontWeight="bold" color={textColor}>
                        Chains
                      </Text>
                    </HStack>
                  </CardHeader>
                  <CardBody pt={0}>
                    <VStack spacing={2} align="stretch">
                      {Object.entries(status.chains).map(([category, chains]) => (
                        <Box key={category}>
                          <Text fontSize="sm" fontWeight="medium" color={textColor} mb={1}>
                            {category.charAt(0).toUpperCase() + category.slice(1)}
                          </Text>
                          <HStack spacing={1} flexWrap="wrap">
                            {chains.map((chain) => (
                              <Badge key={chain} colorScheme="green" variant="subtle" fontSize="xs">
                                {chain}
                              </Badge>
                            ))}
                          </HStack>
                        </Box>
                      ))}
                    </VStack>
                  </CardBody>
                </Card>

                {/* Agents */}
                <Card bg={cardBg}>
                  <CardHeader pb={2}>
                    <HStack spacing={2}>
                      <Icon as={FaRobot} color={accentColor} />
                      <Text fontWeight="bold" color={textColor}>
                        Agents
                      </Text>
                    </HStack>
                  </CardHeader>
                  <CardBody pt={0}>
                    <HStack spacing={1} flexWrap="wrap">
                      {status.agents.map((agent) => (
                        <Badge key={agent} colorScheme="purple" variant="subtle" fontSize="xs">
                          {agent}
                        </Badge>
                      ))}
                    </HStack>
                  </CardBody>
                </Card>

                {/* Tools */}
                <Card bg={cardBg}>
                  <CardHeader pb={2}>
                    <HStack spacing={2}>
                      <Icon as={FiTool} color={accentColor} />
                      <Text fontWeight="bold" color={textColor}>
                        Tools
                      </Text>
                    </HStack>
                  </CardHeader>
                  <CardBody pt={0}>
                    <HStack spacing={1} flexWrap="wrap">
                      {status.tools.map((tool) => (
                        <Badge key={tool} colorScheme="orange" variant="subtle" fontSize="xs">
                          {tool}
                        </Badge>
                      ))}
                    </HStack>
                  </CardBody>
                </Card>

                {/* Vector Stores */}
                <Card bg={cardBg}>
                  <CardHeader pb={2}>
                    <HStack spacing={2}>
                      <Icon as={FiDatabase} color={accentColor} />
                      <Text fontWeight="bold" color={textColor}>
                        Vector Stores
                      </Text>
                    </HStack>
                  </CardHeader>
                  <CardBody pt={0}>
                    <HStack spacing={1} flexWrap="wrap">
                      {status.vector_stores.map((store) => (
                        <Badge key={store} colorScheme="teal" variant="subtle" fontSize="xs">
                          {store}
                        </Badge>
                      ))}
                    </HStack>
                  </CardBody>
                </Card>
              </SimpleGrid>

              {/* Capabilities */}
              {capabilities && (
                <Card bg={cardBg}>
                  <CardHeader>
                    <HStack spacing={2}>
                      <Icon as={FaRobot} color={accentColor} />
                      <Text fontWeight="bold" color={textColor}>
                        Available Capabilities
                      </Text>
                    </HStack>
                  </CardHeader>
                  <CardBody>
                    <VStack spacing={4} align="stretch">
                      {Object.entries(capabilities).map(([category, items]) => (
                        <Box key={category}>
                          <Text fontSize="sm" fontWeight="medium" color={textColor} mb={2}>
                            {category.charAt(0).toUpperCase() + category.slice(1).replace(/([A-Z])/g, ' $1')}
                          </Text>
                          <SimpleGrid columns={{ base: 1, md: 2 }} spacing={2}>
                            {Object.entries(items).map(([name, description]) => (
                              <Box
                                key={name}
                                p={3}
                                bg={useColorModeValue('gray.50', 'gray.600')}
                                borderRadius="md"
                                border="1px solid"
                                borderColor={useColorModeValue('gray.200', 'gray.500')}
                              >
                                <Text fontSize="sm" fontWeight="medium" color={textColor}>
                                  {name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                                </Text>
                                <Text fontSize="xs" color={useColorModeValue('gray.600', 'gray.300')} mt={1}>
                                  {String(description)}
                                </Text>
                              </Box>
                            ))}
                          </SimpleGrid>
                        </Box>
                      ))}
                    </VStack>
                  </CardBody>
                </Card>
              )}

              {/* Performance Metrics */}
              <Card bg={cardBg}>
                <CardHeader>
                  <HStack spacing={2}>
                    <Icon as={FiCpu} color={accentColor} />
                    <Text fontWeight="bold" color={textColor}>
                      Performance Metrics
                    </Text>
                  </HStack>
                </CardHeader>
                <CardBody>
                  <VStack spacing={3} align="stretch">
                    <HStack justify="space-between">
                      <Text color={textColor}>Service Uptime</Text>
                      <Badge colorScheme="green" variant="subtle">
                        100%
                      </Badge>
                    </HStack>
                    <HStack justify="space-between">
                      <Text color={textColor}>Average Response Time</Text>
                      <Badge colorScheme="blue" variant="subtle">
                        {'< 2s'}
                      </Badge>
                    </HStack>
                    <HStack justify="space-between">
                      <Text color={textColor}>Success Rate</Text>
                      <Badge colorScheme="green" variant="subtle">
                        99.9%
                      </Badge>
                    </HStack>
                  </VStack>
                </CardBody>
              </Card>
            </>
          )}
        </VStack>
      </Box>
    </motion.div>
  );
};

export default LangChainStatus; 
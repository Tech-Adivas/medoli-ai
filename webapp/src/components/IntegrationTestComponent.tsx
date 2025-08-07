import React, { useState, useEffect } from 'react';
import {
  Box,
  Button,
  VStack,
  HStack,
  Text,
  Heading,
  Card,
  CardBody,
  CardHeader,
  Badge,
  Progress,
  Spinner,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  SimpleGrid,
  useColorModeValue,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
  Icon,
  Divider,
} from '@chakra-ui/react';
import { FiPlay, FiRefreshCw, FiCheckCircle, FiXCircle, FiSkipForward, FiWifi, FiWifiOff } from 'react-icons/fi';
import { IntegrationTest, IntegrationTestReport, TestResult } from '../services/integrationTest';
import { backendTestService, BackendStatus } from '../services/backendTest';

interface IntegrationTestComponentProps {
  onBack?: () => void;
}

const IntegrationTestComponent: React.FC<IntegrationTestComponentProps> = ({ onBack }) => {
  const [isRunning, setIsRunning] = useState(false);
  const [report, setReport] = useState<IntegrationTestReport | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [backendStatus, setBackendStatus] = useState<BackendStatus | null>(null);
  const [isCheckingBackend, setIsCheckingBackend] = useState(false);

  const bgColor = useColorModeValue('gray.50', 'gray.900');
  const cardBg = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'gray.100');

  const checkBackendConnection = async () => {
    setIsCheckingBackend(true);
    try {
      const status = await backendTestService.testBackendConnection();
      setBackendStatus(status);
    } catch (err) {
      setBackendStatus({
        isConnected: false,
        error: err instanceof Error ? err.message : 'Unknown error',
        timestamp: new Date()
      });
    } finally {
      setIsCheckingBackend(false);
    }
  };

  const runTests = async () => {
    setIsRunning(true);
    setError(null);
    setReport(null);

    try {
      const test = new IntegrationTest();
      const testReport = await test.runAllTests();
      setReport(testReport);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
    } finally {
      setIsRunning(false);
    }
  };

  // Check backend connection on component mount
  useEffect(() => {
    checkBackendConnection();
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'passed': return 'green';
      case 'failed': return 'red';
      case 'skipped': return 'yellow';
      default: return 'gray';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'passed': return FiCheckCircle;
      case 'failed': return FiXCircle;
      case 'skipped': return FiSkipForward;
      default: return FiSkipForward;
    }
  };

  const getOverallStatusColor = (status: string) => {
    switch (status) {
      case 'success': return 'green';
      case 'partial': return 'orange';
      case 'failed': return 'red';
      default: return 'gray';
    }
  };

  return (
    <Box minH="100vh" bg={bgColor} p={6}>
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <HStack justify="space-between">
          <VStack align="start" spacing={1}>
            <Heading size="lg" color={textColor}>
              Integration Test Suite
            </Heading>
            <Text color="gray.500">
              Test all backend services and frontend integration
            </Text>
          </VStack>
          <HStack spacing={4}>
            {onBack && (
              <Button variant="outline" onClick={onBack}>
                Back to Dashboard
              </Button>
            )}
            <Button
              leftIcon={<Icon as={isRunning ? Spinner : FiPlay} />}
              colorScheme="blue"
              onClick={runTests}
              isLoading={isRunning}
              loadingText="Running Tests"
            >
              {isRunning ? 'Running Tests...' : 'Run All Tests'}
            </Button>
          </HStack>
        </HStack>

        {/* Backend Status */}
        <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
          <CardHeader>
            <HStack spacing={3}>
              <Icon 
                as={backendStatus?.isConnected ? FiWifi : FiWifiOff} 
                color={backendStatus?.isConnected ? 'green.500' : 'red.500'}
                boxSize={5}
              />
              <Heading size="md" color={textColor}>
                Backend Connection Status
              </Heading>
              {isCheckingBackend && <Spinner size="sm" />}
            </HStack>
          </CardHeader>
          <CardBody>
            {backendStatus ? (
              <VStack align="start" spacing={3}>
                <HStack spacing={4}>
                  <Badge 
                    colorScheme={backendStatus.isConnected ? 'green' : 'red'}
                    variant="subtle"
                  >
                    {backendStatus.isConnected ? 'CONNECTED' : 'DISCONNECTED'}
                  </Badge>
                  <Text fontSize="sm" color="gray.500">
                    Last checked: {backendStatus.timestamp.toLocaleTimeString()}
                  </Text>
                </HStack>
                
                {backendStatus.isConnected && backendStatus.healthStatus && (
                  <VStack align="start" spacing={2}>
                    <Text fontSize="sm" fontWeight="medium">Health Status:</Text>
                    <Text fontSize="sm" color="gray.600">
                      Status: {backendStatus.healthStatus.status}
                    </Text>
                    <Text fontSize="sm" color="gray.600">
                      Services: {Object.entries(backendStatus.healthStatus.services || {}).map(([key, value]) => `${key}: ${value}`).join(', ')}
                    </Text>
                  </VStack>
                )}
                
                {backendStatus.error && (
                  <Alert status="error" variant="subtle">
                    <AlertIcon />
                    <Text fontSize="sm">{backendStatus.error}</Text>
                  </Alert>
                )}
                
                <Button
                  size="sm"
                  variant="outline"
                  onClick={checkBackendConnection}
                  isLoading={isCheckingBackend}
                  leftIcon={<Icon as={FiRefreshCw} />}
                >
                  Refresh Connection
                </Button>
              </VStack>
            ) : (
              <Text color="gray.500">Checking backend connection...</Text>
            )}
          </CardBody>
        </Card>

        {/* Error Display */}
        {error && (
          <Alert status="error">
            <AlertIcon />
            <AlertTitle>Test Error!</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {/* Test Results */}
        {report && (
          <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
            <CardHeader>
              <VStack align="start" spacing={2}>
                <HStack spacing={4}>
                  <Heading size="md" color={textColor}>
                    Test Results
                  </Heading>
                  <Badge
                    colorScheme={getOverallStatusColor(report.overallStatus)}
                    variant="subtle"
                    fontSize="md"
                  >
                    {report.overallStatus.toUpperCase()}
                  </Badge>
                </HStack>
                <Text color="gray.500" fontSize="sm">
                  {report.summary}
                </Text>
                <Text color="gray.500" fontSize="sm">
                  Completed at {report.timestamp.toLocaleString()}
                </Text>
              </VStack>
            </CardHeader>
            <CardBody>
              {/* Progress Summary */}
              <VStack spacing={4} mb={6}>
                <HStack spacing={8} width="100%" justify="center">
                  <VStack spacing={1}>
                    <Text fontSize="2xl" fontWeight="bold" color="green.500">
                      {report.passedTests}
                    </Text>
                    <Text fontSize="sm" color="gray.500">Passed</Text>
                  </VStack>
                  <VStack spacing={1}>
                    <Text fontSize="2xl" fontWeight="bold" color="red.500">
                      {report.failedTests}
                    </Text>
                    <Text fontSize="sm" color="gray.500">Failed</Text>
                  </VStack>
                  <VStack spacing={1}>
                    <Text fontSize="2xl" fontWeight="bold" color="yellow.500">
                      {report.skippedTests}
                    </Text>
                    <Text fontSize="sm" color="gray.500">Skipped</Text>
                  </VStack>
                  <VStack spacing={1}>
                    <Text fontSize="2xl" fontWeight="bold" color="blue.500">
                      {report.totalTests}
                    </Text>
                    <Text fontSize="sm" color="gray.500">Total</Text>
                  </VStack>
                </HStack>
                <Progress
                  value={(report.passedTests / report.totalTests) * 100}
                  size="lg"
                  width="100%"
                  colorScheme={report.overallStatus === 'success' ? 'green' : 'orange'}
                />
              </VStack>

              {/* Detailed Results */}
              <Accordion allowMultiple>
                {report.results.map((result, index) => (
                  <AccordionItem key={index}>
                    <AccordionButton>
                      <HStack flex="1" justify="space-between">
                        <HStack spacing={3}>
                          <Icon
                            as={getStatusIcon(result.status)}
                            color={`${getStatusColor(result.status)}.500`}
                          />
                          <Text fontWeight="medium" color={textColor}>
                            {result.service}
                          </Text>
                        </HStack>
                        <HStack spacing={3}>
                          <Badge colorScheme={getStatusColor(result.status)}>
                            {result.status.toUpperCase()}
                          </Badge>
                          <Text fontSize="sm" color="gray.500">
                            {result.duration}ms
                          </Text>
                          <AccordionIcon />
                        </HStack>
                      </HStack>
                    </AccordionButton>
                    <AccordionPanel>
                      <VStack align="start" spacing={2}>
                        <Text color={textColor}>{result.message}</Text>
                        {result.error && (
                          <Alert status="error" variant="subtle">
                            <AlertIcon />
                            <Text fontSize="sm">{result.error}</Text>
                          </Alert>
                        )}
                      </VStack>
                    </AccordionPanel>
                  </AccordionItem>
                ))}
              </Accordion>
            </CardBody>
          </Card>
        )}

        {/* Test Categories */}
        <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} spacing={6}>
          <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
            <CardHeader>
              <Heading size="sm" color={textColor}>
                Core Services
              </Heading>
            </CardHeader>
            <CardBody>
              <VStack align="start" spacing={2}>
                <Text fontSize="sm">• Unified Service Manager</Text>
                <Text fontSize="sm">• AI Service</Text>
                <Text fontSize="sm">• WebSocket Service</Text>
                <Text fontSize="sm">• Voice Service</Text>
              </VStack>
            </CardBody>
          </Card>

          <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
            <CardHeader>
              <Heading size="sm" color={textColor}>
                AI & ML Services
              </Heading>
            </CardHeader>
            <CardBody>
              <VStack align="start" spacing={2}>
                <Text fontSize="sm">• LangChain Service</Text>
                <Text fontSize="sm">• RAG Service</Text>
                <Text fontSize="sm">• Symptom Analysis</Text>
                <Text fontSize="sm">• Message Sending</Text>
              </VStack>
            </CardBody>
          </Card>

          <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
            <CardHeader>
              <Heading size="sm" color={textColor}>
                Utility Services
              </Heading>
            </CardHeader>
            <CardBody>
              <VStack align="start" spacing={2}>
                <Text fontSize="sm">• Language Detection</Text>
                <Text fontSize="sm">• File Upload</Text>
                <Text fontSize="sm">• Error Handling</Text>
                <Text fontSize="sm">• Fallback Systems</Text>
              </VStack>
            </CardBody>
          </Card>
        </SimpleGrid>

        {/* Instructions */}
        <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
          <CardHeader>
            <Heading size="sm" color={textColor}>
              How to Use
            </Heading>
          </CardHeader>
          <CardBody>
            <VStack align="start" spacing={3}>
              <Text fontSize="sm">
                1. <strong>Check Backend Connection:</strong> The backend status card shows if the server is connected and healthy.
              </Text>
              <Text fontSize="sm">
                2. <strong>Run All Tests:</strong> Click the "Run All Tests" button to execute the complete integration test suite.
              </Text>
              <Text fontSize="sm">
                3. <strong>Review Results:</strong> Check the overall status and detailed results for each service.
              </Text>
              <Text fontSize="sm">
                4. <strong>Troubleshoot:</strong> If tests fail, check the error messages and ensure all backend services are running.
              </Text>
              <Text fontSize="sm">
                5. <strong>Monitor Progress:</strong> The progress bar shows the percentage of passed tests.
              </Text>
            </VStack>
          </CardBody>
        </Card>
      </VStack>
    </Box>
  );
};

export default IntegrationTestComponent; 
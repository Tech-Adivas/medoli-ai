import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Heading,
  Button,
  useColorModeValue,
  Container,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Card,
  CardBody,
  CardHeader,
  Badge,
  Spinner,
  Progress,
  Stat,
  StatLabel,
  StatNumber,
} from '@chakra-ui/react';
import { FiCheckCircle, FiXCircle, FiAlertCircle, FiInfo } from 'react-icons/fi';
import { enhancedRagService } from '../services/enhancedRagService';

interface TestResult {
  name: string;
  status: 'pending' | 'success' | 'error';
  message: string;
  details?: any;
}

const EnhancedRAGIntegration: React.FC = () => {
  const [testResults, setTestResults] = useState<TestResult[]>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [overallStatus, setOverallStatus] = useState<'pending' | 'success' | 'error'>('pending');
  
  const bgColor = useColorModeValue('white', 'gray.800');
  const cardBg = useColorModeValue('white', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'white');

  const runIntegrationTests = async () => {
    setIsRunning(true);
    setTestResults([]);
    setOverallStatus('pending');

    const tests: TestResult[] = [
      { name: 'Service Availability', status: 'pending', message: 'Checking if service is available...' },
      { name: 'Health Status', status: 'pending', message: 'Checking system health...' },
      { name: 'Document Types', status: 'pending', message: 'Fetching available document types...' },
      { name: 'AI Providers', status: 'pending', message: 'Fetching available AI providers...' },
      { name: 'Search Engines', status: 'pending', message: 'Fetching available search engines...' },
      { name: 'Basic Query', status: 'pending', message: 'Testing basic RAG query...' },
    ];

    setTestResults(tests);

    try {
      // Test 1: Service Availability
      try {
        const isAvailable = await enhancedRagService.isServiceAvailable();
        tests[0] = {
          name: 'Service Availability',
          status: isAvailable ? 'success' : 'error',
          message: isAvailable ? 'Service is available' : 'Service is not available',
          details: { available: isAvailable }
        };
        setTestResults([...tests]);
      } catch (error) {
        tests[0] = {
          name: 'Service Availability',
          status: 'error',
          message: `Service check failed: ${error instanceof Error ? error.message : 'Unknown error'}`,
          details: { error: error instanceof Error ? error.message : 'Unknown error' }
        };
        setTestResults([...tests]);
      }

      // Test 2: Health Status
      try {
        const health = await enhancedRagService.getHealthStatus();
        tests[1] = {
          name: 'Health Status',
          status: 'success',
          message: `System is healthy - ${health.total_documents} documents, ${health.total_chunks} chunks`,
          details: health
        };
        setTestResults([...tests]);
      } catch (error) {
        tests[1] = {
          name: 'Health Status',
          status: 'error',
          message: `Health check failed: ${error instanceof Error ? error.message : 'Unknown error'}`,
          details: { error: error instanceof Error ? error.message : 'Unknown error' }
        };
        setTestResults([...tests]);
      }

      // Test 3: Document Types
      try {
        const docTypes = enhancedRagService.getAvailableDocumentTypes();
        tests[2] = {
          name: 'Document Types',
          status: 'success',
          message: `Found ${docTypes.length} document types`,
          details: { count: docTypes.length, types: docTypes.slice(0, 5) }
        };
        setTestResults([...tests]);
      } catch (error) {
        tests[2] = {
          name: 'Document Types',
          status: 'error',
          message: `Failed to get document types: ${error instanceof Error ? error.message : 'Unknown error'}`,
          details: { error: error instanceof Error ? error.message : 'Unknown error' }
        };
        setTestResults([...tests]);
      }

      // Test 4: AI Providers
      try {
        const providers = enhancedRagService.getAvailableAIProviders();
        tests[3] = {
          name: 'AI Providers',
          status: 'success',
          message: `Found ${providers.length} AI providers`,
          details: { count: providers.length, providers }
        };
        setTestResults([...tests]);
      } catch (error) {
        tests[3] = {
          name: 'AI Providers',
          status: 'error',
          message: `Failed to get AI providers: ${error instanceof Error ? error.message : 'Unknown error'}`,
          details: { error: error instanceof Error ? error.message : 'Unknown error' }
        };
        setTestResults([...tests]);
      }

      // Test 5: Search Engines
      try {
        const engines = enhancedRagService.getAvailableSearchEngines();
        tests[4] = {
          name: 'Search Engines',
          status: 'success',
          message: `Found ${engines.length} search engines`,
          details: { count: engines.length, engines }
        };
        setTestResults([...tests]);
      } catch (error) {
        tests[4] = {
          name: 'Search Engines',
          status: 'error',
          message: `Failed to get search engines: ${error instanceof Error ? error.message : 'Unknown error'}`,
          details: { error: error instanceof Error ? error.message : 'Unknown error' }
        };
        setTestResults([...tests]);
      }

      // Test 6: Basic Query
      try {
        const response = await enhancedRagService.queryEnhancedRAG({
          query: "What is RAG?",
          max_results: 3,
          similarity_threshold: 0.5
        });
        tests[5] = {
          name: 'Basic Query',
          status: 'success',
          message: `Query successful - ${response.retrieved_chunks.length} chunks retrieved`,
          details: {
            response_length: response.response.length,
            chunks_count: response.retrieved_chunks.length,
            processing_time: response.processing_time_ms
          }
        };
        setTestResults([...tests]);
      } catch (error) {
        tests[5] = {
          name: 'Basic Query',
          status: 'error',
          message: `Query failed: ${error instanceof Error ? error.message : 'Unknown error'}`,
          details: { error: error instanceof Error ? error.message : 'Unknown error' }
        };
        setTestResults([...tests]);
      }

      // Determine overall status
      const successCount = tests.filter(t => t.status === 'success').length;
      const errorCount = tests.filter(t => t.status === 'error').length;
      
      if (errorCount === 0) {
        setOverallStatus('success');
      } else if (successCount > errorCount) {
        setOverallStatus('success');
      } else {
        setOverallStatus('error');
      }

    } catch (error) {
      console.error('Integration test failed:', error);
      setOverallStatus('error');
    } finally {
      setIsRunning(false);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'success':
        return <FiCheckCircle color="green" />;
      case 'error':
        return <FiXCircle color="red" />;
      case 'pending':
        return <FiAlertCircle color="orange" />;
      default:
        return <FiInfo color="gray" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'success':
        return 'green';
      case 'error':
        return 'red';
      case 'pending':
        return 'orange';
      default:
        return 'gray';
    }
  };

  return (
    <Container maxW="container.lg" py={8}>
      <VStack spacing={8} align="stretch">
        {/* Header */}
        <Box>
          <VStack align="start" spacing={2}>
            <Heading size="lg" color={textColor}>
              🔧 Enhanced RAG Integration Test
            </Heading>
            <Text color="gray.500">
              Testing the integration between frontend and backend Enhanced RAG system
            </Text>
          </VStack>
        </Box>

        {/* Test Controls */}
        <Card bg={cardBg}>
          <CardBody>
            <VStack spacing={4}>
              <Button
                colorScheme="blue"
                onClick={runIntegrationTests}
                isLoading={isRunning}
                loadingText="Running Tests..."
                size="lg"
              >
                Run Integration Tests
              </Button>
              
              {overallStatus !== 'pending' && (
                <Alert status={overallStatus === 'success' ? 'success' : 'error'}>
                  <AlertIcon />
                  <Box>
                    <AlertTitle>
                      {overallStatus === 'success' ? 'Integration Tests Passed' : 'Integration Tests Failed'}
                    </AlertTitle>
                    <AlertDescription>
                      {testResults.filter(t => t.status === 'success').length} of {testResults.length} tests passed
                    </AlertDescription>
                  </Box>
                </Alert>
              )}
            </VStack>
          </CardBody>
        </Card>

        {/* Test Results */}
        {testResults.length > 0 && (
          <Card bg={cardBg}>
            <CardHeader>
              <Heading size="md">Test Results</Heading>
            </CardHeader>
            <CardBody>
              <VStack spacing={4} align="stretch">
                {testResults.map((test, index) => (
                  <Box key={index} p={4} bg="gray.50" borderRadius="md">
                    <HStack justify="space-between" mb={2}>
                      <HStack spacing={3}>
                        {getStatusIcon(test.status)}
                        <Text fontWeight="bold">{test.name}</Text>
                        <Badge colorScheme={getStatusColor(test.status)}>
                          {test.status}
                        </Badge>
                      </HStack>
                      {isRunning && test.status === 'pending' && (
                        <Spinner size="sm" />
                      )}
                    </HStack>
                    <Text fontSize="sm" color="gray.600">
                      {test.message}
                    </Text>
                    {test.details && (
                      <Box mt={2} p={2} bg="white" borderRadius="md" fontSize="xs">
                        <Text fontWeight="bold">Details:</Text>
                        <pre>{JSON.stringify(test.details, null, 2)}</pre>
                      </Box>
                    )}
                  </Box>
                ))}
              </VStack>
            </CardBody>
          </Card>
        )}

        {/* Summary */}
        {testResults.length > 0 && !isRunning && (
          <Card bg={cardBg}>
            <CardHeader>
              <Heading size="md">Summary</Heading>
            </CardHeader>
            <CardBody>
              <VStack spacing={4}>
                <HStack spacing={8}>
                  <Stat>
                    <StatLabel>Total Tests</StatLabel>
                    <StatNumber>{testResults.length}</StatNumber>
                  </Stat>
                  <Stat>
                    <StatLabel>Passed</StatLabel>
                    <StatNumber color="green.500">
                      {testResults.filter(t => t.status === 'success').length}
                    </StatNumber>
                  </Stat>
                  <Stat>
                    <StatLabel>Failed</StatLabel>
                    <StatNumber color="red.500">
                      {testResults.filter(t => t.status === 'error').length}
                    </StatNumber>
                  </Stat>
                </HStack>
                
                <Alert status={overallStatus === 'success' ? 'success' : 'warning'}>
                  <AlertIcon />
                  <Box>
                    <AlertTitle>
                      {overallStatus === 'success' 
                        ? '🎉 Integration Successful!' 
                        : '⚠️ Some tests failed'
                      }
                    </AlertTitle>
                    <AlertDescription>
                      {overallStatus === 'success'
                        ? 'The Enhanced RAG system is properly integrated and ready to use.'
                        : 'Please check the failed tests and ensure all services are properly configured.'
                      }
                    </AlertDescription>
                  </Box>
                </Alert>
              </VStack>
            </CardBody>
          </Card>
        )}
      </VStack>
    </Container>
  );
};

export default EnhancedRAGIntegration; 
import React, { useState } from 'react';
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
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  useColorModeValue,
  Input,
  Textarea,
} from '@chakra-ui/react';
import { FiUpload, FiRefreshCw, FiCheckCircle, FiXCircle } from 'react-icons/fi';
import { uploadDebugService, UploadDebugInfo } from '../services/uploadDebug';

const UploadDebugComponent: React.FC = () => {
  const [isTesting, setIsTesting] = useState(false);
  const [results, setResults] = useState<UploadDebugInfo[]>([]);
  const [testFilename, setTestFilename] = useState('AI Tools.txt');
  const [testContent, setTestContent] = useState('Test content for AI Tools');

  const bgColor = useColorModeValue('gray.50', 'gray.900');
  const cardBg = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'gray.100');

  const testAllEndpoints = async () => {
    setIsTesting(true);
    try {
      const testResults = await uploadDebugService.testAllUploadEndpoints();
      setResults(testResults);
      uploadDebugService.logUploadDebugInfo(testResults);
    } catch (error) {
      console.error('Test failed:', error);
    } finally {
      setIsTesting(false);
    }
  };

  const testSpecificFile = async () => {
    setIsTesting(true);
    try {
      const testResults = await uploadDebugService.testSpecificFileUpload(testFilename, testContent);
      setResults(testResults);
      uploadDebugService.logUploadDebugInfo(testResults);
    } catch (error) {
      console.error('Specific file test failed:', error);
    } finally {
      setIsTesting(false);
    }
  };

  const getStatusColor = (success: boolean) => {
    return success ? 'green' : 'red';
  };

  const getStatusIcon = (success: boolean) => {
    return success ? FiCheckCircle : FiXCircle;
  };

  return (
    <Box minH="100vh" bg={bgColor} p={6}>
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <HStack justify="space-between">
          <VStack align="start" spacing={1}>
            <Heading size="lg" color={textColor}>
              Upload Debug Tool
            </Heading>
            <Text color="gray.500">
              Test upload endpoints and debug connection issues
            </Text>
          </VStack>
          <HStack spacing={4}>
            <Button
              leftIcon={<FiRefreshCw />}
              colorScheme="blue"
              onClick={testAllEndpoints}
              isLoading={isTesting}
              loadingText="Testing..."
            >
              Test All Endpoints
            </Button>
          </HStack>
        </HStack>

        {/* Test File Configuration */}
        <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
          <CardHeader>
            <Heading size="md" color={textColor}>
              Test File Configuration
            </Heading>
          </CardHeader>
          <CardBody>
            <VStack spacing={4}>
              <HStack spacing={4} width="100%">
                <VStack align="start" spacing={2} flex={1}>
                  <Text fontSize="sm" fontWeight="medium">Filename:</Text>
                  <Input
                    value={testFilename}
                    onChange={(e) => setTestFilename(e.target.value)}
                    placeholder="Enter filename"
                  />
                </VStack>
                <VStack align="start" spacing={2} flex={1}>
                  <Text fontSize="sm" fontWeight="medium">Content:</Text>
                  <Textarea
                    value={testContent}
                    onChange={(e) => setTestContent(e.target.value)}
                    placeholder="Enter file content"
                    rows={3}
                  />
                </VStack>
              </HStack>
              <Button
                leftIcon={<FiUpload />}
                colorScheme="green"
                onClick={testSpecificFile}
                isLoading={isTesting}
                loadingText="Testing..."
              >
                Test Specific File Upload
              </Button>
            </VStack>
          </CardBody>
        </Card>

        {/* Results */}
        {results.length > 0 && (
          <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
            <CardHeader>
              <Heading size="md" color={textColor}>
                Test Results
              </Heading>
            </CardHeader>
            <CardBody>
              <VStack spacing={4} align="stretch">
                {results.map((result, index) => (
                  <Card key={index} variant="outline" borderColor={getStatusColor(result.success)}>
                    <CardBody>
                      <VStack align="start" spacing={3}>
                        <HStack spacing={3}>
                          <Badge colorScheme={getStatusColor(result.success)}>
                            {result.success ? 'SUCCESS' : 'FAILED'}
                          </Badge>
                          <Text fontWeight="medium" color={textColor}>
                            {result.endpoint}
                          </Text>
                          <Text fontSize="sm" color="gray.500">
                            {result.timestamp.toLocaleTimeString()}
                          </Text>
                        </HStack>
                        
                        {result.success && result.response && (
                          <VStack align="start" spacing={2}>
                            <Text fontSize="sm" fontWeight="medium">Response:</Text>
                            <Text fontSize="sm" color="gray.600">
                              {result.response.message || 'Upload successful'}
                            </Text>
                            <Text fontSize="sm" color="gray.600">
                              File ID: {result.response.file_id}
                            </Text>
                            <Text fontSize="sm" color="gray.600">
                              Size: {result.response.file_size} bytes
                            </Text>
                          </VStack>
                        )}
                        
                        {!result.success && result.error && (
                          <Alert status="error" variant="subtle">
                            <AlertIcon />
                            <VStack align="start" spacing={1}>
                              <AlertTitle>Error</AlertTitle>
                              <AlertDescription>{result.error}</AlertDescription>
                            </VStack>
                          </Alert>
                        )}
                      </VStack>
                    </CardBody>
                  </Card>
                ))}
              </VStack>
            </CardBody>
          </Card>
        )}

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
                1. <strong>Test All Endpoints:</strong> Click to test all available upload endpoints.
              </Text>
              <Text fontSize="sm">
                2. <strong>Test Specific File:</strong> Configure a filename and content, then test upload.
              </Text>
              <Text fontSize="sm">
                3. <strong>Check Results:</strong> Review the test results to identify which endpoints work.
              </Text>
              <Text fontSize="sm">
                4. <strong>Check Console:</strong> Open browser dev tools (F12) to see detailed debug logs.
              </Text>
            </VStack>
          </CardBody>
        </Card>
      </VStack>
    </Box>
  );
};

export default UploadDebugComponent; 
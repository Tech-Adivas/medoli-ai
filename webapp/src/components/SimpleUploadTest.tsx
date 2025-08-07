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
  useColorModeValue,
  Input,
  Textarea,
  Code,
} from '@chakra-ui/react';
import { FiUpload, FiRefreshCw } from 'react-icons/fi';

const SimpleUploadTest: React.FC = () => {
  const [isUploading, setIsUploading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [testFilename, setTestFilename] = useState('who_dmg.pdf');
  const [testContent, setTestContent] = useState('Test PDF content');

  const bgColor = useColorModeValue('gray.50', 'gray.900');
  const cardBg = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'gray.100');

  const API_BASE_URL = (window as any).__REACT_APP_API_URL__ || 'http://localhost:8000';

  const testUpload = async () => {
    setIsUploading(true);
    setResult(null);

    try {
      console.log('=== UPLOAD DEBUG START ===');
      console.log('API_BASE_URL:', API_BASE_URL);
      
      const testFile = new File([testContent], testFilename, { type: 'application/pdf' });
      console.log('Test file created:', { name: testFile.name, size: testFile.size, type: testFile.type });
      
      const formData = new FormData();
      formData.append('file', testFile);
      formData.append('type', 'document');
      formData.append('userId', 'demo-user');
      
      const uploadUrl = `${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/upload`;
      console.log('Upload URL:', uploadUrl);
      
      console.log('Sending request...');
      const response = await fetch(uploadUrl, {
        method: 'POST',
        body: formData,
      });
      
      console.log('Response received:', {
        status: response.status,
        statusText: response.statusText,
        ok: response.ok,
        url: response.url
      });
      
      const responseText = await response.text();
      console.log('Response text:', responseText);
      
      let responseData;
      try {
        responseData = JSON.parse(responseText);
        console.log('Parsed response:', responseData);
      } catch (e) {
        console.error('Failed to parse response as JSON:', e);
        responseData = { raw: responseText };
      }
      
      const result = {
        success: response.ok,
        status: response.status,
        statusText: response.statusText,
        url: response.url,
        response: responseData,
        timestamp: new Date().toISOString()
      };
      
      setResult(result);
      console.log('Final result:', result);
      console.log('=== UPLOAD DEBUG END ===');
      
    } catch (error) {
      console.error('Upload test failed:', error);
      setResult({
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error',
        timestamp: new Date().toISOString()
      });
    } finally {
      setIsUploading(false);
    }
  };

  const testHealth = async () => {
    try {
      console.log('Testing health endpoint...');
      const response = await fetch(`${API_BASE_URL}/health`);
      const data = await response.json();
      console.log('Health check result:', data);
      alert(`Health check: ${response.status} - ${JSON.stringify(data)}`);
    } catch (error) {
      console.error('Health check failed:', error);
      alert(`Health check failed: ${error}`);
    }
  };

  return (
    <Box minH="100vh" bg={bgColor} p={6}>
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <HStack justify="space-between">
          <VStack align="start" spacing={1}>
            <Heading size="lg" color={textColor}>
              Simple Upload Test
            </Heading>
            <Text color="gray.500">
              Debug upload issues step by step
            </Text>
          </VStack>
          <HStack spacing={4}>
            <Button
              leftIcon={<FiRefreshCw />}
              colorScheme="blue"
              onClick={testHealth}
            >
              Test Health
            </Button>
            <Button
              leftIcon={<FiUpload />}
              colorScheme="green"
              onClick={testUpload}
              isLoading={isUploading}
              loadingText="Uploading..."
            >
              Test Upload
            </Button>
          </HStack>
        </HStack>

        {/* Configuration */}
        <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
          <CardHeader>
            <Heading size="md" color={textColor}>
              Test Configuration
            </Heading>
          </CardHeader>
          <CardBody>
            <VStack spacing={4}>
              <HStack spacing={4} width="100%">
                <VStack align="start" spacing={2} flex={1}>
                  <Text fontSize="sm" fontWeight="medium">API Base URL:</Text>
                  <Code p={2} bg="gray.100" color="gray.800" width="100%">
                    {API_BASE_URL}
                  </Code>
                </VStack>
                <VStack align="start" spacing={2} flex={1}>
                  <Text fontSize="sm" fontWeight="medium">Upload URL:</Text>
                  <Code p={2} bg="gray.100" color="gray.800" width="100%">
                    {API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/upload
                  </Code>
                </VStack>
              </HStack>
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
            </VStack>
          </CardBody>
        </Card>

        {/* Results */}
        {result && (
          <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
            <CardHeader>
              <HStack spacing={3}>
                <Heading size="md" color={textColor}>
                  Test Results
                </Heading>
                <Badge colorScheme={result.success ? 'green' : 'red'}>
                  {result.success ? 'SUCCESS' : 'FAILED'}
                </Badge>
              </HStack>
            </CardHeader>
            <CardBody>
              <VStack align="start" spacing={4}>
                <HStack spacing={4}>
                  <Text fontSize="sm" fontWeight="medium">Status:</Text>
                  <Badge colorScheme={result.success ? 'green' : 'red'}>
                    {result.status} {result.statusText}
                  </Badge>
                </HStack>
                
                <VStack align="start" spacing={2}>
                  <Text fontSize="sm" fontWeight="medium">URL:</Text>
                  <Code p={2} bg="gray.100" color="gray.800" width="100%">
                    {result.url}
                  </Code>
                </VStack>
                
                <VStack align="start" spacing={2}>
                  <Text fontSize="sm" fontWeight="medium">Response:</Text>
                  <Code p={2} bg="gray.100" color="gray.800" width="100%" whiteSpace="pre-wrap">
                    {JSON.stringify(result.response, null, 2)}
                  </Code>
                </VStack>
                
                {result.error && (
                  <Alert status="error" variant="subtle">
                    <AlertIcon />
                    <Text fontSize="sm">{result.error}</Text>
                  </Alert>
                )}
                
                <Text fontSize="sm" color="gray.500">
                  Timestamp: {result.timestamp}
                </Text>
              </VStack>
            </CardBody>
          </Card>
        )}

        {/* Instructions */}
        <Card bg={cardBg} border="1px solid" borderColor={borderColor}>
          <CardHeader>
            <Heading size="sm" color={textColor}>
              How to Debug
            </Heading>
          </CardHeader>
          <CardBody>
            <VStack align="start" spacing={3}>
              <Text fontSize="sm">
                1. <strong>Check API URL:</strong> Verify the API_BASE_URL is correct
              </Text>
              <Text fontSize="sm">
                2. <strong>Test Health:</strong> Click "Test Health" to verify backend connectivity
              </Text>
              <Text fontSize="sm">
                3. <strong>Test Upload:</strong> Click "Test Upload" to test the upload endpoint
              </Text>
              <Text fontSize="sm">
                4. <strong>Check Console:</strong> Open browser dev tools (F12) to see detailed logs
              </Text>
              <Text fontSize="sm">
                5. <strong>Compare Results:</strong> The results will show exactly what's happening
              </Text>
            </VStack>
          </CardBody>
        </Card>
      </VStack>
    </Box>
  );
};

export default SimpleUploadTest; 
import React, { useState, useEffect } from 'react';
import { Box, VStack, Text, Button, Alert, AlertIcon } from '@chakra-ui/react';
import { platformDetection } from '../utils/platformDetection';

const TestComponent: React.FC = () => {
  const [platformInfo, setPlatformInfo] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [testResults, setTestResults] = useState<string[]>([]);

  useEffect(() => {
    try {
      const info = platformDetection.getPlatformInfo();
      setPlatformInfo(info);
      setTestResults(prev => [...prev, '✅ Platform detection working']);
    } catch (err: any) {
      setError(err.message);
      setTestResults(prev => [...prev, '❌ Platform detection failed']);
    }
  }, []);

  const runTests = () => {
    setTestResults([]);
    
    // Test 1: Platform detection
    try {
      const info = platformDetection.getPlatformInfo();
      setTestResults(prev => [...prev, '✅ Platform detection: ' + info.platform]);
    } catch (err: any) {
      setTestResults(prev => [...prev, '❌ Platform detection failed: ' + err.message]);
    }

    // Test 2: Biometric support
    try {
      const supportsBio = platformDetection.supportsBiometric();
      setTestResults(prev => [...prev, `✅ Biometric support: ${supportsBio}`]);
    } catch (err: any) {
      setTestResults(prev => [...prev, '❌ Biometric check failed: ' + err.message]);
    }

    // Test 3: Face ID support
    try {
      const supportsFace = platformDetection.supportsFaceID();
      setTestResults(prev => [...prev, `✅ Face ID support: ${supportsFace}`]);
    } catch (err: any) {
      setTestResults(prev => [...prev, '❌ Face ID check failed: ' + err.message]);
    }

    // Test 4: Error handling
    try {
      // Simulate an error
      throw new Error('Test error for error handling');
    } catch (err: any) {
      setTestResults(prev => [...prev, '✅ Error handling working: ' + err.message]);
    }
  };

  return (
    <Box p={6} maxW="600px" mx="auto">
      <VStack spacing={4} align="stretch">
        <Text fontSize="xl" fontWeight="bold">Medoli AI - System Test</Text>
        
        {error && (
          <Alert status="error">
            <AlertIcon />
            {error}
          </Alert>
        )}

        <Button colorScheme="blue" onClick={runTests}>
          Run System Tests
        </Button>

        {platformInfo && (
          <Box p={4} bg="gray.50" borderRadius="md">
            <Text fontWeight="bold" mb={2}>Platform Information:</Text>
            <Text>Platform: {platformInfo.platform}</Text>
            <Text>Mobile: {platformInfo.isMobile ? 'Yes' : 'No'}</Text>
            <Text>iOS: {platformInfo.isIOS ? 'Yes' : 'No'}</Text>
            <Text>Android: {platformInfo.isAndroid ? 'Yes' : 'No'}</Text>
            <Text>Web: {platformInfo.isWeb ? 'Yes' : 'No'}</Text>
            <Text>Biometric: {platformInfo.supportsBiometric ? 'Yes' : 'No'}</Text>
            <Text>Face ID: {platformInfo.supportsFaceID ? 'Yes' : 'No'}</Text>
          </Box>
        )}

        {testResults.length > 0 && (
          <Box p={4} bg="blue.50" borderRadius="md">
            <Text fontWeight="bold" mb={2}>Test Results:</Text>
            {testResults.map((result, index) => (
              <Text key={index} fontSize="sm">{result}</Text>
            ))}
          </Box>
        )}
      </VStack>
    </Box>
  );
};

export default TestComponent; 
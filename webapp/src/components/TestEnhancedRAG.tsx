import React from 'react';
import { Box, Text, Heading } from '@chakra-ui/react';
import AppLayout from './shared/AppLayout';

const TestEnhancedRAG: React.FC = () => {
  return (
    <AppLayout title="Test Enhanced RAG" subtitle="Testing Component">
      <Box p={6}>
        <Heading>Test Enhanced RAG System</Heading>
        <Text>This is a test component to verify the Enhanced RAG System works correctly.</Text>
      </Box>
    </AppLayout>
  );
};

export default TestEnhancedRAG; 
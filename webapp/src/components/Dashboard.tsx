import React from 'react';
import { Box, VStack, Text, Heading } from '@chakra-ui/react';

interface DashboardProps {
  setView?: React.Dispatch<React.SetStateAction<string>>;
  user?: { name?: string; avatar?: string; fullName?: string; email?: string } | null;
  onSymptomAnalysisClick?: () => void;
  useEnhancedSymptomAnalysis?: boolean;
  onLogout?: () => void;
  currentView?: string;
}

const Dashboard: React.FC<DashboardProps> = ({ 
  setView, 
  user, 
  onSymptomAnalysisClick, 
  useEnhancedSymptomAnalysis = true, 
  onLogout, 
  currentView = 'dashboard' 
}) => {
  return (
    <Box minH="100vh" bg="gray.50" p={4}>
      <VStack spacing={6} align="stretch">
        <Box>
          <Heading size="lg" color="blue.600" mb={2}>
            Welcome to Medoli AI Dashboard
          </Heading>
          <Text color="gray.600">
            Your healthcare companion is ready to assist you.
          </Text>
        </Box>
        
        <Box bg="white" p={6} borderRadius="lg" boxShadow="md">
          <Text>
            Dashboard functionality is integrated into the main App component.
          </Text>
        </Box>
      </VStack>
    </Box>
  );
};

export default Dashboard;
import React from 'react';
import {
  Box,
  Button,
  VStack,
  Text,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  useToast,
} from '@chakra-ui/react';
import { FaSignOutAlt, FaKeyboard } from 'react-icons/fa';

interface LogoutTestProps {
  onLogout: () => void;
  isAuthenticated: boolean;
}

const LogoutTest: React.FC<LogoutTestProps> = ({ onLogout, isAuthenticated }) => {
  const toast = useToast();

  const handleTestLogout = () => {
    toast({
      title: 'Testing Logout',
      description: 'Logout functionality is being tested...',
      status: 'info',
      duration: 2000,
      isClosable: true,
    });
    onLogout();
  };

  if (!isAuthenticated) {
    return (
      <Box p={6} maxW="md" mx="auto">
        <Alert status="info">
          <AlertIcon />
          <Box>
            <AlertTitle>Not Authenticated</AlertTitle>
            <AlertDescription>
              Please log in to test the logout functionality.
            </AlertDescription>
          </Box>
        </Alert>
      </Box>
    );
  }

  return (
    <Box p={6} maxW="md" mx="auto">
      <VStack spacing={4} align="stretch">
        <Text fontSize="lg" fontWeight="bold" textAlign="center">
          Logout Functionality Test
        </Text>
        
        <Alert status="info">
          <AlertIcon />
          <Box>
            <AlertTitle>Logout Features Available</AlertTitle>
            <AlertDescription>
              • Header logout button (top-right)
              • Sidebar logout button (desktop)
              • Mobile menu logout option
              • Keyboard shortcut: Ctrl+Shift+L
              • Session timeout (30 minutes)
            </AlertDescription>
          </Box>
        </Alert>

        <Button
          leftIcon={<FaSignOutAlt />}
          colorScheme="red"
          size="lg"
          onClick={handleTestLogout}
          _hover={{ transform: 'translateY(-1px)', boxShadow: 'md' }}
          transition="all 0.2s"
        >
          Test Logout
        </Button>

        <Box
          bg="gray.50"
          p={4}
          borderRadius="md"
          border="1px solid"
          borderColor="gray.200"
        >
          <Text fontSize="sm" fontWeight="medium" mb={2}>
            Keyboard Shortcut:
          </Text>
          <Text fontSize="sm" color="gray.600">
            Press <kbd style={{ 
              background: '#f1f5f9', 
              padding: '2px 6px', 
              borderRadius: '4px', 
              border: '1px solid #cbd5e1',
              fontSize: '0.875em'
            }}>Ctrl</kbd> + <kbd style={{ 
              background: '#f1f5f9', 
              padding: '2px 6px', 
              borderRadius: '4px', 
              border: '1px solid #cbd5e1',
              fontSize: '0.875em'
            }}>Shift</kbd> + <kbd style={{ 
              background: '#f1f5f9', 
              padding: '2px 6px', 
              borderRadius: '4px', 
              border: '1px solid #cbd5e1',
              fontSize: '0.875em'
            }}>L</kbd> to logout quickly
          </Text>
        </Box>

        <Alert status="warning">
          <AlertIcon />
          <Box>
            <AlertTitle>Session Management</AlertTitle>
            <AlertDescription>
              Your session will automatically expire after 30 minutes of inactivity.
              You'll receive a warning 5 minutes before expiration.
            </AlertDescription>
          </Box>
        </Alert>
      </VStack>
    </Box>
  );
};

export default LogoutTest; 
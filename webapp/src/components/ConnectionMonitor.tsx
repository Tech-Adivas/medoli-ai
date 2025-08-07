import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Badge,
  Button,
  Progress,
  Collapse,
  useDisclosure,
  IconButton,
  Tooltip,
} from '@chakra-ui/react';
import { FaSync, FaInfoCircle, FaExclamationTriangle, FaCheckCircle } from 'react-icons/fa';

interface ConnectionStatus {
  isConnected: boolean;
  useWebSocket: boolean;
  connectionQuality: string;
  fallbackMode: boolean;
}

interface ConnectionMonitorProps {
  connectionStatus: ConnectionStatus;
  onReconnect: () => void;
  isReconnecting?: boolean;
}

export const ConnectionMonitor: React.FC<ConnectionMonitorProps> = ({
  connectionStatus,
  onReconnect,
  isReconnecting = false,
}) => {
  const { isOpen, onToggle } = useDisclosure();
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());

  useEffect(() => {
    setLastUpdate(new Date());
  }, [connectionStatus]);

  const getConnectionQualityColor = (quality: string) => {
    switch (quality) {
      case 'excellent':
        return 'green';
      case 'good':
        return 'blue';
      case 'poor':
        return 'orange';
      case 'disconnected':
        return 'red';
      default:
        return 'gray';
    }
  };

  const getConnectionQualityIcon = (quality: string) => {
    switch (quality) {
      case 'excellent':
      case 'good':
        return <FaCheckCircle />;
      case 'poor':
        return <FaExclamationTriangle />;
      case 'disconnected':
        return <FaExclamationTriangle />;
      default:
        return <FaInfoCircle />;
    }
  };

  const getConnectionQualityProgress = (quality: string) => {
    switch (quality) {
      case 'excellent':
        return 100;
      case 'good':
        return 75;
      case 'poor':
        return 25;
      case 'disconnected':
        return 0;
      default:
        return 0;
    }
  };

  const getConnectionAdvice = () => {
    if (connectionStatus.fallbackMode) {
      return 'Using HTTP fallback mode. Real-time features are limited but the service remains functional.';
    }
    
    switch (connectionStatus.connectionQuality) {
      case 'excellent':
        return 'Connection is excellent. All features are available with optimal performance.';
      case 'good':
        return 'Connection is good. Minor delays may occur but functionality is maintained.';
      case 'poor':
        return 'Connection quality is poor. Consider reconnecting for better performance.';
      case 'disconnected':
        return 'Connection is lost. Attempting to reconnect automatically.';
      default:
        return 'Connection status unknown.';
    }
  };

  return (
    <Box
      border="1px solid"
      borderColor="gray.200"
      borderRadius="md"
      p={4}
      bg="white"
      shadow="sm"
    >
      <VStack spacing={3} align="stretch">
        {/* Header */}
        <HStack justify="space-between">
          <HStack spacing={2}>
            <Text fontWeight="bold" fontSize="sm">
              Connection Status
            </Text>
            <IconButton
              aria-label="Toggle connection details"
              icon={<FaInfoCircle />}
              size="xs"
              variant="ghost"
              onClick={onToggle}
            />
          </HStack>
          <Button
            size="sm"
            leftIcon={<FaSync />}
            onClick={onReconnect}
            isLoading={isReconnecting}
            loadingText="Reconnecting"
            colorScheme={connectionStatus.connectionQuality === 'poor' ? 'orange' : 'blue'}
            variant="outline"
          >
            Reconnect
          </Button>
        </HStack>

        {/* Connection Quality Bar */}
        <Box>
          <HStack justify="space-between" mb={2}>
            <HStack spacing={2}>
              {getConnectionQualityIcon(connectionStatus.connectionQuality)}
              <Text fontSize="sm">Connection Quality</Text>
            </HStack>
            <Badge
              colorScheme={getConnectionQualityColor(connectionStatus.connectionQuality)}
              size="sm"
            >
              {connectionStatus.connectionQuality}
            </Badge>
          </HStack>
          <Progress
            value={getConnectionQualityProgress(connectionStatus.connectionQuality)}
            colorScheme={getConnectionQualityColor(connectionStatus.connectionQuality)}
            size="sm"
            borderRadius="full"
          />
        </Box>

        {/* Connection Mode */}
        <HStack justify="space-between">
          <Text fontSize="sm">Connection Mode</Text>
          <Badge
            colorScheme={connectionStatus.useWebSocket ? 'green' : 'orange'}
            variant={connectionStatus.fallbackMode ? 'outline' : 'solid'}
          >
            {connectionStatus.useWebSocket ? 'WebSocket' : 'HTTP'}
            {connectionStatus.fallbackMode && ' (Fallback)'}
          </Badge>
        </HStack>

        {/* Connection Status */}
        <HStack justify="space-between">
          <Text fontSize="sm">Status</Text>
          <Badge
            colorScheme={connectionStatus.isConnected ? 'green' : 'red'}
            variant="solid"
          >
            {connectionStatus.isConnected ? 'Connected' : 'Disconnected'}
          </Badge>
        </HStack>

        {/* Last Update */}
        <HStack justify="space-between">
          <Text fontSize="sm">Last Update</Text>
          <Text fontSize="sm" color="gray.600">
            {lastUpdate.toLocaleTimeString()}
          </Text>
        </HStack>

        {/* Detailed Information */}
        <Collapse in={isOpen} animateOpacity>
          <Box
            mt={3}
            p={3}
            bg="gray.50"
            borderRadius="md"
            border="1px solid"
            borderColor="gray.200"
          >
            <VStack spacing={2} align="stretch">
              <Text fontSize="sm" fontWeight="medium">
                Connection Information
              </Text>
              <Text fontSize="xs" color="gray.600">
                {getConnectionAdvice()}
              </Text>
              
              {connectionStatus.fallbackMode && (
                <Box>
                  <Text fontSize="xs" fontWeight="medium" color="orange.600" mb={1}>
                    Fallback Mode Active
                  </Text>
                  <Text fontSize="xs" color="gray.600">
                    The system has automatically switched to HTTP mode due to WebSocket connection issues. 
                    Real-time features like streaming responses are temporarily disabled, but all core functionality remains available.
                  </Text>
                </Box>
              )}
              
              {connectionStatus.connectionQuality === 'poor' && (
                <Box>
                  <Text fontSize="xs" fontWeight="medium" color="orange.600" mb={1}>
                    Poor Connection Quality
                  </Text>
                  <Text fontSize="xs" color="gray.600">
                    Your connection quality is poor. This may cause delays in responses. 
                    Consider reconnecting or checking your internet connection.
                  </Text>
                </Box>
              )}
            </VStack>
          </Box>
        </Collapse>
      </VStack>
    </Box>
  );
}; 
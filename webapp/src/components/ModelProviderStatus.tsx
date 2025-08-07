import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Badge,
  Icon,
  Tooltip,
  useColorModeValue,
  Collapse,
  Button,
} from '@chakra-ui/react';
import {
  FaFlask,
  FaRobot,
  FaBrain,
  FaWifi,
  FaCrown,
  FaChevronDown,
  FaChevronUp,
} from 'react-icons/fa';
import { AIService } from '../services/aiService';

interface ModelProviderStatusProps {
  aiService: AIService;
}

interface ModelStatus {
  status: string;
  available: boolean;
  priority: string;
}

interface ProviderStatus {
  medgemma: ModelStatus;
  openai: ModelStatus;
  anthropic: ModelStatus;
  websocket: ModelStatus;
}

const ModelProviderStatus: React.FC<ModelProviderStatusProps> = ({ aiService }) => {
  const [status, setStatus] = useState<ProviderStatus | null>(null);
  const [isExpanded, setIsExpanded] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.700', 'gray.200');

  useEffect(() => {
    const checkStatus = async () => {
      try {
        const providerStatus = await aiService.getModelProviderStatus();
        setStatus(providerStatus);
      } catch (error) {
        console.error('Failed to get model provider status:', error);
      } finally {
        setIsLoading(false);
      }
    };

    checkStatus();
    const interval = setInterval(checkStatus, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, [aiService]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy':
      case 'connected':
        return 'green';
      case 'unhealthy':
      case 'disconnected':
        return 'red';
      case 'unknown':
      case 'unavailable':
        return 'gray';
      default:
        return 'yellow';
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'Primary':
        return 'purple';
      case 'Secondary':
        return 'blue';
      case 'Tertiary':
        return 'cyan';
      case 'Fallback':
        return 'gray';
      default:
        return 'gray';
    }
  };

  const getModelIcon = (model: string) => {
    switch (model) {
      case 'medgemma':
        return FaFlask;
      case 'openai':
        return FaRobot;
      case 'anthropic':
        return FaBrain;
      case 'websocket':
        return FaWifi;
      default:
        return FaRobot;
    }
  };

  if (isLoading) {
    return (
      <Box p={3} bg={bgColor} borderRadius="md" border="1px solid" borderColor={borderColor}>
        <Text fontSize="sm" color={textColor}>Loading model status...</Text>
      </Box>
    );
  }

  if (!status) {
    return null;
  }

  return (
    <Box p={3} bg={bgColor} borderRadius="md" border="1px solid" borderColor={borderColor}>
      <VStack spacing={2} align="stretch">
        {/* Header */}
        <HStack justify="space-between" cursor="pointer" onClick={() => setIsExpanded(!isExpanded)}>
          <HStack spacing={2}>
            <Icon as={FaCrown} color="purple.500" boxSize={4} />
            <Text fontSize="sm" fontWeight="bold" color={textColor}>
              AI Model Providers
            </Text>
          </HStack>
          <HStack spacing={2}>
            <Badge colorScheme="purple" variant="solid" fontSize="xs">
              Multi-Model
            </Badge>
            <Icon as={isExpanded ? FaChevronUp : FaChevronDown} color={textColor} boxSize={3} />
          </HStack>
        </HStack>

        {/* Collapsible Content */}
        <Collapse in={isExpanded}>
          <VStack spacing={2} align="stretch" pt={2}>
            {Object.entries(status).map(([model, modelStatus]) => (
              <HStack key={model} justify="space-between" p={2} bg="gray.50" borderRadius="sm">
                <HStack spacing={2}>
                  <Icon 
                    as={getModelIcon(model)} 
                    color={modelStatus.available ? 'green.500' : 'gray.400'} 
                    boxSize={4} 
                  />
                  <VStack spacing={0} align="start">
                    <Text fontSize="xs" fontWeight="medium" color={textColor} textTransform="capitalize">
                      {model}
                    </Text>
                    <Text fontSize="xs" color="gray.500">
                      {modelStatus.status}
                    </Text>
                  </VStack>
                </HStack>
                <HStack spacing={1}>
                  <Badge 
                    colorScheme={getPriorityColor(modelStatus.priority)} 
                    variant="solid" 
                    fontSize="xs"
                  >
                    {modelStatus.priority}
                  </Badge>
                  <Badge 
                    colorScheme={getStatusColor(modelStatus.status)} 
                    variant="outline" 
                    fontSize="xs"
                  >
                    {modelStatus.available ? 'Online' : 'Offline'}
                  </Badge>
                </HStack>
              </HStack>
            ))}
          </VStack>
        </Collapse>
      </VStack>
    </Box>
  );
};

export default ModelProviderStatus; 
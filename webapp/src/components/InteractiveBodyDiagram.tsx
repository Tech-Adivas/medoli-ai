import React from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Icon,
  Flex,
  Card,
  CardBody,
  CardHeader,
  Heading,
  useColorModeValue,
  Tooltip,
  Badge,
} from '@chakra-ui/react';
import { motion } from 'framer-motion';
import { 
  FaEye, 
  FaHeart,
  FaBrain,
  FaLungs,
  FaBone,
  FaHandPaper,
  FaRunning,
  FaUser,
  FaUserMd,
  FaStethoscope,
  FaCheck,
} from 'react-icons/fa';

interface BodyPart {
  id: string;
  name: string;
  category: 'head' | 'torso' | 'arms' | 'legs';
  icon: any;
  color: string;
  description: string;
  commonSymptoms: string[];
}

interface InteractiveBodyDiagramProps {
  selectedParts?: string[];
  onPartSelect?: (partId: string) => void;
  onPartDeselect?: (partId: string) => void;
  showLabels?: boolean;
  size?: 'sm' | 'md' | 'lg';
  interactive?: boolean;
  showSymptoms?: boolean;
}

const MotionBox = motion(Box);

// Enhanced body parts with more details
const bodyParts: BodyPart[] = [
  // Head
  { 
    id: 'head', 
    name: 'Head', 
    category: 'head', 
    icon: FaBrain, 
    color: 'purple',
    description: 'Brain, skull, and facial structures',
    commonSymptoms: ['Headache', 'Dizziness', 'Memory issues', 'Confusion']
  },
  { 
    id: 'eyes', 
    name: 'Eyes', 
    category: 'head', 
    icon: FaEye, 
    color: 'blue',
    description: 'Vision and eye health',
    commonSymptoms: ['Blurred vision', 'Eye pain', 'Redness', 'Dry eyes']
  },
  { 
    id: 'neck', 
    name: 'Neck', 
    category: 'head', 
    icon: FaUser, 
    color: 'cyan',
    description: 'Cervical spine and throat',
    commonSymptoms: ['Neck pain', 'Stiffness', 'Swallowing difficulty', 'Hoarseness']
  },
  
  // Torso
  { 
    id: 'chest', 
    name: 'Chest', 
    category: 'torso', 
    icon: FaLungs, 
    color: 'green',
    description: 'Lungs and respiratory system',
    commonSymptoms: ['Chest pain', 'Shortness of breath', 'Cough', 'Wheezing']
  },
  { 
    id: 'heart', 
    name: 'Heart', 
    category: 'torso', 
    icon: FaHeart, 
    color: 'red',
    description: 'Cardiovascular system',
    commonSymptoms: ['Chest pain', 'Palpitations', 'Irregular heartbeat', 'Fatigue']
  },
  { 
    id: 'stomach', 
    name: 'Stomach', 
    category: 'torso', 
    icon: FaUserMd, 
    color: 'orange',
    description: 'Digestive system and abdomen',
    commonSymptoms: ['Abdominal pain', 'Nausea', 'Bloating', 'Indigestion']
  },
  { 
    id: 'back', 
    name: 'Back', 
    category: 'torso', 
    icon: FaBone, 
    color: 'brown',
    description: 'Spine and back muscles',
    commonSymptoms: ['Back pain', 'Stiffness', 'Muscle spasms', 'Numbness']
  },
  
  // Arms
  { 
    id: 'left_arm', 
    name: 'Left Arm', 
    category: 'arms', 
    icon: FaHandPaper, 
    color: 'teal',
    description: 'Left upper extremity',
    commonSymptoms: ['Arm pain', 'Weakness', 'Numbness', 'Tingling']
  },
  { 
    id: 'right_arm', 
    name: 'Right Arm', 
    category: 'arms', 
    icon: FaHandPaper, 
    color: 'teal',
    description: 'Right upper extremity',
    commonSymptoms: ['Arm pain', 'Weakness', 'Numbness', 'Tingling']
  },
  
  // Legs
  { 
    id: 'left_leg', 
    name: 'Left Leg', 
    category: 'legs', 
    icon: FaRunning, 
    color: 'pink',
    description: 'Left lower extremity',
    commonSymptoms: ['Leg pain', 'Swelling', 'Weakness', 'Cramps']
  },
  { 
    id: 'right_leg', 
    name: 'Right Leg', 
    category: 'legs', 
    icon: FaRunning, 
    color: 'pink',
    description: 'Right lower extremity',
    commonSymptoms: ['Leg pain', 'Swelling', 'Weakness', 'Cramps']
  },
];

const InteractiveBodyDiagram: React.FC<InteractiveBodyDiagramProps> = ({
  selectedParts = [],
  onPartSelect,
  onPartDeselect,
  showLabels = true,
  size = 'md',
  interactive = true,
  showSymptoms = false,
}) => {
  // Color scheme
  const cardBg = useColorModeValue('white', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'white');
  const borderColor = useColorModeValue('gray.200', 'gray.600');
  const selectedBg = useColorModeValue('blue.50', 'blue.900');
  const selectedBorder = useColorModeValue('blue.300', 'blue.600');

  const getPartSize = () => {
    switch (size) {
      case 'sm': return { w: '80px', h: '80px', iconSize: 6 };
      case 'lg': return { w: '120px', h: '120px', iconSize: 10 };
      default: return { w: '100px', h: '100px', iconSize: 8 };
    }
  };

  const partSize = getPartSize();

  const handlePartClick = (partId: string) => {
    if (!interactive) return;
    
    if (selectedParts.includes(partId)) {
      onPartDeselect?.(partId);
    } else {
      onPartSelect?.(partId);
    }
  };

  const groupedParts = bodyParts.reduce((acc, part) => {
    if (!acc[part.category]) {
      acc[part.category] = [];
    }
    acc[part.category].push(part);
    return acc;
  }, {} as Record<string, BodyPart[]>);

  const categoryLabels = {
    head: '🧠 Head & Neck',
    torso: '🫁 Torso',
    arms: '🤲 Arms',
    legs: '🦵 Legs'
  };

  const renderBodyPart = (part: BodyPart) => {
    const isSelected = selectedParts.includes(part.id);
    
    return (
      <Tooltip
        key={part.id}
        label={
          <Box>
            <Text fontWeight="bold">{part.name}</Text>
            <Text fontSize="sm">{part.description}</Text>
            {showSymptoms && (
              <Box mt={2}>
                <Text fontSize="xs" fontWeight="bold">Common symptoms:</Text>
                <Text fontSize="xs">{part.commonSymptoms.slice(0, 2).join(', ')}</Text>
              </Box>
            )}
          </Box>
        }
        placement="top"
        hasArrow
        bg={useColorModeValue('gray.800', 'gray.200')}
        color={useColorModeValue('white', 'gray.800')}
      >
        <MotionBox
          w={partSize.w}
          h={partSize.h}
          display="flex"
          flexDirection="column"
          alignItems="center"
          justifyContent="center"
          borderRadius="lg"
          border="2px solid"
          borderColor={isSelected ? selectedBorder : 'gray.300'}
          bg={isSelected ? selectedBg : 'transparent'}
          color={textColor}
          position="relative"
          cursor={interactive ? 'pointer' : 'default'}
          onClick={() => handlePartClick(part.id)}
          whileHover={interactive ? { 
            scale: 1.05, 
            boxShadow: '0 4px 12px rgba(0,0,0,0.15)' 
          } : {}}
          whileTap={interactive ? { scale: 0.95 } : {}}
          transition={{ duration: 0.2 }}
          _hover={interactive ? {
            borderColor: isSelected ? selectedBorder : `${part.color}.400`,
            boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
          } : {}}
        >
          <Icon 
            as={part.icon} 
            boxSize={partSize.iconSize} 
            color={`${part.color}.400`}
            mb={2}
          />
          
          {showLabels && (
            <Text fontSize="xs" fontWeight="medium" textAlign="center" lineHeight="tight">
              {part.name}
            </Text>
          )}

          {isSelected && (
            <Box
              position="absolute"
              top={-1}
              right={-1}
              bg="blue.500"
              color="white"
              borderRadius="full"
              w={6}
              h={6}
              display="flex"
              alignItems="center"
              justifyContent="center"
              fontSize="xs"
            >
              <Icon as={FaCheck} boxSize={3} />
            </Box>
          )}

          {isSelected && showSymptoms && (
            <Badge
              position="absolute"
              bottom={-2}
              left="50%"
              transform="translateX(-50%)"
              colorScheme="blue"
              fontSize="xs"
              borderRadius="full"
              px={2}
            >
              {part.commonSymptoms.length} symptoms
            </Badge>
          )}
        </MotionBox>
      </Tooltip>
    );
  };

  return (
    <Card bg={cardBg} borderRadius="xl" boxShadow="lg" border="1px solid" borderColor={borderColor}>
      <CardHeader pb={2}>
        <HStack justify="space-between" align="center">
          <Heading size="md" color={textColor} display="flex" alignItems="center">
            <Icon as={FaStethoscope} mr={2} color="blue.500" />
            Interactive Body Diagram
          </Heading>
          {interactive && (
            <Badge colorScheme="blue" variant="subtle">
              {selectedParts.length} selected
            </Badge>
          )}
        </HStack>
      </CardHeader>
      
      <CardBody pt={2}>
        <VStack spacing={6}>
          {Object.entries(groupedParts).map(([category, parts]) => (
            <Box key={category} w="full">
              <HStack justify="space-between" mb={3}>
                <Text fontSize="sm" fontWeight="bold" color={textColor} textAlign="center">
                  {categoryLabels[category as keyof typeof categoryLabels]}
                </Text>
                {interactive && (
                  <Badge colorScheme="gray" variant="outline" fontSize="xs">
                    {parts.filter(part => selectedParts.includes(part.id)).length}/{parts.length}
                  </Badge>
                )}
              </HStack>
              
              <Flex justify="center" flexWrap="wrap" gap={3}>
                {parts.map(renderBodyPart)}
              </Flex>
            </Box>
          ))}
        </VStack>

        {interactive && selectedParts.length > 0 && (
          <Box mt={6} p={4} bg={useColorModeValue('blue.50', 'blue.900')} borderRadius="lg">
            <Text fontSize="sm" fontWeight="bold" color={textColor} mb={2}>
              Selected Areas:
            </Text>
            <Flex flexWrap="wrap" gap={2}>
              {selectedParts.map(partId => {
                const part = bodyParts.find(p => p.id === partId);
                return (
                  <Badge
                    key={partId}
                    colorScheme="blue"
                    variant="solid"
                    fontSize="xs"
                    cursor="pointer"
                    onClick={() => onPartDeselect?.(partId)}
                    _hover={{ opacity: 0.8 }}
                  >
                    {part?.name}
                  </Badge>
                );
              })}
            </Flex>
          </Box>
        )}
      </CardBody>
    </Card>
  );
};

export default InteractiveBodyDiagram; 
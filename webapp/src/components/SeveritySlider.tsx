import React, { useState } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Slider,
  SliderTrack,
  SliderFilledTrack,
  SliderThumb,
  SliderMark,
  Badge,
  Icon,
  useColorModeValue,
  Tooltip,
  SimpleGrid,
  Card,
  CardBody,
  Flex,
} from '@chakra-ui/react';
import { motion } from 'framer-motion';
import {
  FaSmile,
  FaMeh,
  FaFrown,
  FaSadTear,
  FaSkull,
  FaThermometerEmpty,
  FaThermometerHalf,
  FaThermometerFull,
  FaExclamationTriangle,
} from 'react-icons/fa';

interface SeveritySliderProps {
  label: string;
  value: number;
  onChange: (value: number) => void;
  min?: number;
  max?: number;
  step?: number;
  showEmojis?: boolean;
  showDescription?: boolean;
  colorScheme?: string;
  size?: 'sm' | 'md' | 'lg';
}

interface SeverityLevel {
  value: number;
  label: string;
  description: string;
  color: string;
  icon: React.ComponentType;
  bgColor: string;
}

const MotionBox = motion(Box);

const severityLevels: SeverityLevel[] = [
  {
    value: 0,
    label: 'No Pain',
    description: 'No discomfort or symptoms',
    color: 'green.500',
    icon: FaSmile,
    bgColor: 'green.50'
  },
  {
    value: 1,
    label: 'Minimal',
    description: 'Very mild, barely noticeable',
    color: 'green.400',
    icon: FaSmile,
    bgColor: 'green.50'
  },
  {
    value: 2,
    label: 'Mild',
    description: 'Noticeable but not bothersome',
    color: 'yellow.400',
    icon: FaSmile,
    bgColor: 'yellow.50'
  },
  {
    value: 3,
    label: 'Moderate',
    description: 'Somewhat bothersome',
    color: 'yellow.500',
    icon: FaMeh,
    bgColor: 'yellow.50'
  },
  {
    value: 4,
    label: 'Moderate+',
    description: 'Moderately bothersome',
    color: 'orange.400',
    icon: FaMeh,
    bgColor: 'orange.50'
  },
  {
    value: 5,
    label: 'Distressing',
    description: 'Interferes with normal activities',
    color: 'orange.500',
    icon: FaFrown,
    bgColor: 'orange.50'
  },
  {
    value: 6,
    label: 'Distressing+',
    description: 'Significantly interferes with activities',
    color: 'red.400',
    icon: FaFrown,
    bgColor: 'red.50'
  },
  {
    value: 7,
    label: 'Severe',
    description: 'Difficult to ignore, limits activities',
    color: 'red.500',
    icon: FaSadTear,
    bgColor: 'red.50'
  },
  {
    value: 8,
    label: 'Severe+',
    description: 'Severely limits activities',
    color: 'red.600',
    icon: FaSadTear,
    bgColor: 'red.100'
  },
  {
    value: 9,
    label: 'Unbearable',
    description: 'Unable to perform normal activities',
    color: 'red.700',
    icon: FaSkull,
    bgColor: 'red.100'
  },
  {
    value: 10,
    label: 'Worst Possible',
    description: 'Worst pain imaginable',
    color: 'red.800',
    icon: FaSkull,
    bgColor: 'red.200'
  }
];

const SeveritySlider: React.FC<SeveritySliderProps> = ({
  label,
  value,
  onChange,
  min = 0,
  max = 10,
  step = 1,
  showEmojis = true,
  showDescription = true,
  colorScheme = 'red',
  size = 'md'
}) => {
  const [isHovered, setIsHovered] = useState(false);
  
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedColor = useColorModeValue('gray.600', 'gray.400');
  const cardBg = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.600');
  
  const currentLevel = severityLevels.find(level => level.value === value) || severityLevels[0];
  
  const sliderSize = size === 'sm' ? 'sm' : size === 'lg' ? 'lg' : 'md';
  const thumbSize = size === 'sm' ? 4 : size === 'lg' ? 6 : 5;
  
  return (
    <VStack spacing={4} align="stretch">
      <Box>
        <Text fontSize="md" fontWeight="bold" color={textColor} mb={2}>
          {label}
        </Text>
        
        <Card
          bg={cardBg}
          border="1px solid"
          borderColor={borderColor}
          borderRadius="xl"
          p={4}
          transition="all 0.2s"
          _hover={{ borderColor: currentLevel.color }}
          onMouseEnter={() => setIsHovered(true)}
          onMouseLeave={() => setIsHovered(false)}
        >
          <CardBody p={0}>
            <VStack spacing={4}>
              {/* Current Level Display */}
              <MotionBox
                initial={{ scale: 0.9 }}
                animate={{ scale: isHovered ? 1.05 : 1 }}
                transition={{ duration: 0.2 }}
              >
                <Card
                  bg={useColorModeValue(currentLevel.bgColor, 'gray.700')}
                  border="2px solid"
                  borderColor={currentLevel.color}
                  borderRadius="xl"
                  p={3}
                >
                  <CardBody p={0}>
                    <HStack spacing={3} justify="center">
                      {showEmojis && (
                        <Icon
                          as={currentLevel.icon}
                          color={currentLevel.color}
                          boxSize={6}
                        />
                      )}
                      <VStack spacing={0} align="center">
                        <Text
                          fontSize="lg"
                          fontWeight="bold"
                          color={currentLevel.color}
                        >
                          {value}/10
                        </Text>
                        <Text
                          fontSize="sm"
                          fontWeight="semibold"
                          color={textColor}
                        >
                          {currentLevel.label}
                        </Text>
                        {showDescription && (
                          <Text
                            fontSize="xs"
                            color={mutedColor}
                            textAlign="center"
                          >
                            {currentLevel.description}
                          </Text>
                        )}
                      </VStack>
                    </HStack>
                  </CardBody>
                </Card>
              </MotionBox>
              
              {/* Slider */}
              <Box width="100%" px={2}>
                <Slider
                  value={value}
                  onChange={onChange}
                  min={min}
                  max={max}
                  step={step}
                  size={sliderSize}
                  colorScheme={colorScheme}
                >
                  <SliderTrack bg="gray.200" height="8px" borderRadius="full">
                    <SliderFilledTrack bg={currentLevel.color} />
                  </SliderTrack>
                  
                  {/* Slider marks */}
                  {[0, 2, 4, 6, 8, 10].map(mark => (
                    <SliderMark
                      key={mark}
                      value={mark}
                      mt={3}
                      ml={-1}
                      fontSize="xs"
                      color={mutedColor}
                      fontWeight="medium"
                    >
                      {mark}
                    </SliderMark>
                  ))}
                  
                  <Tooltip
                    hasArrow
                    bg={currentLevel.color}
                    color="white"
                    placement="top"
                    label={`${value} - ${currentLevel.label}`}
                  >
                    <SliderThumb
                      boxSize={thumbSize}
                      bg={currentLevel.color}
                      border="3px solid white"
                      boxShadow="0 0 0 1px rgba(0,0,0,0.1)"
                      _focus={{ boxShadow: `0 0 0 3px ${currentLevel.color}40` }}
                    >
                      {showEmojis && (
                        <Icon
                          as={currentLevel.icon}
                          color="white"
                          boxSize={3}
                        />
                      )}
                    </SliderThumb>
                  </Tooltip>
                </Slider>
              </Box>
              
              {/* Quick Select Buttons */}
              <SimpleGrid columns={5} spacing={2} width="100%">
                {[
                  { value: 0, label: 'None', color: 'green' },
                  { value: 2, label: 'Mild', color: 'yellow' },
                  { value: 5, label: 'Moderate', color: 'orange' },
                  { value: 8, label: 'Severe', color: 'red' },
                  { value: 10, label: 'Worst', color: 'red' }
                ].map(quick => (
                  <Badge
                    key={quick.value}
                    colorScheme={quick.color}
                    variant={value === quick.value ? 'solid' : 'outline'}
                    cursor="pointer"
                    onClick={() => onChange(quick.value)}
                    py={1}
                    px={2}
                    borderRadius="md"
                    fontSize="xs"
                    textAlign="center"
                    _hover={{ opacity: 0.8 }}
                    transition="all 0.2s"
                  >
                    {quick.label}
                  </Badge>
                ))}
              </SimpleGrid>
            </VStack>
          </CardBody>
        </Card>
      </Box>
    </VStack>
  );
};

export default SeveritySlider; 
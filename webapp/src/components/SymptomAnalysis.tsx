import React, { useState } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Heading,
  Button,
  Input,
  Progress,
  useColorModeValue,
  IconButton,
  Flex,
  Collapse,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
} from '@chakra-ui/react';
import { FaHeartbeat, FaChevronRight, FaCheckCircle, FaRobot } from 'react-icons/fa';

const steps = [
  {
    label: 'Describe Your Symptoms',
    placeholder: 'e.g. headache, fever, cough',
  },
  {
    label: 'Duration',
    placeholder: 'e.g. 2 days',
  },
  {
    label: 'Severity',
    placeholder: 'e.g. mild, moderate, severe',
  },
];

const SymptomAnalysis: React.FC = () => {
  const [activeStep, setActiveStep] = useState(0);
  const [inputs, setInputs] = useState<string[]>(Array(steps.length).fill(''));
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<string | null>(null);
  const glassBg = useColorModeValue('rgba(255,255,255,0.85)', 'rgba(26,32,44,0.85)');
  const border = useColorModeValue('1px solid #e2e8f0', '1px solid #2d3748');

  const handleNext = () => {
    if (activeStep < steps.length - 1) {
      setActiveStep(activeStep + 1);
    } else {
      setLoading(true);
      setTimeout(() => {
        setResult('AI suggests you may have a mild viral infection. Please rest, hydrate, and consult a doctor if symptoms persist.');
        setLoading(false);
      }, 1800);
    }
  };

  const handleInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newInputs = [...inputs];
    newInputs[activeStep] = e.target.value;
    setInputs(newInputs);
  };

  const handleRestart = () => {
    setActiveStep(0);
    setInputs(Array(steps.length).fill(''));
    setResult(null);
  };

  return (
    <Box
      maxW="md"
      mx="auto"
      mt={[4, 8]}
      p={[4, 8]}
      borderRadius="2xl"
      boxShadow="2xl"
      bg={glassBg}
      border={border}
      style={{ backdropFilter: 'blur(8px)' }}
    >
      <VStack spacing={6} align="stretch">
        <HStack spacing={3} justify="center">
          <Box bg="health.500" borderRadius="full" p={3} display="flex" alignItems="center" justifyContent="center" boxShadow="lg">
            <FaHeartbeat color="white" size={28} />
          </Box>
          <Heading size="lg" color="gray.800">Symptom Analysis</Heading>
        </HStack>
        <Progress value={((activeStep + (result ? 1 : 0)) / (steps.length + 1)) * 100} colorScheme="health" borderRadius="xl" size="sm" />
        {!result ? (
          <VStack spacing={6} align="stretch">
            <Text fontWeight="bold" fontSize="lg">{steps[activeStep].label}</Text>
            <Input
              placeholder={steps[activeStep].placeholder}
              value={inputs[activeStep]}
              onChange={handleInput}
              size="lg"
              borderRadius="xl"
              bg={useColorModeValue('gray.50', 'gray.700')}
              borderColor={useColorModeValue('health.200', 'health.700')}
              isDisabled={loading}
            />
            <Button
              rightIcon={<FaChevronRight />}
              colorScheme="health"
              size="lg"
              borderRadius="xl"
              fontWeight="bold"
              isLoading={loading}
              onClick={handleNext}
              isDisabled={!inputs[activeStep]}
            >
              {activeStep < steps.length - 1 ? 'Next' : 'Analyze'}
            </Button>
          </VStack>
        ) : (
          <Collapse in={!!result} animateOpacity>
            <Alert
              status="success"
              variant="left-accent"
              borderRadius="xl"
              boxShadow="md"
              alignItems="flex-start"
              bgGradient="linear(to-br, health.100, health.50)"
              color="gray.800"
              py={6}
              px={4}
            >
              <AlertIcon as={FaRobot} color="health.500" boxSize={7} mr={4} />
              <Box>
                <AlertTitle fontSize="xl" mb={2} display="flex" alignItems="center">
                  <FaCheckCircle color="#22c55e" style={{ marginRight: 8 }} />
                  AI Analysis Complete
                </AlertTitle>
                <AlertDescription fontSize="md">{result}</AlertDescription>
                <Button mt={6} colorScheme="health" borderRadius="xl" onClick={handleRestart}>
                  Start Over
                </Button>
              </Box>
            </Alert>
          </Collapse>
        )}
      </VStack>
    </Box>
  );
};

export default SymptomAnalysis; 
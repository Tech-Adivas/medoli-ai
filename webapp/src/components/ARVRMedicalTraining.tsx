import React, { useState } from 'react';
import {
  Box, VStack, HStack, Text, Button, Card, CardBody, Heading, Input, Select, Spinner, Badge, useToast, Divider, SimpleGrid, Flex, Image, Progress
} from '@chakra-ui/react';
import { FaVrCardboard, FaUserMd, FaBrain, FaCheckCircle, FaExclamationTriangle, FaPlay, FaPause, FaStop, FaEye, FaHandPaper, FaHeart, FaHospital } from 'react-icons/fa';

interface TrainingSession {
  session_id: string;
  training_type: string;
  difficulty: string;
  progress: number;
  duration: number;
  status: string;
}

interface SurgeryPlan {
  plan_id: string;
  procedure: string;
  complexity: string;
  estimated_duration: number;
  risk_level: string;
}

export const ARVRMedicalTraining: React.FC = () => {
  const [activeSession, setActiveSession] = useState<TrainingSession | null>(null);
  const [selectedTraining, setSelectedTraining] = useState('');
  const [difficulty, setDifficulty] = useState('beginner');
  const [surgeryPlans, setSurgeryPlans] = useState<SurgeryPlan[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isVRActive, setIsVRActive] = useState(false);
  const toast = useToast();

  const trainingModules = [
    {
      id: 'cardiac-surgery',
      name: 'Cardiac Surgery Simulation',
      description: 'Advanced heart surgery procedures in VR',
      difficulty: 'expert',
      duration: 120,
      icon: FaHeart,
      color: 'red'
    },
    {
      id: 'neuro-surgery',
      name: 'Neurosurgery Training',
      description: 'Brain and spine surgery procedures',
      difficulty: 'expert',
      duration: 180,
      icon: FaBrain,
      color: 'purple'
    },
    {
      id: 'laparoscopic',
      name: 'Laparoscopic Surgery',
      description: 'Minimally invasive surgery training',
      difficulty: 'intermediate',
      duration: 90,
      icon: FaEye,
      color: 'blue'
    },
    {
      id: 'emergency-response',
      name: 'Emergency Response',
      description: 'High-pressure emergency scenarios',
      difficulty: 'intermediate',
      duration: 60,
      icon: FaHospital,
      color: 'orange'
    }
  ];

  const startTrainingSession = async () => {
    if (!selectedTraining) {
      toast({
        title: 'Error',
        description: 'Please select a training module',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const newSession: TrainingSession = {
        session_id: `session_${Date.now()}`,
        training_type: selectedTraining,
        difficulty,
        progress: 0,
        duration: 0,
        status: 'active'
      };
      
      setActiveSession(newSession);
      setIsVRActive(true);
      
      toast({
        title: 'Training Started',
        description: 'VR session initialized successfully',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to start training session',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const stopTrainingSession = () => {
    setActiveSession(null);
    setIsVRActive(false);
    toast({
      title: 'Training Stopped',
      description: 'VR session ended',
      status: 'info',
      duration: 3000,
      isClosable: true,
    });
  };

  const createSurgeryPlan = async () => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const newPlan: SurgeryPlan = {
        plan_id: `plan_${Date.now()}`,
        procedure: 'Cardiac Bypass Surgery',
        complexity: 'high',
        estimated_duration: 240,
        risk_level: 'moderate'
      };
      
      setSurgeryPlans([...surgeryPlans, newPlan]);
      
      toast({
        title: 'Surgery Plan Created',
        description: '3D surgical plan generated successfully',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to create surgery plan',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Box p={6} bg="gray.50" minH="100vh">
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <Card>
          <CardBody>
            <HStack spacing={4} align="center">
              <Box p={3} bg="purple.100" borderRadius="full">
                <FaVrCardboard size={24} color="#805AD5" />
              </Box>
              <VStack align="start" spacing={1}>
                <Heading size="lg" color="purple.600">AR/VR Medical Training</Heading>
                <Text color="gray.600">Immersive 3D training and surgical planning</Text>
              </VStack>
            </HStack>
          </CardBody>
        </Card>

        <SimpleGrid columns={{ base: 1, lg: 2 }} spacing={6}>
          {/* VR Training Section */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <Heading size="md" color="purple.600">VR Training Modules</Heading>
                  <Badge colorScheme="purple" variant="subtle">VR Ready</Badge>
                </HStack>

                {activeSession ? (
                  <VStack spacing={4} align="stretch">
                    <Card bg="purple.50" border="2px solid" borderColor="purple.200">
                      <CardBody>
                        <VStack spacing={3} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold">Active Session</Text>
                            <Badge colorScheme="green">Live</Badge>
                          </HStack>
                          <Text>Module: {activeSession.training_type}</Text>
                          <Text>Difficulty: {activeSession.difficulty}</Text>
                          <Progress value={activeSession.progress} colorScheme="purple" />
                          <Text fontSize="sm">Progress: {activeSession.progress}%</Text>
                          
                          <HStack spacing={2}>
                            <Button size="sm" colorScheme="blue" leftIcon={<FaPlay />}>
                              Resume
                            </Button>
                            <Button size="sm" colorScheme="orange" leftIcon={<FaPause />}>
                              Pause
                            </Button>
                            <Button size="sm" colorScheme="red" leftIcon={<FaStop />} onClick={stopTrainingSession}>
                              Stop
                            </Button>
                          </HStack>
                        </VStack>
                      </CardBody>
                    </Card>
                  </VStack>
                ) : (
                  <VStack spacing={4} align="stretch">
                    <Select 
                      placeholder="Select training module"
                      value={selectedTraining}
                      onChange={(e) => setSelectedTraining(e.target.value)}
                    >
                      {trainingModules.map(module => (
                        <option key={module.id} value={module.id}>
                          {module.name} ({module.difficulty})
                        </option>
                      ))}
                    </Select>

                    <Select 
                      placeholder="Select difficulty"
                      value={difficulty}
                      onChange={(e) => setDifficulty(e.target.value)}
                    >
                      <option value="beginner">Beginner</option>
                      <option value="intermediate">Intermediate</option>
                      <option value="expert">Expert</option>
                    </Select>

                    <Button 
                      colorScheme="purple" 
                      size="lg"
                      onClick={startTrainingSession}
                      isLoading={isLoading}
                      leftIcon={<FaVrCardboard />}
                    >
                      Start VR Training
                    </Button>
                  </VStack>
                )}
              </VStack>
            </CardBody>
          </Card>

          {/* Training Modules Grid */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <Heading size="md" color="purple.600">Available Modules</Heading>
                
                <SimpleGrid columns={2} spacing={3}>
                  {trainingModules.map(module => (
                    <Card key={module.id} bg={`${module.color}.50`} border="1px solid" borderColor={`${module.color}.200`}>
                      <CardBody p={3}>
                        <VStack spacing={2} align="center">
                          <Box p={2} bg={`${module.color}.100`} borderRadius="full">
                            <module.icon size={20} color={`var(--chakra-colors-${module.color}-500)`} />
                          </Box>
                          <Text fontSize="sm" fontWeight="bold" textAlign="center">
                            {module.name}
                          </Text>
                          <Badge colorScheme={module.color} size="sm">
                            {module.difficulty}
                          </Badge>
                          <Text fontSize="xs" textAlign="center" color="gray.600">
                            {module.duration} min
                          </Text>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </SimpleGrid>
              </VStack>
            </CardBody>
          </Card>
        </SimpleGrid>

        {/* Surgery Planning Section */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <HStack justify="space-between">
                <Heading size="md" color="purple.600">3D Surgery Planning</Heading>
                <Button 
                  colorScheme="blue" 
                  size="sm"
                  onClick={createSurgeryPlan}
                  isLoading={isLoading}
                  leftIcon={<FaUserMd />}
                >
                  Create Plan
                </Button>
              </HStack>

              {surgeryPlans.length > 0 ? (
                <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} spacing={4}>
                  {surgeryPlans.map(plan => (
                    <Card key={plan.plan_id} bg="blue.50" border="1px solid" borderColor="blue.200">
                      <CardBody>
                        <VStack spacing={3} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold">{plan.procedure}</Text>
                            <Badge colorScheme="blue">{plan.complexity}</Badge>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Duration:</Text>
                            <Text fontSize="sm" fontWeight="bold">{plan.estimated_duration} min</Text>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Risk Level:</Text>
                            <Badge 
                              colorScheme={plan.risk_level === 'high' ? 'red' : plan.risk_level === 'moderate' ? 'orange' : 'green'}
                              size="sm"
                            >
                              {plan.risk_level}
                            </Badge>
                          </HStack>
                          
                          <Button size="sm" colorScheme="blue" variant="outline" leftIcon={<FaEye />}>
                            View 3D Model
                          </Button>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </SimpleGrid>
              ) : (
                <Box textAlign="center" py={8}>
                  <FaUserMd size={48} color="#CBD5E0" />
                  <Text color="gray.500" mt={2}>No surgery plans created yet</Text>
                  <Text fontSize="sm" color="gray.400">Create your first 3D surgical plan</Text>
                </Box>
              )}
            </VStack>
          </CardBody>
        </Card>

        {/* AR Surgical Guidance */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <Heading size="md" color="purple.600">AR Surgical Guidance</Heading>
              
              <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                <Card bg="green.50" border="1px solid" borderColor="green.200">
                  <CardBody>
                    <VStack spacing={3} align="center">
                      <Box p={3} bg="green.100" borderRadius="full">
                        <FaEye size={24} color="#38A169" />
                      </Box>
                      <Text fontWeight="bold" textAlign="center">Real-time AR Overlay</Text>
                      <Text fontSize="sm" textAlign="center" color="gray.600">
                        Surgical guidance with AR visualization
                      </Text>
                      <Button size="sm" colorScheme="green" variant="outline">
                        Activate AR
                      </Button>
                    </VStack>
                  </CardBody>
                </Card>

                <Card bg="orange.50" border="1px solid" borderColor="orange.200">
                  <CardBody>
                    <VStack spacing={3} align="center">
                      <Box p={3} bg="orange.100" borderRadius="full">
                        <FaHandPaper size={24} color="#DD6B20" />
                      </Box>
                      <Text fontWeight="bold" textAlign="center">Gesture Control</Text>
                      <Text fontSize="sm" textAlign="center" color="gray.600">
                        Hands-free surgical navigation
                      </Text>
                      <Button size="sm" colorScheme="orange" variant="outline">
                        Enable Gestures
                      </Button>
                    </VStack>
                  </CardBody>
                </Card>
              </SimpleGrid>
            </VStack>
          </CardBody>
        </Card>
      </VStack>
    </Box>
  );
};

export default ARVRMedicalTraining; 
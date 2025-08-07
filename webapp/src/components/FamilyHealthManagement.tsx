import React, { useState } from 'react';
import {
  Box, VStack, HStack, Text, Button, Card, CardBody, Heading, Input, Select, Spinner, Badge, useToast, Divider, SimpleGrid, Flex, Avatar, AvatarGroup, Progress
} from '@chakra-ui/react';
import { FaUsers, FaDna, FaHeartbeat, FaUserPlus, FaChartLine, FaCheckCircle, FaExclamationTriangle, FaUserFriends, FaBaby, FaUserMd } from 'react-icons/fa';

interface FamilyMember {
  member_id: string;
  name: string;
  relationship: string;
  age: number;
  gender: string;
  health_status: string;
  genetic_risks: string[];
  conditions: string[];
}

interface FamilyTree {
  family_id: string;
  family_name: string;
  members: FamilyMember[];
  genetic_counseling: boolean;
  risk_assessment: string;
}

interface CarePlan {
  plan_id: string;
  family_id: string;
  coordinator: string;
  members_involved: string[];
  goals: string[];
  status: string;
  created_at: string;
}

export const FamilyHealthManagement: React.FC = () => {
  const [familyTrees, setFamilyTrees] = useState<FamilyTree[]>([]);
  const [carePlans, setCarePlans] = useState<CarePlan[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [newMember, setNewMember] = useState({
    name: '',
    relationship: '',
    age: '',
    gender: '',
    health_status: '',
    genetic_risks: '',
    conditions: ''
  });
  const [selectedFamily, setSelectedFamily] = useState<string>('');
  const toast = useToast();

  const createFamilyTree = async () => {
    if (!newMember.name || !newMember.relationship) {
      toast({
        title: 'Error',
        description: 'Please fill in required member information',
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
      
      const member: FamilyMember = {
        member_id: `member_${Date.now()}`,
        name: newMember.name,
        relationship: newMember.relationship,
        age: parseInt(newMember.age) || 0,
        gender: newMember.gender,
        health_status: newMember.health_status,
        genetic_risks: newMember.genetic_risks.split(',').map(s => s.trim()).filter(s => s),
        conditions: newMember.conditions.split(',').map(s => s.trim()).filter(s => s)
      };
      
      const familyTree: FamilyTree = {
        family_id: `family_${Date.now()}`,
        family_name: `${newMember.name}'s Family`,
        members: [member],
        genetic_counseling: false,
        risk_assessment: 'pending'
      };
      
      setFamilyTrees([...familyTrees, familyTree]);
      setNewMember({
        name: '', relationship: '', age: '', gender: '', health_status: '', genetic_risks: '', conditions: ''
      });
      
      toast({
        title: 'Family Tree Created',
        description: 'Family health tree initialized successfully',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to create family tree',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const addFamilyMember = async () => {
    if (!selectedFamily || !newMember.name || !newMember.relationship) {
      toast({
        title: 'Error',
        description: 'Please select a family and fill in member information',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const member: FamilyMember = {
        member_id: `member_${Date.now()}`,
        name: newMember.name,
        relationship: newMember.relationship,
        age: parseInt(newMember.age) || 0,
        gender: newMember.gender,
        health_status: newMember.health_status,
        genetic_risks: newMember.genetic_risks.split(',').map(s => s.trim()).filter(s => s),
        conditions: newMember.conditions.split(',').map(s => s.trim()).filter(s => s)
      };
      
      setFamilyTrees(familyTrees.map(family => 
        family.family_id === selectedFamily 
          ? { ...family, members: [...family.members, member] }
          : family
      ));
      
      setNewMember({
        name: '', relationship: '', age: '', gender: '', health_status: '', genetic_risks: '', conditions: ''
      });
      
      toast({
        title: 'Member Added',
        description: 'Family member added successfully',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to add family member',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const createCarePlan = async () => {
    if (!selectedFamily) {
      toast({
        title: 'Error',
        description: 'Please select a family first',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1800));
      
      const selectedFamilyData = familyTrees.find(f => f.family_id === selectedFamily);
      const carePlan: CarePlan = {
        plan_id: `plan_${Date.now()}`,
        family_id: selectedFamily,
        coordinator: 'Dr. Smith',
        members_involved: selectedFamilyData?.members.map(m => m.name) || [],
        goals: ['Improve family health awareness', 'Coordinate preventive care', 'Manage genetic risks'],
        status: 'active',
        created_at: new Date().toISOString()
      };
      
      setCarePlans([...carePlans, carePlan]);
      
      toast({
        title: 'Care Plan Created',
        description: 'Family coordinated care plan established',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to create care plan',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const getRiskLevel = (risks: string[]) => {
    if (risks.length > 3) return 'high';
    if (risks.length > 1) return 'medium';
    return 'low';
  };

  return (
    <Box p={6} bg="gray.50" minH="100vh">
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <Card>
          <CardBody>
            <HStack spacing={4} align="center">
              <Box p={3} bg="green.100" borderRadius="full">
                <FaUsers size={24} color="#38A169" />
              </Box>
              <VStack align="start" spacing={1}>
                <Heading size="lg" color="green.600">Family Health Management</Heading>
                <Text color="gray.600">Family health trees, genetic counseling, and coordinated care</Text>
              </VStack>
            </HStack>
          </CardBody>
        </Card>

        <SimpleGrid columns={{ base: 1, lg: 2 }} spacing={6}>
          {/* Create Family Tree */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <Heading size="md" color="green.600">Create Family Tree</Heading>
                  <Badge colorScheme="green" variant="subtle">New</Badge>
                </HStack>

                <VStack spacing={3} align="stretch">
                  <Input 
                    placeholder="Family member name"
                    value={newMember.name}
                    onChange={(e) => setNewMember({...newMember, name: e.target.value})}
                  />
                  
                  <Select 
                    placeholder="Relationship"
                    value={newMember.relationship}
                    onChange={(e) => setNewMember({...newMember, relationship: e.target.value})}
                  >
                    <option value="self">Self</option>
                    <option value="spouse">Spouse</option>
                    <option value="child">Child</option>
                    <option value="parent">Parent</option>
                    <option value="sibling">Sibling</option>
                    <option value="grandparent">Grandparent</option>
                  </Select>
                  
                  <HStack spacing={3}>
                    <Input 
                      placeholder="Age"
                      type="number"
                      value={newMember.age}
                      onChange={(e) => setNewMember({...newMember, age: e.target.value})}
                    />
                    <Select 
                      placeholder="Gender"
                      value={newMember.gender}
                      onChange={(e) => setNewMember({...newMember, gender: e.target.value})}
                    >
                      <option value="male">Male</option>
                      <option value="female">Female</option>
                      <option value="other">Other</option>
                    </Select>
                  </HStack>
                  
                  <Select 
                    placeholder="Health status"
                    value={newMember.health_status}
                    onChange={(e) => setNewMember({...newMember, health_status: e.target.value})}
                  >
                    <option value="excellent">Excellent</option>
                    <option value="good">Good</option>
                    <option value="fair">Fair</option>
                    <option value="poor">Poor</option>
                  </Select>
                  
                  <Input 
                    placeholder="Genetic risks (comma-separated)"
                    value={newMember.genetic_risks}
                    onChange={(e) => setNewMember({...newMember, genetic_risks: e.target.value})}
                  />
                  
                  <Input 
                    placeholder="Medical conditions (comma-separated)"
                    value={newMember.conditions}
                    onChange={(e) => setNewMember({...newMember, conditions: e.target.value})}
                  />

                  <Button 
                    colorScheme="green" 
                    size="lg"
                    onClick={createFamilyTree}
                    isLoading={isLoading}
                    leftIcon={<FaUsers />}
                  >
                    Create Family Tree
                  </Button>
                </VStack>
              </VStack>
            </CardBody>
          </Card>

          {/* Add Family Member */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <Heading size="md" color="green.600">Add Family Member</Heading>
                  <Badge colorScheme="blue" variant="subtle">Existing</Badge>
                </HStack>

                <VStack spacing={3} align="stretch">
                  <Select 
                    placeholder="Select family"
                    value={selectedFamily}
                    onChange={(e) => setSelectedFamily(e.target.value)}
                  >
                    {familyTrees.map(family => (
                      <option key={family.family_id} value={family.family_id}>
                        {family.family_name}
                      </option>
                    ))}
                  </Select>
                  
                  <Input 
                    placeholder="Member name"
                    value={newMember.name}
                    onChange={(e) => setNewMember({...newMember, name: e.target.value})}
                  />
                  
                  <Select 
                    placeholder="Relationship"
                    value={newMember.relationship}
                    onChange={(e) => setNewMember({...newMember, relationship: e.target.value})}
                  >
                    <option value="spouse">Spouse</option>
                    <option value="child">Child</option>
                    <option value="parent">Parent</option>
                    <option value="sibling">Sibling</option>
                    <option value="grandparent">Grandparent</option>
                  </Select>
                  
                  <HStack spacing={3}>
                    <Input 
                      placeholder="Age"
                      type="number"
                      value={newMember.age}
                      onChange={(e) => setNewMember({...newMember, age: e.target.value})}
                    />
                    <Select 
                      placeholder="Gender"
                      value={newMember.gender}
                      onChange={(e) => setNewMember({...newMember, gender: e.target.value})}
                    >
                      <option value="male">Male</option>
                      <option value="female">Female</option>
                      <option value="other">Other</option>
                    </Select>
                  </HStack>
                  
                  <Select 
                    placeholder="Health status"
                    value={newMember.health_status}
                    onChange={(e) => setNewMember({...newMember, health_status: e.target.value})}
                  >
                    <option value="excellent">Excellent</option>
                    <option value="good">Good</option>
                    <option value="fair">Fair</option>
                    <option value="poor">Poor</option>
                  </Select>
                  
                  <Input 
                    placeholder="Genetic risks (comma-separated)"
                    value={newMember.genetic_risks}
                    onChange={(e) => setNewMember({...newMember, genetic_risks: e.target.value})}
                  />
                  
                  <Input 
                    placeholder="Medical conditions (comma-separated)"
                    value={newMember.conditions}
                    onChange={(e) => setNewMember({...newMember, conditions: e.target.value})}
                  />

                  <Button 
                    colorScheme="blue" 
                    size="lg"
                    onClick={addFamilyMember}
                    isLoading={isLoading}
                    leftIcon={<FaUserPlus />}
                    isDisabled={!selectedFamily}
                  >
                    Add Member
                  </Button>
                </VStack>
              </VStack>
            </CardBody>
          </Card>
        </SimpleGrid>

        {/* Family Trees */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <HStack justify="space-between">
                <Heading size="md" color="green.600">Family Trees</Heading>
                <Badge colorScheme="green">{familyTrees.length} Families</Badge>
              </HStack>

              {familyTrees.length > 0 ? (
                <VStack spacing={4} align="stretch">
                  {familyTrees.map(family => (
                    <Card key={family.family_id} bg="green.50" border="1px solid" borderColor="green.200">
                      <CardBody>
                        <VStack spacing={4} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold" fontSize="lg">{family.family_name}</Text>
                            <HStack spacing={2}>
                              <Badge colorScheme="green">{family.members.length} Members</Badge>
                              <Badge colorScheme={family.genetic_counseling ? 'green' : 'yellow'}>
                                {family.genetic_counseling ? 'Counseled' : 'Pending'}
                              </Badge>
                            </HStack>
                          </HStack>
                          
                          <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} spacing={3}>
                            {family.members.map(member => (
                              <Card key={member.member_id} bg="white" border="1px solid" borderColor="gray.200">
                                <CardBody p={3}>
                                  <VStack spacing={2} align="stretch">
                                    <HStack justify="space-between">
                                      <Text fontWeight="bold">{member.name}</Text>
                                      <Badge colorScheme="blue" size="sm">{member.relationship}</Badge>
                                    </HStack>
                                    
                                    <HStack justify="space-between">
                                      <Text fontSize="sm">{member.age} years</Text>
                                      <Text fontSize="sm" textTransform="capitalize">{member.gender}</Text>
                                    </HStack>
                                    
                                    <HStack justify="space-between">
                                      <Text fontSize="sm">Health:</Text>
                                      <Badge 
                                        colorScheme={
                                          member.health_status === 'excellent' ? 'green' : 
                                          member.health_status === 'good' ? 'blue' : 
                                          member.health_status === 'fair' ? 'orange' : 'red'
                                        }
                                        size="sm"
                                      >
                                        {member.health_status}
                                      </Badge>
                                    </HStack>
                                    
                                    {member.genetic_risks.length > 0 && (
                                      <VStack spacing={1} align="stretch">
                                        <Text fontSize="xs" fontWeight="bold">Genetic Risks:</Text>
                                        {member.genetic_risks.map((risk, index) => (
                                          <Text key={index} fontSize="xs" color="red.600">• {risk}</Text>
                                        ))}
                                      </VStack>
                                    )}
                                    
                                    {member.conditions.length > 0 && (
                                      <VStack spacing={1} align="stretch">
                                        <Text fontSize="xs" fontWeight="bold">Conditions:</Text>
                                        {member.conditions.map((condition, index) => (
                                          <Text key={index} fontSize="xs" color="orange.600">• {condition}</Text>
                                        ))}
                                      </VStack>
                                    )}
                                  </VStack>
                                </CardBody>
                              </Card>
                            ))}
                          </SimpleGrid>
                          
                          <HStack spacing={2}>
                            <Button size="sm" colorScheme="green" variant="outline" leftIcon={<FaDna />}>
                              Genetic Counseling
                            </Button>
                            <Button size="sm" colorScheme="blue" variant="outline" leftIcon={<FaChartLine />}>
                              Risk Assessment
                            </Button>
                            <Button size="sm" colorScheme="purple" variant="outline" leftIcon={<FaUserMd />}>
                              Care Plan
                            </Button>
                          </HStack>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </VStack>
              ) : (
                <Box textAlign="center" py={8}>
                  <FaUsers size={48} color="#CBD5E0" />
                  <Text color="gray.500" mt={2}>No family trees created yet</Text>
                  <Text fontSize="sm" color="gray.400">Create your first family health tree</Text>
                </Box>
              )}
            </VStack>
          </CardBody>
        </Card>

        {/* Care Plans */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <HStack justify="space-between">
                <Heading size="md" color="green.600">Coordinated Care Plans</Heading>
                <Button 
                  colorScheme="purple" 
                  size="sm"
                  onClick={createCarePlan}
                  isLoading={isLoading}
                  leftIcon={<FaUserMd />}
                  isDisabled={!selectedFamily}
                >
                  Create Care Plan
                </Button>
              </HStack>

              {carePlans.length > 0 ? (
                <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                  {carePlans.map(plan => (
                    <Card key={plan.plan_id} bg="purple.50" border="1px solid" borderColor="purple.200">
                      <CardBody>
                        <VStack spacing={3} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold">Care Plan</Text>
                            <Badge colorScheme="purple">{plan.status}</Badge>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Coordinator:</Text>
                            <Text fontSize="sm" fontWeight="bold">{plan.coordinator}</Text>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Members:</Text>
                            <Text fontSize="sm">{plan.members_involved.length} involved</Text>
                          </HStack>
                          
                          <VStack spacing={1} align="stretch">
                            <Text fontSize="sm" fontWeight="bold">Goals:</Text>
                            {plan.goals.map((goal, index) => (
                              <Text key={index} fontSize="sm" color="gray.600">• {goal}</Text>
                            ))}
                          </VStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Created:</Text>
                            <Text fontSize="sm">{new Date(plan.created_at).toLocaleDateString()}</Text>
                          </HStack>
                          
                          <Button size="sm" colorScheme="purple" variant="outline" leftIcon={<FaUserMd />}>
                            View Details
                          </Button>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </SimpleGrid>
              ) : (
                <Box textAlign="center" py={8}>
                  <FaUserMd size={48} color="#CBD5E0" />
                  <Text color="gray.500" mt={2}>No care plans created yet</Text>
                  <Text fontSize="sm" color="gray.400">Create coordinated care plans for your family</Text>
                </Box>
              )}
            </VStack>
          </CardBody>
        </Card>
      </VStack>
    </Box>
  );
};

export default FamilyHealthManagement; 
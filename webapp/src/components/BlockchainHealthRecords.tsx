import React, { useState } from 'react';
import {
  Box, VStack, HStack, Text, Button, Card, CardBody, Heading, Input, Textarea, Spinner, Badge, useToast, Divider, SimpleGrid, Flex, Alert, AlertIcon, Code, IconButton
} from '@chakra-ui/react';
import { FaShieldAlt, FaUserLock, FaKey, FaEye, FaEyeSlash, FaCopy, FaCheckCircle, FaExclamationTriangle, FaFileAlt, FaGlobe, FaLock, FaUnlock } from 'react-icons/fa';

interface HealthRecord {
  record_id: string;
  patient_id: string;
  record_type: string;
  encrypted_data: string;
  access_control: string[];
  created_at: string;
  last_modified: string;
  hash: string;
}

interface DigitalPassport {
  passport_id: string;
  patient_id: string;
  status: string;
  verified: boolean;
  countries: string[];
  expiry_date: string;
}

interface SmartContract {
  contract_id: string;
  contract_type: string;
  parties: string[];
  conditions: string[];
  status: string;
  created_at: string;
}

export const BlockchainHealthRecords: React.FC = () => {
  const [healthRecords, setHealthRecords] = useState<HealthRecord[]>([]);
  const [digitalPassports, setDigitalPassports] = useState<DigitalPassport[]>([]);
  const [smartContracts, setSmartContracts] = useState<SmartContract[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showEncryptedData, setShowEncryptedData] = useState(false);
  const [newRecord, setNewRecord] = useState({
    record_type: '',
    data: '',
    access_control: ''
  });
  const toast = useToast();

  const createHealthRecord = async () => {
    if (!newRecord.record_type || !newRecord.data) {
      toast({
        title: 'Error',
        description: 'Please fill in all required fields',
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
      
      const record: HealthRecord = {
        record_id: `record_${Date.now()}`,
        patient_id: 'patient_123',
        record_type: newRecord.record_type,
        encrypted_data: btoa(newRecord.data), // Simple encryption simulation
        access_control: newRecord.access_control.split(',').map(s => s.trim()),
        created_at: new Date().toISOString(),
        last_modified: new Date().toISOString(),
        hash: `hash_${Math.random().toString(36).substr(2, 9)}`
      };
      
      setHealthRecords([...healthRecords, record]);
      setNewRecord({ record_type: '', data: '', access_control: '' });
      
      toast({
        title: 'Record Created',
        description: 'Health record encrypted and stored on blockchain',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to create health record',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const createDigitalPassport = async () => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const passport: DigitalPassport = {
        passport_id: `passport_${Date.now()}`,
        patient_id: 'patient_123',
        status: 'active',
        verified: true,
        countries: ['US', 'UK', 'Canada', 'Australia'],
        expiry_date: new Date(Date.now() + 365 * 24 * 60 * 60 * 1000).toISOString()
      };
      
      setDigitalPassports([...digitalPassports, passport]);
      
      toast({
        title: 'Passport Created',
        description: 'Digital health passport generated successfully',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to create digital passport',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const createSmartContract = async () => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1800));
      
      const contract: SmartContract = {
        contract_id: `contract_${Date.now()}`,
        contract_type: 'Data Access Agreement',
        parties: ['patient_123', 'hospital_456', 'insurance_789'],
        conditions: ['Consent required', 'Time-limited access', 'Audit trail'],
        status: 'active',
        created_at: new Date().toISOString()
      };
      
      setSmartContracts([...smartContracts, contract]);
      
      toast({
        title: 'Contract Created',
        description: 'Smart contract deployed on blockchain',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to create smart contract',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    toast({
      title: 'Copied',
      description: 'Text copied to clipboard',
      status: 'info',
      duration: 2000,
      isClosable: true,
    });
  };

  return (
    <Box p={6} bg="gray.50" minH="100vh">
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <Card>
          <CardBody>
            <HStack spacing={4} align="center">
              <Box p={3} bg="blue.100" borderRadius="full">
                <FaShieldAlt size={24} color="#3182CE" />
              </Box>
              <VStack align="start" spacing={1}>
                <Heading size="lg" color="blue.600">Blockchain Health Records</Heading>
                <Text color="gray.600">Secure, decentralized health record management</Text>
              </VStack>
            </HStack>
          </CardBody>
        </Card>

        <SimpleGrid columns={{ base: 1, lg: 2 }} spacing={6}>
          {/* Create Health Record */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <Heading size="md" color="blue.600">Create Health Record</Heading>
                  <Badge colorScheme="blue" variant="subtle">Encrypted</Badge>
                </HStack>

                <VStack spacing={3} align="stretch">
                  <Input 
                    placeholder="Record type (e.g., Medical History, Lab Results)"
                    value={newRecord.record_type}
                    onChange={(e) => setNewRecord({...newRecord, record_type: e.target.value})}
                  />
                  
                  <Textarea 
                    placeholder="Enter health record data..."
                    value={newRecord.data}
                    onChange={(e) => setNewRecord({...newRecord, data: e.target.value})}
                    rows={4}
                  />
                  
                  <Input 
                    placeholder="Access control (comma-separated IDs)"
                    value={newRecord.access_control}
                    onChange={(e) => setNewRecord({...newRecord, access_control: e.target.value})}
                  />

                  <Button 
                    colorScheme="blue" 
                    size="lg"
                    onClick={createHealthRecord}
                    isLoading={isLoading}
                    leftIcon={<FaShieldAlt />}
                  >
                    Encrypt & Store on Blockchain
                  </Button>
                </VStack>
              </VStack>
            </CardBody>
          </Card>

          {/* Security Features */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <Heading size="md" color="blue.600">Security Features</Heading>
                
                <SimpleGrid columns={2} spacing={3}>
                  <Card bg="green.50" border="1px solid" borderColor="green.200">
                    <CardBody p={3}>
                      <VStack spacing={2} align="center">
                        <Box p={2} bg="green.100" borderRadius="full">
                          <FaLock size={20} color="#38A169" />
                        </Box>
                        <Text fontSize="sm" fontWeight="bold" textAlign="center">
                          End-to-End Encryption
                        </Text>
                        <Text fontSize="xs" textAlign="center" color="gray.600">
                          AES-256 encryption
                        </Text>
                      </VStack>
                    </CardBody>
                  </Card>

                  <Card bg="purple.50" border="1px solid" borderColor="purple.200">
                    <CardBody p={3}>
                      <VStack spacing={2} align="center">
                        <Box p={2} bg="purple.100" borderRadius="full">
                          <FaKey size={20} color="#805AD5" />
                        </Box>
                        <Text fontSize="sm" fontWeight="bold" textAlign="center">
                          Private Key Management
                        </Text>
                        <Text fontSize="xs" textAlign="center" color="gray.600">
                          Secure key storage
                        </Text>
                      </VStack>
                    </CardBody>
                  </Card>

                  <Card bg="orange.50" border="1px solid" borderColor="orange.200">
                    <CardBody p={3}>
                      <VStack spacing={2} align="center">
                        <Box p={2} bg="orange.100" borderRadius="full">
                          <FaUserLock size={20} color="#DD6B20" />
                        </Box>
                        <Text fontSize="sm" fontWeight="bold" textAlign="center">
                          Access Control
                        </Text>
                        <Text fontSize="xs" textAlign="center" color="gray.600">
                          Granular permissions
                        </Text>
                      </VStack>
                    </CardBody>
                  </Card>

                  <Card bg="red.50" border="1px solid" borderColor="red.200">
                    <CardBody p={3}>
                      <VStack spacing={2} align="center">
                        <Box p={2} bg="red.100" borderRadius="full">
                          <FaShieldAlt size={20} color="#E53E3E" />
                        </Box>
                        <Text fontSize="sm" fontWeight="bold" textAlign="center">
                          Immutable Records
                        </Text>
                        <Text fontSize="xs" textAlign="center" color="gray.600">
                          Tamper-proof storage
                        </Text>
                      </VStack>
                    </CardBody>
                  </Card>
                </SimpleGrid>
              </VStack>
            </CardBody>
          </Card>
        </SimpleGrid>

        {/* Health Records List */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <HStack justify="space-between">
                <Heading size="md" color="blue.600">Health Records</Heading>
                <Badge colorScheme="blue">{healthRecords.length} Records</Badge>
              </HStack>

              {healthRecords.length > 0 ? (
                <VStack spacing={3} align="stretch">
                  {healthRecords.map(record => (
                    <Card key={record.record_id} bg="blue.50" border="1px solid" borderColor="blue.200">
                      <CardBody>
                        <VStack spacing={3} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold">{record.record_type}</Text>
                            <Badge colorScheme="blue">{record.access_control.length} Access</Badge>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Hash:</Text>
                            <HStack spacing={2}>
                              <Code fontSize="xs" bg="gray.100" px={2} py={1} borderRadius="md">
                                {record.hash.substring(0, 12)}...
                              </Code>
                              <IconButton
                                size="xs"
                                icon={<FaCopy />}
                                onClick={() => copyToClipboard(record.hash)}
                                aria-label="Copy hash"
                              />
                            </HStack>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Created:</Text>
                            <Text fontSize="sm">{new Date(record.created_at).toLocaleDateString()}</Text>
                          </HStack>
                          
                          <HStack spacing={2}>
                            <Button size="sm" colorScheme="blue" variant="outline" leftIcon={<FaEye />}>
                              View Details
                            </Button>
                            <Button size="sm" colorScheme="green" variant="outline" leftIcon={<FaKey />}>
                              Manage Access
                            </Button>
                          </HStack>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </VStack>
              ) : (
                <Box textAlign="center" py={8}>
                  <FaFileAlt size={48} color="#CBD5E0" />
                  <Text color="gray.500" mt={2}>No health records created yet</Text>
                  <Text fontSize="sm" color="gray.400">Create your first encrypted health record</Text>
                </Box>
              )}
            </VStack>
          </CardBody>
        </Card>

        {/* Digital Health Passports */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <HStack justify="space-between">
                <Heading size="md" color="blue.600">Digital Health Passports</Heading>
                <Button 
                  colorScheme="green" 
                  size="sm"
                  onClick={createDigitalPassport}
                  isLoading={isLoading}
                  leftIcon={<FaGlobe />}
                >
                  Create Passport
                </Button>
              </HStack>

              {digitalPassports.length > 0 ? (
                <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                  {digitalPassports.map(passport => (
                    <Card key={passport.passport_id} bg="green.50" border="1px solid" borderColor="green.200">
                      <CardBody>
                        <VStack spacing={3} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold">Health Passport</Text>
                            <Badge colorScheme={passport.verified ? 'green' : 'yellow'}>
                              {passport.verified ? 'Verified' : 'Pending'}
                            </Badge>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Status:</Text>
                            <Badge colorScheme="green">{passport.status}</Badge>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Countries:</Text>
                            <Text fontSize="sm">{passport.countries.join(', ')}</Text>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Expires:</Text>
                            <Text fontSize="sm">{new Date(passport.expiry_date).toLocaleDateString()}</Text>
                          </HStack>
                          
                          <Button size="sm" colorScheme="green" variant="outline" leftIcon={<FaGlobe />}>
                            View Passport
                          </Button>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </SimpleGrid>
              ) : (
                <Box textAlign="center" py={8}>
                  <FaGlobe size={48} color="#CBD5E0" />
                  <Text color="gray.500" mt={2}>No digital passports created yet</Text>
                  <Text fontSize="sm" color="gray.400">Create your digital health passport</Text>
                </Box>
              )}
            </VStack>
          </CardBody>
        </Card>

        {/* Smart Contracts */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <HStack justify="space-between">
                <Heading size="md" color="blue.600">Smart Contracts</Heading>
                <Button 
                  colorScheme="purple" 
                  size="sm"
                  onClick={createSmartContract}
                  isLoading={isLoading}
                  leftIcon={<FaShieldAlt />}
                >
                  Deploy Contract
                </Button>
              </HStack>

              {smartContracts.length > 0 ? (
                <VStack spacing={3} align="stretch">
                  {smartContracts.map(contract => (
                    <Card key={contract.contract_id} bg="purple.50" border="1px solid" borderColor="purple.200">
                      <CardBody>
                        <VStack spacing={3} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold">{contract.contract_type}</Text>
                            <Badge colorScheme="purple">{contract.status}</Badge>
                          </HStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Parties:</Text>
                            <Text fontSize="sm">{contract.parties.length} parties</Text>
                          </HStack>
                          
                          <VStack spacing={1} align="stretch">
                            <Text fontSize="sm" fontWeight="bold">Conditions:</Text>
                            {contract.conditions.map((condition, index) => (
                              <Text key={index} fontSize="sm" color="gray.600">• {condition}</Text>
                            ))}
                          </VStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Created:</Text>
                            <Text fontSize="sm">{new Date(contract.created_at).toLocaleDateString()}</Text>
                          </HStack>
                          
                          <Button size="sm" colorScheme="purple" variant="outline" leftIcon={<FaShieldAlt />}>
                            View Contract
                          </Button>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </VStack>
              ) : (
                <Box textAlign="center" py={8}>
                  <FaShieldAlt size={48} color="#CBD5E0" />
                  <Text color="gray.500" mt={2}>No smart contracts deployed yet</Text>
                  <Text fontSize="sm" color="gray.400">Deploy your first smart contract</Text>
                </Box>
              )}
            </VStack>
          </CardBody>
        </Card>
      </VStack>
    </Box>
  );
};

export default BlockchainHealthRecords; 
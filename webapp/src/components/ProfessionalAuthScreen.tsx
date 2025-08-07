import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Input,
  Button,
  FormControl,
  FormLabel,
  FormErrorMessage,
  useToast,
  useColorModeValue,
  Container,
  Heading,
  Divider,
  Icon,
  InputGroup,
  InputRightElement,
  IconButton,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Image,
  useDisclosure,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
} from '@chakra-ui/react';
import { motion } from 'framer-motion';
import {
  FaFingerprint,
  FaSmile,
  FaEye,
  FaEyeSlash,
  FaGoogle,
  FaApple,
  FaFacebook,
  FaEnvelope,
  FaLock,
  FaUser,
  FaPhone,
  FaShieldAlt,
  FaCheckCircle,
  FaExclamationTriangle,
  FaHeartbeat,
  FaStethoscope,
  FaUserMd,
  FaHospital,
} from 'react-icons/fa';
import { platformDetection } from '../utils/platformDetection';

const MotionBox = motion(Box);

interface AuthFormData {
  email: string;
  password: string;
  name?: string;
  phone?: string;
}

interface ProfessionalAuthScreenProps {
  onAuthSuccess: (userData: any) => void;
}

export const ProfessionalAuthScreen: React.FC<ProfessionalAuthScreenProps> = ({ onAuthSuccess }) => {
  const [isLoading, setIsLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [activeTab, setActiveTab] = useState(0);
  const [formData, setFormData] = useState<AuthFormData>({
    email: '',
    password: '',
    name: '',
    phone: '',
  });
  const [errors, setErrors] = useState<Partial<AuthFormData>>({});
  const [biometricAvailable, setBiometricAvailable] = useState(false);
  const [faceIdAvailable, setFaceIdAvailable] = useState(false);
  const [platformInfo] = useState(() => platformDetection.getPlatformInfo());

  const toast = useToast();
  const { isOpen, onOpen, onClose } = useDisclosure();

  const bgColor = useColorModeValue('white', 'gray.800');
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedTextColor = useColorModeValue('gray.600', 'gray.400');
  const borderColor = useColorModeValue('gray.200', 'gray.700');

  useEffect(() => {
    checkBiometricAvailability();
    checkFaceIdAvailability();
  }, []);

  const checkBiometricAvailability = async () => {
    // Only check biometric availability on mobile platforms
    if (!platformInfo.supportsBiometric) {
      setBiometricAvailable(false);
      return;
    }

    try {
      // Simulate biometric availability check
      const available = await new Promise<boolean>((resolve) => {
        setTimeout(() => resolve(true), 500);
      });
      setBiometricAvailable(available);
    } catch (error) {
      console.error('Biometric check failed:', error);
      setBiometricAvailable(false);
    }
  };

  const checkFaceIdAvailability = async () => {
    // Only check Face ID availability on iOS devices
    if (!platformInfo.supportsFaceID) {
      setFaceIdAvailable(false);
      return;
    }

    try {
      // Simulate Face ID availability check
      const available = await new Promise<boolean>((resolve) => {
        setTimeout(() => resolve(true), 500);
      });
      setFaceIdAvailable(available);
    } catch (error) {
      console.error('Face ID check failed:', error);
      setFaceIdAvailable(false);
    }
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    // Clear error when user types
    if (errors[name as keyof AuthFormData]) {
      setErrors(prev => ({ ...prev, [name]: undefined }));
    }
  };

  const validateForm = () => {
    const newErrors: Partial<AuthFormData> = {};
    
    if (!formData.email) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Invalid email format';
    }

    if (!formData.password) {
      newErrors.password = 'Password is required';
    } else if (formData.password.length < 8) {
      newErrors.password = 'Password must be at least 8 characters';
    }

    if (activeTab === 1) {
      if (!formData.name) {
        newErrors.name = 'Name is required';
      }
      if (!formData.phone) {
        newErrors.phone = 'Phone number is required';
      }
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleBiometricAuth = async () => {
    // Only allow biometric authentication on mobile platforms
    if (!platformInfo.supportsBiometric) {
      toast({
        title: 'Biometric Authentication Unavailable',
        description: 'Biometric authentication is only available on mobile devices. Please use our mobile app for enhanced security.',
        status: 'warning',
        duration: 5000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    try {
      // Request biometric authentication
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const userData = {
        id: 'bio-user-1',
        name: formData.name || 'Biometric User',
        email: 'biometric@medoli.ai',
        role: 'patient',
        authMethod: 'biometric',
        displayName: formData.name || 'Biometric User',
        avatar: '/api/placeholder/150/150',
        token: 'bio-token-123',
        permissions: ['read:profile', 'write:profile'],
        lastLogin: new Date(),
        isVerified: true,
        description: 'Logged in using biometric authentication',
        confidence: 0.95
      };
      
      onAuthSuccess(userData);
      toast({
        title: 'Biometric Authentication Successful',
        description: 'Welcome back!',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      console.error('Biometric auth failed:', error);
      toast({
        title: 'Biometric Authentication Failed',
        description: 'Biometric authentication failed. Please try again.',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleFaceIdAuth = async () => {
    // Only allow Face ID authentication on iOS devices
    if (!platformInfo.supportsFaceID) {
      toast({
        title: 'Face ID Unavailable',
        description: 'Face ID authentication is only available on iOS devices. Please use our iOS app for Face ID support.',
        status: 'warning',
        duration: 5000,
        isClosable: true,
      });
      return;
    }

    setIsLoading(true);
    try {
      // Request Face ID authentication
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const userData = {
        id: 'faceid-user-1',
        name: 'Face ID User',
        email: 'faceid@medoli.ai',
        role: 'patient',
        authMethod: 'faceid',
        displayName: 'Face ID User',
        avatar: '/api/placeholder/150/150',
        token: 'faceid-token-123',
        permissions: ['read:profile', 'write:profile'],
        lastLogin: new Date(),
        isVerified: true,
        description: 'Logged in using Face ID',
        confidence: 0.98
      };
      
      onAuthSuccess(userData);
      toast({
        title: 'Face ID Authentication Successful',
        description: 'Welcome back!',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      console.error('Face ID auth failed:', error);
      toast({
        title: 'Face ID Authentication Failed',
        description: 'Face ID authentication failed. Please try again.',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validateForm()) return;

    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const userData = {
        id: 'user-1',
        name: formData.name || 'User',
        email: formData.email,
        authMethod: 'traditional',
      };
      onAuthSuccess(userData);
      
      toast({
        title: activeTab === 0 ? 'Login Successful' : 'Registration Successful',
        description: activeTab === 0 
          ? 'Welcome back to Medoli AI!'
          : 'Your account has been created successfully.',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Authentication Failed',
        description: 'Please check your credentials and try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleSocialAuth = async (provider: string) => {
    setIsLoading(true);
    try {
      // Simulate social authentication
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const userData = {
        id: `${provider}-user-1`,
        name: `${provider} User`,
        email: `${provider.toLowerCase()}@medoli.ai`,
        authMethod: provider,
      };
      onAuthSuccess(userData);
      
      toast({
        title: 'Authentication Successful',
        description: `Logged in with ${provider}`,
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Authentication Failed',
        description: `${provider} authentication failed. Please try again.`,
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Container maxW="container.md" py={8}>
      <VStack spacing={8}>
        {/* Header */}
        <VStack spacing={4} textAlign="center">
          <Image src="/logo.png" alt="Medoli Logo" w="80px" h="80px" />
          <Heading size="xl" color={textColor}>
            Medoli AI Healthcare Platform
          </Heading>
          <Text fontSize="lg" color={mutedTextColor}>
            Professional healthcare authentication
          </Text>
        </VStack>

        {/* Platform-specific notice for web users */}
        {!platformInfo.supportsBiometric && (
          <Alert status="info" borderRadius="lg">
            <AlertIcon />
            <Box>
              <AlertTitle>Enhanced Security Available</AlertTitle>
              <AlertDescription>
                Biometric authentication is available on our mobile apps for enhanced security.
                <HStack mt={2} spacing={4}>
                  <Button size="sm" colorScheme="blue" variant="outline" leftIcon={<FaApple />}>
                    iOS App
                  </Button>
                  <Button size="sm" colorScheme="green" variant="outline" leftIcon={<FaUserMd />}>
                    Android App
                  </Button>
                </HStack>
              </AlertDescription>
            </Box>
          </Alert>
        )}

        {/* Biometric & Face ID Options - Only show on mobile */}
        {(biometricAvailable || faceIdAvailable) && platformInfo.supportsBiometric && (
          <VStack spacing={4} w="full" maxW="md">
            <Text fontSize="lg" fontWeight="semibold" color={textColor}>
              Quick & Secure Access
            </Text>
            <HStack spacing={4} w="full">
              {biometricAvailable && (
                <Button
                  leftIcon={<Icon as={FaFingerprint} />}
                  colorScheme="blue"
                  variant="outline"
                  size="lg"
                  w="full"
                  onClick={handleBiometricAuth}
                  isLoading={isLoading}
                >
                  Biometric Login
                </Button>
              )}
              {faceIdAvailable && platformInfo.supportsFaceID && (
                <Button
                  leftIcon={<Icon as={FaSmile} />}
                  colorScheme="purple"
                  variant="outline"
                  size="lg"
                  w="full"
                  onClick={handleFaceIdAuth}
                  isLoading={isLoading}
                >
                  Face ID
                </Button>
              )}
            </HStack>
          </VStack>
        )}

        <Divider />

        {/* Login/Register Tabs */}
        <Box
          bg={bgColor}
          borderRadius="xl"
          boxShadow="xl"
          p={8}
          border="1px solid"
          borderColor={borderColor}
        >
          <Tabs
            isFitted
            variant="enclosed"
            colorScheme="brand"
            index={activeTab}
            onChange={setActiveTab}
          >
            <TabList mb={6}>
              <Tab>Sign In</Tab>
              <Tab>Create Account</Tab>
            </TabList>
            <TabPanels>
              <TabPanel p={0}>
                <form onSubmit={handleSubmit}>
                  <VStack spacing={4}>
                    <FormControl isInvalid={!!errors.email}>
                      <FormLabel>Email</FormLabel>
                      <InputGroup>
                        <Input
                          name="email"
                          type="email"
                          value={formData.email}
                          onChange={handleInputChange}
                          placeholder="Enter your email"
                          size="lg"
                        />
                        <InputRightElement>
                          <Icon as={FaEnvelope} color="gray.400" />
                        </InputRightElement>
                      </InputGroup>
                      <FormErrorMessage>{errors.email}</FormErrorMessage>
                    </FormControl>

                    <FormControl isInvalid={!!errors.password}>
                      <FormLabel>Password</FormLabel>
                      <InputGroup>
                        <Input
                          name="password"
                          type={showPassword ? 'text' : 'password'}
                          value={formData.password}
                          onChange={handleInputChange}
                          placeholder="Enter your password"
                          size="lg"
                        />
                        <InputRightElement>
                          <IconButton
                            aria-label={showPassword ? 'Hide password' : 'Show password'}
                            icon={<Icon as={showPassword ? FaEyeSlash : FaEye} />}
                            variant="ghost"
                            onClick={() => setShowPassword(!showPassword)}
                          />
                        </InputRightElement>
                      </InputGroup>
                      <FormErrorMessage>{errors.password}</FormErrorMessage>
                    </FormControl>

                    <Button
                      type="submit"
                      colorScheme="brand"
                      size="lg"
                      w="full"
                      isLoading={isLoading}
                    >
                      Sign In
                    </Button>
                  </VStack>
                </form>
              </TabPanel>

              <TabPanel p={0}>
                <form onSubmit={handleSubmit}>
                  <VStack spacing={4}>
                    <FormControl isInvalid={!!errors.name}>
                      <FormLabel>Full Name</FormLabel>
                      <InputGroup>
                        <Input
                          name="name"
                          value={formData.name}
                          onChange={handleInputChange}
                          placeholder="Enter your full name"
                          size="lg"
                        />
                        <InputRightElement>
                          <Icon as={FaUser} color="gray.400" />
                        </InputRightElement>
                      </InputGroup>
                      <FormErrorMessage>{errors.name}</FormErrorMessage>
                    </FormControl>

                    <FormControl isInvalid={!!errors.email}>
                      <FormLabel>Email</FormLabel>
                      <InputGroup>
                        <Input
                          name="email"
                          type="email"
                          value={formData.email}
                          onChange={handleInputChange}
                          placeholder="Enter your email"
                          size="lg"
                        />
                        <InputRightElement>
                          <Icon as={FaEnvelope} color="gray.400" />
                        </InputRightElement>
                      </InputGroup>
                      <FormErrorMessage>{errors.email}</FormErrorMessage>
                    </FormControl>

                    <FormControl isInvalid={!!errors.phone}>
                      <FormLabel>Phone Number</FormLabel>
                      <InputGroup>
                        <Input
                          name="phone"
                          value={formData.phone}
                          onChange={handleInputChange}
                          placeholder="Enter your phone number"
                          size="lg"
                        />
                        <InputRightElement>
                          <Icon as={FaPhone} color="gray.400" />
                        </InputRightElement>
                      </InputGroup>
                      <FormErrorMessage>{errors.phone}</FormErrorMessage>
                    </FormControl>

                    <FormControl isInvalid={!!errors.password}>
                      <FormLabel>Password</FormLabel>
                      <InputGroup>
                        <Input
                          name="password"
                          type={showPassword ? 'text' : 'password'}
                          value={formData.password}
                          onChange={handleInputChange}
                          placeholder="Create a password"
                          size="lg"
                        />
                        <InputRightElement>
                          <IconButton
                            aria-label={showPassword ? 'Hide password' : 'Show password'}
                            icon={<Icon as={showPassword ? FaEyeSlash : FaEye} />}
                            variant="ghost"
                            onClick={() => setShowPassword(!showPassword)}
                          />
                        </InputRightElement>
                      </InputGroup>
                      <FormErrorMessage>{errors.password}</FormErrorMessage>
                    </FormControl>

                    <Button
                      type="submit"
                      colorScheme="brand"
                      size="lg"
                      w="full"
                      isLoading={isLoading}
                    >
                      Create Account
                    </Button>
                  </VStack>
                </form>
              </TabPanel>
            </TabPanels>
          </Tabs>
        </Box>

        {/* Social Login Options */}
        <VStack spacing={4}>
          <Text color={mutedTextColor} fontSize="sm">
            Or continue with
          </Text>
          <HStack spacing={4}>
            <Button
              leftIcon={<Icon as={FaGoogle} />}
              onClick={() => handleSocialAuth('Google')}
              variant="outline"
              size="lg"
              flex={1}
            >
              Google
            </Button>
            <Button
              leftIcon={<Icon as={FaApple} />}
              onClick={() => handleSocialAuth('Apple')}
              variant="outline"
              size="lg"
              flex={1}
            >
              Apple
            </Button>
            <Button
              leftIcon={<Icon as={FaFacebook} />}
              onClick={() => handleSocialAuth('Facebook')}
              variant="outline"
              size="lg"
              flex={1}
            >
              Facebook
            </Button>
          </HStack>
        </VStack>

        {/* Security Notice */}
        <Alert status="info" borderRadius="lg">
          <AlertIcon />
          <VStack align="start" spacing={1}>
            <AlertTitle>Secure Authentication</AlertTitle>
            <AlertDescription>
              Your data is protected with industry-standard encryption and security measures.
            </AlertDescription>
          </VStack>
        </Alert>
      </VStack>
    </Container>
  );
};

export default ProfessionalAuthScreen; 
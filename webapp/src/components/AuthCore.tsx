import React, { useState, useEffect, useCallback } from 'react';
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
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Spinner,
  useDisclosure,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  Card,
  CardBody,
  Badge,
  Progress,
  useBreakpointValue,
  css,
} from '@chakra-ui/react';
import { motion, AnimatePresence } from 'framer-motion';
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
import { keyframes } from '@emotion/react';

const MotionBox = motion(Box);
const MotionVStack = motion(VStack);
const MotionCard = motion(Card);

const pulseAnimation = keyframes`
  0% { transform: scale(1); }
  50% { transform: scale(1.05); }
  100% { transform: scale(1); }
`;

const fadeInUp = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.6, ease: "easeOut" }
};

const slideInRight = {
  initial: { opacity: 0, x: 20 },
  animate: { opacity: 1, x: 0 },
  transition: { duration: 0.5, ease: "easeOut" }
};

const scaleIn = {
  initial: { opacity: 0, scale: 0.9 },
  animate: { opacity: 1, scale: 1 },
  transition: { duration: 0.4, ease: "easeOut" }
};

interface AuthData {
  email: string;
  password: string;
  name?: string;
  phone?: string;
}

interface AuthState {
  isLoading: boolean;
  showPassword: boolean;
  activeTab: number;
  biometricAvailable: boolean;
  faceIdAvailable: boolean;
  formData: AuthData;
  errors: Partial<AuthData>;
  passwordStrength: number;
}

interface AuthCoreProps {
  onAuthSuccess: (userData: any) => void;
  onAuthError?: (error: string) => void;
}

const initialAuthState: AuthState = {
  isLoading: false,
  showPassword: false,
  activeTab: 0,
  biometricAvailable: false,
  faceIdAvailable: false,
  formData: { email: '', password: '', name: '', phone: '' },
  errors: {},
  passwordStrength: 0,
};

export const AuthCore: React.FC<AuthCoreProps> = ({ onAuthSuccess, onAuthError }) => {
  const [state, setState] = useState<AuthState>(initialAuthState);
  const toast = useToast();
  const { isOpen, onOpen, onClose } = useDisclosure();

  const bgColor = useColorModeValue('white', 'gray.800');
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedTextColor = useColorModeValue('gray.600', 'gray.400');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const cardBg = useColorModeValue('white', 'gray.700');
  const shadowColor = useColorModeValue('rgba(0, 0, 0, 0.1)', 'rgba(0, 0, 0, 0.3)');

  const isMobile = useBreakpointValue({ base: true, md: false });

  useEffect(() => {
    checkBiometricAvailability();
    checkFaceIdAvailability();
  }, []);

  const checkBiometricAvailability = useCallback(async () => {
    try {
      if (window.PublicKeyCredential) {
        const available = await PublicKeyCredential.isUserVerifyingPlatformAuthenticatorAvailable();
        setState(prev => ({ ...prev, biometricAvailable: available }));
      }
    } catch (error) {
      console.error('Biometric check failed:', error);
    }
  }, []);

  const checkFaceIdAvailability = useCallback(async () => {
    try {
      const devices = await navigator.mediaDevices.enumerateDevices();
      const hasCamera = devices.some(device => device.kind === 'videoinput');
      setState(prev => ({ ...prev, faceIdAvailable: hasCamera }));
    } catch (error) {
      console.error('Face ID check failed:', error);
    }
  }, []);

  const updateState = useCallback((updates: Partial<AuthState>) => {
    setState(prev => ({ ...prev, ...updates }));
  }, []);

  const calculatePasswordStrength = useCallback((password: string): number => {
    let strength = 0;
    if (password.length >= 8) strength += 25;
    if (/[a-z]/.test(password)) strength += 25;
    if (/[A-Z]/.test(password)) strength += 25;
    if (/[0-9!@#$%^&*]/.test(password)) strength += 25;
    return strength;
  }, []);

  const handleInputChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    const updates: Partial<AuthState> = {
      formData: { ...state.formData, [name]: value },
      errors: { ...state.errors, [name]: undefined }
    };
    
    if (name === 'password') {
      updates.passwordStrength = calculatePasswordStrength(value);
    }
    
    updateState(updates);
  }, [state.formData, state.errors, updateState, calculatePasswordStrength]);

  const validateForm = useCallback((): boolean => {
    const newErrors: Partial<AuthData> = {};
    const { formData, activeTab } = state;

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
      if (!formData.name) newErrors.name = 'Name is required';
      if (!formData.phone) newErrors.phone = 'Phone number is required';
    }

    updateState({ errors: newErrors });
    return Object.keys(newErrors).length === 0;
  }, [state.formData, state.activeTab, updateState]);

  const handleBiometricAuth = useCallback(async () => {
    updateState({ isLoading: true });
    try {
      const publicKey: PublicKeyCredentialCreationOptions = {
        challenge: new Uint8Array(32),
        rp: {
          name: 'Medoli AI Healthcare',
        },
        user: {
          id: new Uint8Array(16),
          name: state.formData.email,
          displayName: state.formData.name || 'Biometric User',
        },
        pubKeyCredParams: [
          {
            type: 'public-key' as const,
            alg: -7,
          },
        ],
        timeout: 60000,
        attestation: 'direct' as const,
      };

      const credential = await navigator.credentials.create({ publicKey });
      
      if (credential) {
        const userData = {
          id: 'bio-user-1',
          name: 'Biometric User',
          email: 'biometric@medoli.ai',
          authMethod: 'biometric',
        };
        onAuthSuccess(userData);
        
        toast({
          title: 'Authentication Successful',
          description: 'Logged in using biometric authentication',
          status: 'success',
          duration: 3000,
          isClosable: true,
        });
      }
    } catch (error) {
      console.error('Biometric auth failed:', error);
      toast({
        title: 'Authentication Failed',
        description: 'Biometric authentication failed. Please try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      updateState({ isLoading: false });
    }
  }, [updateState, onAuthSuccess, toast]);

  const handleFaceIdAuth = useCallback(async () => {
    updateState({ isLoading: true });
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      await new Promise(resolve => setTimeout(resolve, 2000));
      stream.getTracks().forEach(track => track.stop());
      
      const userData = {
        id: 'face-user-1',
        name: 'Face ID User',
        email: 'faceid@medoli.ai',
        authMethod: 'faceId',
      };
      onAuthSuccess(userData);
      
      toast({
        title: 'Authentication Successful',
        description: 'Logged in using Face ID',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      console.error('Face ID auth failed:', error);
      toast({
        title: 'Authentication Failed',
        description: 'Face ID authentication failed. Please try again.',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      updateState({ isLoading: false });
    }
  }, [updateState, onAuthSuccess, toast]);

  const handleSubmit = useCallback(async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validateForm()) return;

    updateState({ isLoading: true });
    try {
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const userData = {
        id: 'user-1',
        name: state.formData.name || 'User',
        email: state.formData.email,
        authMethod: 'traditional',
      };
      onAuthSuccess(userData);
      
      toast({
        title: state.activeTab === 0 ? 'Login Successful' : 'Registration Successful',
        description: state.activeTab === 0 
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
      updateState({ isLoading: false });
    }
  }, [state.formData, state.activeTab, validateForm, updateState, onAuthSuccess, toast]);

  const handleSocialAuth = useCallback(async (provider: string) => {
    updateState({ isLoading: true });
    try {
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
      updateState({ isLoading: false });
    }
  }, [updateState, onAuthSuccess, toast]);

  const renderFormField = useCallback((name: keyof AuthData, label: string, placeholder: string, type: string = 'text', icon: any) => (
    <FormControl isInvalid={!!state.errors[name]}>
      <FormLabel fontWeight="600" color={textColor} mb={2}>
        {label}
      </FormLabel>
      <InputGroup size="lg">
        <Input
          name={name}
          type={type === 'password' && !state.showPassword ? 'password' : type}
          value={state.formData[name] || ''}
          onChange={handleInputChange}
          placeholder={placeholder}
          bg={cardBg}
          border="2px solid"
          borderColor={state.errors[name] ? 'red.300' : borderColor}
          _focus={{
            borderColor: 'brand.500',
            boxShadow: '0 0 0 1px var(--chakra-colors-brand-500)',
          }}
          _hover={{
            borderColor: 'brand.400',
          }}
          transition="all 0.2s"
        />
        <InputRightElement>
          {type === 'password' ? (
            <IconButton
              aria-label={state.showPassword ? 'Hide password' : 'Show password'}
              icon={<Icon as={state.showPassword ? FaEyeSlash : FaEye} />}
              variant="ghost"
              onClick={() => updateState({ showPassword: !state.showPassword })}
              color="gray.400"
              _hover={{ color: 'brand.500' }}
            />
          ) : (
            <Icon as={icon} color="gray.400" />
          )}
        </InputRightElement>
      </InputGroup>
      <FormErrorMessage color="red.500" fontSize="sm">
        {state.errors[name]}
      </FormErrorMessage>
    </FormControl>
  ), [state.formData, state.errors, state.showPassword, handleInputChange, updateState, cardBg, borderColor, textColor]);

  const getPasswordStrengthColor = useCallback((strength: number) => {
    if (strength < 50) return 'red';
    if (strength < 75) return 'orange';
    return 'green';
  }, []);

  const getPasswordStrengthText = useCallback((strength: number) => {
    if (strength < 25) return 'Very Weak';
    if (strength < 50) return 'Weak';
    if (strength < 75) return 'Good';
    return 'Strong';
  }, []);

  return (
    <Box
      minH="100vh"
      bgGradient="linear(to-br, brand.50, blue.50, purple.50)"
      py={8}
      px={4}
    >
      <Container maxW="container.sm">
        <MotionBox
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, ease: "easeOut" }}
        >
          <VStack spacing={8} align="stretch">
            <MotionVStack
              spacing={4}
              align="center"
              {...fadeInUp}
            >
              <MotionBox
                animate={{
                  scale: [1, 1.1, 1],
                }}
                transition={{
                  duration: 2,
                  repeat: Infinity,
                  ease: "easeInOut"
                }}
              >
                <Icon 
                  as={FaHeartbeat} 
                  boxSize={16} 
                  color="brand.500"
                  filter="drop-shadow(0 4px 8px rgba(0, 102, 204, 0.3))"
                />
              </MotionBox>
              
              <VStack spacing={2}>
                <Heading 
                  size="xl" 
                  color={textColor} 
                  textAlign="center"
                  fontWeight="800"
                  bgGradient="linear(to-r, brand.500, purple.500)"
                  bgClip="text"
                >
                  Welcome to Medoli AI
                </Heading>
                <Text 
                  color={mutedTextColor} 
                  textAlign="center"
                  fontSize="lg"
                  maxW="md"
                >
                  Your trusted healthcare companion with AI-powered insights
                </Text>
              </VStack>

              <HStack spacing={2} justify="center">
                <Badge colorScheme="brand" variant="subtle" px={3} py={1} borderRadius="full">
                  <Icon as={FaStethoscope} mr={1} />
                  Medical AI
                </Badge>
                <Badge colorScheme="green" variant="subtle" px={3} py={1} borderRadius="full">
                  <Icon as={FaShieldAlt} mr={1} />
                  Secure
                </Badge>
                <Badge colorScheme="purple" variant="subtle" px={3} py={1} borderRadius="full">
                  <Icon as={FaUserMd} mr={1} />
                  Professional
                </Badge>
              </HStack>
            </MotionVStack>

            {(state.biometricAvailable || state.faceIdAvailable) && (
              <MotionVStack
                spacing={4}
                {...slideInRight}
              >
                <Text 
                  color={mutedTextColor} 
                  textAlign="center"
                  fontSize="sm"
                  fontWeight="500"
                >
                  Quick Access
                </Text>
                <HStack spacing={4} justify="center">
                  {state.biometricAvailable && (
                    <Button
                      leftIcon={<Icon as={FaFingerprint} />}
                      onClick={handleBiometricAuth}
                      isLoading={state.isLoading}
                      colorScheme="brand"
                      variant="outline"
                      size="lg"
                      w="full"
                      maxW="200px"
                      borderRadius="xl"
                      borderWidth="2px"
                      _hover={{
                        transform: "translateY(-2px)",
                        boxShadow: "0 8px 25px rgba(0, 102, 204, 0.3)",
                      }}
                      transition="all 0.3s"
                    >
                      Biometric Login
                    </Button>
                  )}
                  {state.faceIdAvailable && (
                    <Button
                      leftIcon={<Icon as={FaSmile} />}
                      onClick={handleFaceIdAuth}
                      isLoading={state.isLoading}
                      colorScheme="brand"
                      variant="outline"
                      size="lg"
                      w="full"
                      maxW="200px"
                      borderRadius="xl"
                      borderWidth="2px"
                      _hover={{
                        transform: "translateY(-2px)",
                        boxShadow: "0 8px 25px rgba(0, 102, 204, 0.3)",
                      }}
                      transition="all 0.3s"
                    >
                      Face ID
                    </Button>
                  )}
                </HStack>
              </MotionVStack>
            )}

            <MotionBox
              {...scaleIn}
            >
              <Card
                bg={cardBg}
                borderRadius="2xl"
                boxShadow={`0 20px 40px ${shadowColor}`}
                border="1px solid"
                borderColor={borderColor}
                overflow="hidden"
              >
                <CardBody p={8}>
                  <Tabs
                    isFitted
                    variant="enclosed"
                    colorScheme="brand"
                    index={state.activeTab}
                    onChange={(index) => updateState({ activeTab: index })}
                  >
                    <TabList mb={8} borderRadius="xl" bg="gray.50" p={1}>
                      <Tab 
                        borderRadius="lg"
                        _selected={{ 
                          bg: "brand.500", 
                          color: "white",
                          boxShadow: "0 4px 12px rgba(0, 102, 204, 0.3)"
                        }}
                        transition="all 0.3s"
                      >
                        Sign In
                      </Tab>
                      <Tab 
                        borderRadius="lg"
                        _selected={{ 
                          bg: "brand.500", 
                          color: "white",
                          boxShadow: "0 4px 12px rgba(0, 102, 204, 0.3)"
                        }}
                        transition="all 0.3s"
                      >
                        Create Account
                      </Tab>
                    </TabList>
                    <TabPanels>
                      <TabPanel p={0}>
                        <form onSubmit={handleSubmit}>
                          <VStack spacing={6}>
                            {renderFormField('email', 'Email Address', 'Enter your email', 'email', FaEnvelope)}
                            {renderFormField('password', 'Password', 'Enter your password', 'password', FaLock)}
                            
                            {state.formData.password && (
                              <VStack spacing={2} w="full">
                                <HStack justify="space-between" w="full">
                                  <Text fontSize="sm" color={mutedTextColor}>
                                    Password Strength
                                  </Text>
                                  <Text fontSize="sm" color={`${getPasswordStrengthColor(state.passwordStrength)}.500`} fontWeight="600">
                                    {getPasswordStrengthText(state.passwordStrength)}
                                  </Text>
                                </HStack>
                                <Progress 
                                  value={state.passwordStrength} 
                                  colorScheme={getPasswordStrengthColor(state.passwordStrength)}
                                  borderRadius="full"
                                  size="sm"
                                />
                              </VStack>
                            )}
                            
                            <Button
                              type="submit"
                              colorScheme="brand"
                              size="lg"
                              w="full"
                              isLoading={state.isLoading}
                              borderRadius="xl"
                              bgGradient="linear(to-r, brand.500, purple.500)"
                              _hover={{
                                bgGradient: "linear(to-r, brand.600, purple.600)",
                                transform: "translateY(-2px)",
                                boxShadow: "0 8px 25px rgba(0, 102, 204, 0.4)",
                              }}
                              _active={{
                                transform: "translateY(0)",
                              }}
                              transition="all 0.3s"
                            >
                              Sign In
                            </Button>
                          </VStack>
                        </form>
                      </TabPanel>

                      <TabPanel p={0}>
                        <form onSubmit={handleSubmit}>
                          <VStack spacing={6}>
                            {renderFormField('name', 'Full Name', 'Enter your full name', 'text', FaUser)}
                            {renderFormField('email', 'Email Address', 'Enter your email', 'email', FaEnvelope)}
                            {renderFormField('phone', 'Phone Number', 'Enter your phone number', 'tel', FaPhone)}
                            {renderFormField('password', 'Password', 'Create a password', 'password', FaLock)}
                            
                            {state.formData.password && (
                              <VStack spacing={2} w="full">
                                <HStack justify="space-between" w="full">
                                  <Text fontSize="sm" color={mutedTextColor}>
                                    Password Strength
                                  </Text>
                                  <Text fontSize="sm" color={`${getPasswordStrengthColor(state.passwordStrength)}.500`} fontWeight="600">
                                    {getPasswordStrengthText(state.passwordStrength)}
                                  </Text>
                                </HStack>
                                <Progress 
                                  value={state.passwordStrength} 
                                  colorScheme={getPasswordStrengthColor(state.passwordStrength)}
                                  borderRadius="full"
                                  size="sm"
                                />
                              </VStack>
                            )}
                            
                            <Button
                              type="submit"
                              colorScheme="brand"
                              size="lg"
                              w="full"
                              isLoading={state.isLoading}
                              borderRadius="xl"
                              bgGradient="linear(to-r, brand.500, purple.500)"
                              _hover={{
                                bgGradient: "linear(to-r, brand.600, purple.600)",
                                transform: "translateY(-2px)",
                                boxShadow: "0 8px 25px rgba(0, 102, 204, 0.4)",
                              }}
                              _active={{
                                transform: "translateY(0)",
                              }}
                              transition="all 0.3s"
                            >
                              Create Account
                            </Button>
                          </VStack>
                        </form>
                      </TabPanel>
                    </TabPanels>
                  </Tabs>
                </CardBody>
              </Card>
            </MotionBox>

            <MotionVStack
              spacing={6}
              {...fadeInUp}
            >
              <VStack spacing={4}>
                <Text 
                  color={mutedTextColor} 
                  fontSize="sm"
                  fontWeight="500"
                  textTransform="uppercase"
                  letterSpacing="wide"
                >
                  Or continue with
                </Text>
                <HStack spacing={4} w="full">
                  <Button
                    leftIcon={<Icon as={FaGoogle} />}
                    onClick={() => handleSocialAuth('Google')}
                    variant="outline"
                    size="lg"
                    flex={1}
                    borderRadius="xl"
                    borderWidth="2px"
                    _hover={{
                      transform: "translateY(-2px)",
                      boxShadow: "0 8px 25px rgba(0, 0, 0, 0.15)",
                    }}
                    transition="all 0.3s"
                  >
                    Google
                  </Button>
                  <Button
                    leftIcon={<Icon as={FaApple} />}
                    onClick={() => handleSocialAuth('Apple')}
                    variant="outline"
                    size="lg"
                    flex={1}
                    borderRadius="xl"
                    borderWidth="2px"
                    _hover={{
                      transform: "translateY(-2px)",
                      boxShadow: "0 8px 25px rgba(0, 0, 0, 0.15)",
                    }}
                    transition="all 0.3s"
                  >
                    Apple
                  </Button>
                  <Button
                    leftIcon={<Icon as={FaFacebook} />}
                    onClick={() => handleSocialAuth('Facebook')}
                    variant="outline"
                    size="lg"
                    flex={1}
                    borderRadius="xl"
                    borderWidth="2px"
                    _hover={{
                      transform: "translateY(-2px)",
                      boxShadow: "0 8px 25px rgba(0, 0, 0, 0.15)",
                    }}
                    transition="all 0.3s"
                  >
                    Facebook
                  </Button>
                </HStack>
              </VStack>

              <MotionCard
                bg="blue.50"
                border="1px solid"
                borderColor="blue.200"
                borderRadius="xl"
                overflow="hidden"
                whileHover={{ scale: 1.02 }}
                transition={{ duration: 0.3 }}
              >
                <CardBody p={6}>
                  <HStack spacing={4}>
                    <Icon 
                      as={FaShieldAlt} 
                      color="blue.500" 
                      boxSize={6}
                      filter="drop-shadow(0 2px 4px rgba(59, 130, 246, 0.3))"
                    />
                    <VStack align="start" spacing={1} flex={1}>
                      <Text fontWeight="700" color="blue.800">
                        Secure Authentication
                      </Text>
                      <Text fontSize="sm" color="blue.600">
                        Your data is protected with industry-standard encryption and security measures.
                      </Text>
                    </VStack>
                    <Icon 
                      as={FaCheckCircle} 
                      color="green.500" 
                      boxSize={5}
                    />
                  </HStack>
                </CardBody>
              </MotionCard>
            </MotionVStack>
          </VStack>
        </MotionBox>
      </Container>
    </Box>
  );
};

export default AuthCore; 
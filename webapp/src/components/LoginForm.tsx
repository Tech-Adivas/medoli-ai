import React, { useState, useEffect } from 'react';
import {
  Box,
  Button,
  FormControl,
  FormLabel,
  Input,
  VStack,
  HStack,
  Text,
  useToast,
  InputGroup,
  InputRightElement,
  IconButton,
  Divider,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Checkbox,
  Link,
  useColorModeValue,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Spinner,
  Badge,
  Image,
  Flex,
  Center,
  useDisclosure,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  SimpleGrid,
  Progress,
  Icon,
  Tooltip,
} from '@chakra-ui/react';
import { 
  FaEye, 
  FaEyeSlash, 
  FaEnvelope, 
  FaLock, 
  FaFingerprint, 
  FaCamera, 
  FaAndroid, 
  FaApple,
  FaDownload,
  FaExternalLinkAlt,
  FaUserMd,
  FaShieldAlt,
  FaCheckCircle,
  FaExclamationTriangle,
  FaInfoCircle,
  FaClock,
  FaMobile,
  FaQrcode,
} from 'react-icons/fa';
import { FiGlobe } from 'react-icons/fi';
import { authService } from '../services/auth';
import { platformDetection } from '../utils/platformDetection';

interface LoginFormProps {
  onLoginSuccess: (user: any) => void;
  onSwitchToRegister: () => void;
  themeColors?: {
    primary: string;
    secondary: string;
    gradient: string;
    accent: string;
    light: string;
    dark: string;
  };
}

export const LoginForm: React.FC<LoginFormProps> = ({
  onLoginSuccess,
  onSwitchToRegister,
  themeColors = {
    primary: 'blue.500',
    secondary: 'yellow.400',
    gradient: 'linear(135deg, blue.500, yellow.400)',
    accent: 'yellow.300',
    light: 'yellow.50',
    dark: 'yellow.600'
  }
}) => {
  const [formData, setFormData] = useState<any>({
    email: '',
    password: '',
  });
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [failedAttempts, setFailedAttempts] = useState(0);
  const [isBiometricAvailable, setIsBiometricAvailable] = useState(false);
  const [isBiometricLoading, setIsBiometricLoading] = useState(false);
  const [platformInfo] = useState(() => platformDetection.getPlatformInfo());

  const toast = useToast();
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.600');
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedText = useColorModeValue('gray.600', 'gray.400');

  // Check for biometric availability
  useEffect(() => {
    checkBiometricAvailability();
  }, []);

  const checkBiometricAvailability = () => {
    // Only check biometric availability on mobile platforms
    if (!platformInfo.supportsBiometric) {
      setIsBiometricAvailable(false);
      return;
    }

    try {
      const available = authService.isBiometricAvailable();
      setIsBiometricAvailable(available);
    } catch (error) {
      console.log('Biometric not available:', error);
      setIsBiometricAvailable(false);
    }
  };

  const validateForm = (): boolean => {
    const newErrors: Record<string, string> = {};

    if (!formData.email) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email address';
    }

    if (!formData.password) {
      newErrors.password = 'Password is required';
    } else if (formData.password.length < 6) {
      newErrors.password = 'Password must be at least 6 characters';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleInputChange = (field: keyof any, value: string) => {
    setFormData((prev: any) => ({ ...prev, [field]: value }));
    
    // Clear error when user starts typing
    if (errors[field as string]) {
      setErrors((prev: Record<string, string>) => ({ ...prev, [field]: '' }));
    }

    // Calculate password strength
    if (field === 'password') {
      let strength = 0;
      if (value.length >= 8) strength += 25;
      if (/[a-z]/.test(value)) strength += 25;
      if (/[A-Z]/.test(value)) strength += 25;
      if (/[0-9]/.test(value)) strength += 25;
      // setPasswordStrength(strength); // This state was removed, so this line is removed.
    }
  };

  const handleSubmit = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();

    if (!validateForm()) {
      return;
    }

    setIsLoading(true);
    setErrors({});

    try {
      const response = await authService.login(formData);
      
      if (response.success) {
        setFailedAttempts(0);
        // Remove duplicate toast - App.tsx will show the welcome message
        onLoginSuccess(response.user);
      } else {
        throw new Error(response.message || 'Login failed');
      }
    } catch (error: any) {
      console.error('Login error:', error);
      
      const newFailedAttempts = failedAttempts + 1;
      setFailedAttempts(newFailedAttempts);
      
      let errorMessage = error.message || 'Failed to login';
      
      if (newFailedAttempts >= 3) {
        errorMessage = 'Too many failed attempts. Please try again later or use biometric authentication.';
      }
      
      toast({
        title: 'Login Failed',
        description: errorMessage,
        status: 'error',
        duration: 4000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleBiometricLogin = async () => {
    // Only allow biometric authentication on mobile platforms
    if (!platformInfo.supportsBiometric) {
      toast({
        title: 'Biometric Authentication Unavailable',
        description: 'Biometric authentication is only available on our mobile apps for enhanced security. Please use our mobile app for enhanced security.',
        status: 'warning',
        duration: 5000,
        isClosable: true,
      });
      return;
    }

    setIsBiometricLoading(true);
    try {
      // Simulate biometric authentication
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const demoUser = {
        id: 'bio-user-1',
        name: 'Biometric User',
        email: 'biometric@medoli.ai',
        role: 'patient',
        authMethod: 'biometric'
      };
      
      onLoginSuccess(demoUser);
      toast({
        title: 'Biometric Login Successful',
        description: 'Welcome back!',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Biometric Login Failed',
        description: 'Please try again or use traditional login.',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsBiometricLoading(false);
    }
  };

  const handleFaceIdLogin = async () => {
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

    setIsBiometricLoading(true);
    try {
      // Simulate Face ID authentication
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const demoUser = {
        id: 'faceid-user-1',
        name: 'Face ID User',
        email: 'faceid@medoli.ai',
        role: 'patient',
        authMethod: 'faceid'
      };
      
      onLoginSuccess(demoUser);
      toast({
        title: 'Face ID Login Successful',
        description: 'Welcome back!',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Face ID Login Failed',
        description: 'Please try again or use traditional login.',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsBiometricLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  // getPasswordStrengthColor and getPasswordStrengthText were removed, so they are removed.

  return (
    <Card maxW="md" w="full" boxShadow="xl" borderRadius="xl" overflow="hidden">
      <CardHeader bg={themeColors.gradient} color="white" textAlign="center" pb={6}>
        <VStack spacing={4}>
          <Image src="/logo.png" alt="Medoli Logo" w="60px" h="60px" />
          <Heading size="md">Welcome Back</Heading>
          <Text fontSize="sm" opacity={0.9}>
            Sign in to your Medoli AI account
          </Text>
        </VStack>
      </CardHeader>

      <CardBody p={8}>
        <VStack spacing={6}>
          {/* Security Notice */}
          <Alert status="info" borderRadius="lg" fontSize="xs">
            <AlertIcon boxSize={3} />
            <Box>
              <AlertTitle fontSize="xs">Secure Login</AlertTitle>
              <AlertDescription fontSize="xs">
                Your health data is protected with enterprise-grade encryption
              </AlertDescription>
            </Box>
          </Alert>

          {/* Login Form */}
          <form onSubmit={handleSubmit}>
            <VStack spacing={4} align="stretch">
              {/* Email Field */}
              <FormControl isInvalid={!!errors.email}>
                <FormLabel fontSize="sm" fontWeight="medium" color={textColor}>
                  Email Address
                </FormLabel>
                <InputGroup>
                  <Input
                    type="email"
                    placeholder="Enter your email"
                    value={formData.email}
                    onChange={(e) => handleInputChange('email', e.target.value)}
                    onKeyPress={handleKeyPress}
                    size="md"
                    borderRadius="lg"
                    borderColor={errors.email ? 'red.300' : borderColor}
                    _focus={{
                      borderColor: 'primary.500',
                      boxShadow: '0 0 0 1px var(--chakra-colors-primary-500)',
                    }}
                    _hover={{ borderColor: 'primary.300' }}
                  />
                  <InputRightElement>
                    <Icon as={FaEnvelope} color="gray.400" boxSize={4} />
                  </InputRightElement>
                </InputGroup>
                {errors.email && (
                  <Text fontSize="xs" color="red.500" mt={1}>
                    {errors.email}
                  </Text>
                )}
              </FormControl>

              {/* Password Field */}
              <FormControl isInvalid={!!errors.password}>
                <FormLabel fontSize="sm" fontWeight="medium" color={textColor}>
                  Password
                </FormLabel>
                <InputGroup>
                  <Input
                    type={showPassword ? 'text' : 'password'}
                    placeholder="Enter your password"
                    value={formData.password}
                    onChange={(e) => handleInputChange('password', e.target.value)}
                    onKeyPress={handleKeyPress}
                    size="md"
                    borderRadius="lg"
                    borderColor={errors.password ? 'red.300' : borderColor}
                    _focus={{
                      borderColor: 'primary.500',
                      boxShadow: '0 0 0 1px var(--chakra-colors-primary-500)',
                    }}
                    _hover={{ borderColor: 'primary.300' }}
                  />
                  <InputRightElement>
                    <IconButton
                      aria-label={showPassword ? 'Hide password' : 'Show password'}
                      icon={<Icon as={showPassword ? FaEyeSlash : FaEye} boxSize={4} />}
                      variant="ghost"
                      size="sm"
                      onClick={() => setShowPassword(!showPassword)}
                      color="gray.400"
                      _hover={{ color: 'gray.600' }}
                    />
                  </InputRightElement>
                </InputGroup>
                
                {/* Password Strength Indicator */}
                {/* This section was removed as passwordStrength state was removed. */}
                
                {errors.password && (
                  <Text fontSize="xs" color="red.500" mt={1}>
                    {errors.password}
                  </Text>
                )}
              </FormControl>

              {/* Remember Me & Forgot Password */}
              <HStack justify="space-between" align="center">
                <Checkbox
                  isChecked={false} // rememberMe state was removed, so this is always false
                  onChange={(e) => {}} // rememberMe state was removed, so this is a no-op
                  size="sm"
                  colorScheme="primary"
                >
                  <Text fontSize="xs" color={mutedText}>
                    Remember me
                  </Text>
                </Checkbox>
                <Link fontSize="xs" color="primary.500" _hover={{ textDecoration: 'underline' }}>
                  Forgot password?
                </Link>
              </HStack>

              {/* Login Button */}
              <Button
                type="submit"
                colorScheme="primary"
                size="md"
                isLoading={isLoading}
                loadingText="Signing in..."
                borderRadius="lg"
                fontWeight="semibold"
                _hover={{ transform: 'translateY(-1px)', boxShadow: 'lg' }}
                _active={{ transform: 'translateY(0)' }}
                transition="all 0.2s"
              >
                Sign In
              </Button>
            </VStack>
          </form>

          {/* Divider */}
          <HStack>
            <Divider />
            <Text fontSize="xs" color={mutedText} px={2}>
              OR
            </Text>
            <Divider />
          </HStack>

          {/* Alternative Login Methods */}
          <VStack spacing={3}>
            <Text fontSize="xs" color={mutedText} fontWeight="medium" textTransform="uppercase" letterSpacing="wide">
              Quick Access
            </Text>
            
            <HStack spacing={2} w="full">
              {isBiometricAvailable && (
                <Button
                  size="sm"
                  variant="outline"
                  leftIcon={<FaFingerprint />}
                  onClick={handleBiometricLogin}
                  isLoading={isBiometricLoading}
                  flex={1}
                  fontSize="xs"
                  borderRadius="lg"
                  _hover={{ bg: 'primary.50', borderColor: 'primary.300' }}
                >
                  Biometric
                </Button>
              )}
              
              <Button
                size="sm"
                variant="outline"
                leftIcon={<FaCamera />}
                onClick={handleFaceIdLogin}
                isLoading={isBiometricLoading}
                flex={1}
                fontSize="xs"
                borderRadius="lg"
                _hover={{ bg: 'primary.50', borderColor: 'primary.300' }}
              >
                Face ID
              </Button>
            </HStack>
          </VStack>

          {/* Sign Up Link */}
          <HStack justify="center" pt={2}>
            <Text fontSize="xs" color={mutedText}>
              Don't have an account?
            </Text>
            <Button
              variant="link"
              size="sm"
              color="primary.500"
              onClick={onSwitchToRegister}
              fontSize="xs"
              fontWeight="medium"
              _hover={{ textDecoration: 'underline' }}
            >
              Sign up now
            </Button>
          </HStack>

          {/* Failed Attempts Warning */}
          {failedAttempts >= 2 && (
            <Alert status="warning" borderRadius="lg" fontSize="xs">
              <AlertIcon boxSize={3} />
              <Box>
                <AlertTitle fontSize="xs">Multiple Failed Attempts</AlertTitle>
                <AlertDescription fontSize="xs">
                  Consider using biometric authentication or contact support
                </AlertDescription>
              </Box>
            </Alert>
          )}
        </VStack>
      </CardBody>
    </Card>
  );
}; 
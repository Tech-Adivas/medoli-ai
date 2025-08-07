import React, { useState } from 'react';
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
  Select,
  Checkbox,
  Link,
  useColorModeValue,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Spinner,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Progress,
  Badge,
  Tooltip,
  Image,
} from '@chakra-ui/react';
import { FaEye, FaEyeSlash, FaEnvelope, FaLock, FaUser, FaPhone } from 'react-icons/fa';
import { authService } from '../services/auth';

interface RegisterFormProps {
  onRegisterSuccess: (user: any) => void;
  onSwitchToLogin: () => void;
  themeColors?: {
    primary: string;
    secondary: string;
    gradient: string;
    accent: string;
    light: string;
    dark: string;
  };
  onGenderChange?: (gender: 'male' | 'female' | 'doctor') => void;
}

export const RegisterForm: React.FC<RegisterFormProps> = ({
  onRegisterSuccess,
  onSwitchToLogin,
  themeColors = {
    primary: 'blue.500',
    secondary: 'yellow.400',
    gradient: 'linear(135deg, blue.500, yellow.400)',
    accent: 'yellow.300',
    light: 'yellow.50',
    dark: 'yellow.600'
  },
  onGenderChange
}) => {
  const [formData, setFormData] = useState({
    email: '',
    username: '',
    full_name: '',
    password: '',
    confirm_password: '',
    role: 'patient',
    preferred_language: 'en',
    phone_number: '',
    emergency_contact: '',
    agree_to_terms: false,
    gender: 'male',
  });
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [passwordStrength, setPasswordStrength] = useState(0);

  const toast = useToast();
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.600');

  const roles = [
    { value: 'patient', label: 'Patient', description: 'Access to personal health features' },
    { value: 'doctor', label: 'Doctor', description: 'Access to patient management tools' },
    { value: 'nurse', label: 'Nurse', description: 'Access to patient care features' },
    { value: 'admin', label: 'Administrator', description: 'Full system access' },
  ];

  const languages = [
    { value: 'en', label: 'English' },
    { value: 'ta', label: 'Tamil' },
    { value: 'hi', label: 'Hindi' },
    { value: 'te', label: 'Telugu' },
    { value: 'ml', label: 'Malayalam' },
    { value: 'kn', label: 'Kannada' },
  ];

  const calculatePasswordStrength = (password: string): number => {
    let strength = 0;
    
    if (password.length >= 8) strength += 25;
    if (/[a-z]/.test(password)) strength += 25;
    if (/[A-Z]/.test(password)) strength += 25;
    if (/[0-9]/.test(password)) strength += 25;
    
    return strength;
  };

  const getPasswordStrengthColor = (strength: number): string => {
    if (strength <= 25) return 'red';
    if (strength <= 50) return 'orange';
    if (strength <= 75) return 'yellow';
    return 'green';
  };

  const getPasswordStrengthText = (strength: number): string => {
    if (strength <= 25) return 'Weak';
    if (strength <= 50) return 'Fair';
    if (strength <= 75) return 'Good';
    return 'Strong';
  };

  const validateForm = (): boolean => {
    const newErrors: Record<string, string> = {};

    // Email validation
    if (!formData.email) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email address';
    }

    // Username validation
    if (!formData.username) {
      newErrors.username = 'Username is required';
    } else if (formData.username.length < 3) {
      newErrors.username = 'Username must be at least 3 characters long';
    } else if (!/^[a-zA-Z0-9_]+$/.test(formData.username)) {
      newErrors.username = 'Username can only contain letters, numbers, and underscores';
    }

    // Full name validation
    if (!formData.full_name) {
      newErrors.full_name = 'Full name is required';
    } else if (formData.full_name.length < 2) {
      newErrors.full_name = 'Full name must be at least 2 characters long';
    }

    // Password validation
    if (!formData.password) {
      newErrors.password = 'Password is required';
    } else if (formData.password.length < 8) {
      newErrors.password = 'Password must be at least 8 characters long';
    } else if (passwordStrength < 50) {
      newErrors.password = 'Password is too weak';
    }

    // Confirm password validation
    if (!formData.confirm_password) {
      newErrors.confirm_password = 'Please confirm your password';
    } else if (formData.password !== formData.confirm_password) {
      newErrors.confirm_password = 'Passwords do not match';
    }

    // Phone number validation
    if (formData.phone_number && !/^\+?[\d\s\-\(\)]+$/.test(formData.phone_number)) {
      newErrors.phone_number = 'Please enter a valid phone number';
    }

    // Terms agreement validation
    if (!formData.agree_to_terms) {
      newErrors.agree_to_terms = 'You must agree to the terms and conditions';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleInputChange = (field: keyof typeof formData, value: string) => {
    setFormData((prev: typeof formData) => ({ ...prev, [field]: value }));
    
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
      setPasswordStrength(strength);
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
      // Remove confirm_password and agree_to_terms from the request
      const { confirm_password, agree_to_terms, ...registrationData } = formData;
      
      const response = await authService.register(registrationData);
      
      if (response.success && response.user) {
        toast({
          title: 'Registration Successful',
          description: `Welcome to Medoli AI, ${response.user.name}!`,
          status: 'success',
          duration: 3000,
          isClosable: true,
        });

        onRegisterSuccess(response.user);
      } else {
        throw new Error(response.message || 'Registration failed');
      }
    } catch (error: any) {
      console.error('Registration error:', error);
      
      toast({
        title: 'Registration Failed',
        description: error.message || 'Failed to create account',
        status: 'error',
        duration: 4000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSubmit();
    }
  };

  return (
    <Box maxW="md" mx="auto" mt={8}>
      <Card bg={bgColor} border="1px" borderColor={borderColor}>
        <CardHeader textAlign="center" pb={4} />
        <CardBody pt={0}>
          <form onSubmit={handleSubmit}>
            <VStack spacing={4}>
              {/* Email Field */}
              <FormControl isInvalid={!!errors.email}>
                <FormLabel>
                  <HStack>
                    <FaEnvelope />
                    <Text>Email Address</Text>
                  </HStack>
                </FormLabel>
                <Input
                  type="email"
                  value={formData.email}
                  onChange={(e) => handleInputChange('email', e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Enter your email"
                  isDisabled={isLoading}
                />
                {errors.email && (
                  <Text color="red.500" fontSize="sm" mt={1}>
                    {errors.email}
                  </Text>
                )}
              </FormControl>

              {/* Username Field */}
              <FormControl isInvalid={!!errors.username}>
                <FormLabel>
                  <HStack>
                    <FaUser />
                    <Text>Username</Text>
                  </HStack>
                </FormLabel>
                <Input
                  type="text"
                  value={formData.username}
                  onChange={(e) => handleInputChange('username', e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Choose a username"
                  isDisabled={isLoading}
                />
                {errors.username && (
                  <Text color="red.500" fontSize="sm" mt={1}>
                    {errors.username}
                  </Text>
                )}
              </FormControl>

              {/* Full Name Field */}
              <FormControl isInvalid={!!errors.full_name}>
                <FormLabel>Full Name</FormLabel>
                <Input
                  type="text"
                  value={formData.full_name}
                  onChange={(e) => handleInputChange('full_name', e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Enter your full name"
                  isDisabled={isLoading}
                />
                {errors.full_name && (
                  <Text color="red.500" fontSize="sm" mt={1}>
                    {errors.full_name}
                  </Text>
                )}
              </FormControl>

              {/* Role Selection */}
              <FormControl>
                <FormLabel>Role</FormLabel>
                <Select
                  value={formData.role}
                  onChange={(e) => {
                    handleInputChange('role', e.target.value);
                    // If doctor is selected, set gender to doctor for hospital theme
                    if (e.target.value === 'doctor' && onGenderChange) {
                      onGenderChange('doctor');
                    }
                  }}
                  isDisabled={isLoading}
                >
                  {roles.map((role) => (
                    <option key={role.value} value={role.value}>
                      {role.label}
                    </option>
                  ))}
                </Select>
                <Text fontSize="sm" color="gray.600" mt={1}>
                  {roles.find(r => r.value === formData.role)?.description}
                </Text>
              </FormControl>

              {/* Gender Selection */}
              <FormControl>
                <FormLabel>Gender</FormLabel>
                <Select
                  value={formData.gender}
                  onChange={(e) => {
                    handleInputChange('gender', e.target.value);
                    if (onGenderChange) {
                      onGenderChange(e.target.value as 'male' | 'female' | 'doctor');
                    }
                  }}
                  isDisabled={isLoading}
                >
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  {formData.role === 'doctor' && <option value="doctor">Doctor (Hospital Theme)</option>}
                </Select>
              </FormControl>

              {/* Preferred Language */}
              <FormControl>
                <FormLabel>Preferred Language</FormLabel>
                <Select
                  value={formData.preferred_language}
                  onChange={(e) => handleInputChange('preferred_language', e.target.value)}
                  isDisabled={isLoading}
                >
                  {languages.map((lang) => (
                    <option key={lang.value} value={lang.value}>
                      {lang.label}
                    </option>
                  ))}
                </Select>
              </FormControl>

              {/* Phone Number */}
              <FormControl isInvalid={!!errors.phone_number}>
                <FormLabel>
                  <HStack>
                    <FaPhone />
                    <Text>Phone Number (Optional)</Text>
                  </HStack>
                </FormLabel>
                <Input
                  type="tel"
                  value={formData.phone_number}
                  onChange={(e) => handleInputChange('phone_number', e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Enter your phone number"
                  isDisabled={isLoading}
                />
                {errors.phone_number && (
                  <Text color="red.500" fontSize="sm" mt={1}>
                    {errors.phone_number}
                  </Text>
                )}
              </FormControl>

              {/* Emergency Contact */}
              <FormControl>
                <FormLabel>Emergency Contact (Optional)</FormLabel>
                <Input
                  type="tel"
                  value={formData.emergency_contact}
                  onChange={(e) => handleInputChange('emergency_contact', e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Emergency contact number"
                  isDisabled={isLoading}
                />
              </FormControl>

              {/* Password Field */}
              <FormControl isInvalid={!!errors.password}>
                <FormLabel>
                  <HStack>
                    <FaLock />
                    <Text>Password</Text>
                  </HStack>
                </FormLabel>
                <InputGroup>
                  <Input
                    type={showPassword ? 'text' : 'password'}
                    value={formData.password}
                    onChange={(e) => handleInputChange('password', e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder="Create a strong password"
                    isDisabled={isLoading}
                  />
                  <InputRightElement>
                    <IconButton
                      aria-label={showPassword ? 'Hide password' : 'Show password'}
                      icon={showPassword ? <FaEyeSlash /> : <FaEye />}
                      onClick={() => setShowPassword(!showPassword)}
                      variant="ghost"
                      size="sm"
                      isDisabled={isLoading}
                    />
                  </InputRightElement>
                </InputGroup>
                
                {/* Password Strength Indicator */}
                {formData.password && (
                  <Box mt={2}>
                    <HStack justify="space-between" mb={1}>
                      <Text fontSize="sm">Password Strength:</Text>
                      <Badge colorScheme={getPasswordStrengthColor(passwordStrength)}>
                        {getPasswordStrengthText(passwordStrength)}
                      </Badge>
                    </HStack>
                    <Progress
                      value={passwordStrength}
                      colorScheme={getPasswordStrengthColor(passwordStrength)}
                      size="sm"
                      borderRadius="md"
                    />
                  </Box>
                )}
                
                {errors.password && (
                  <Text color="red.500" fontSize="sm" mt={1}>
                    {errors.password}
                  </Text>
                )}
              </FormControl>

              {/* Confirm Password Field */}
              <FormControl isInvalid={!!errors.confirm_password}>
                <FormLabel>Confirm Password</FormLabel>
                <InputGroup>
                  <Input
                    type={showConfirmPassword ? 'text' : 'password'}
                    value={formData.confirm_password}
                    onChange={(e) => handleInputChange('confirm_password', e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder="Confirm your password"
                    isDisabled={isLoading}
                  />
                  <InputRightElement>
                    <IconButton
                      aria-label={showConfirmPassword ? 'Hide password' : 'Show password'}
                      icon={showConfirmPassword ? <FaEyeSlash /> : <FaEye />}
                      onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                      variant="ghost"
                      size="sm"
                      isDisabled={isLoading}
                    />
                  </InputRightElement>
                </InputGroup>
                {errors.confirm_password && (
                  <Text color="red.500" fontSize="sm" mt={1}>
                    {errors.confirm_password}
                  </Text>
                )}
              </FormControl>

              {/* Terms Agreement */}
              <FormControl isInvalid={!!errors.agree_to_terms}>
                <Checkbox
                  isChecked={formData.agree_to_terms}
                  onChange={(e) => handleInputChange('agree_to_terms', e.target.checked ? 'true' : 'false')}
                  isDisabled={isLoading}
                >
                  I agree to the{' '}
                  <Link color="blue.500" href="#" _hover={{ textDecoration: 'underline' }}>
                    Terms of Service
                  </Link>{' '}
                  and{' '}
                  <Link color="blue.500" href="#" _hover={{ textDecoration: 'underline' }}>
                    Privacy Policy
                  </Link>
                </Checkbox>
                {errors.agree_to_terms && (
                  <Text color="red.500" fontSize="sm" mt={1}>
                    {errors.agree_to_terms}
                  </Text>
                )}
              </FormControl>

              {/* Register Button */}
              <Button
                type="submit"
                colorScheme="blue"
                size="lg"
                w="full"
                isLoading={isLoading}
                loadingText="Creating account..."
              >
                {isLoading ? <Spinner size="sm" mr={2} /> : null}
                Create Account
              </Button>

              {/* Login Link */}
              <HStack justify="center" w="full">
                <Text color="gray.600">Already have an account?</Text>
                <Link
                  color="blue.500"
                  onClick={onSwitchToLogin}
                  _hover={{ textDecoration: 'underline' }}
                  _disabled={{ opacity: 0.5, cursor: 'not-allowed' }}
                  style={{ pointerEvents: isLoading ? 'none' : 'auto' }}
                >
                  Sign in
                </Link>
              </HStack>
            </VStack>
          </form>
        </CardBody>
      </Card>
    </Box>
  );
}; 
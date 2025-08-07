import React, { ReactNode } from 'react';
import {
  Box,
  Flex,
  IconButton,
  useDisclosure,
  Drawer,
  DrawerOverlay,
  DrawerContent,
  DrawerCloseButton,
  DrawerHeader,
  DrawerBody,
  VStack,
  HStack,
  Text,
  useColorModeValue,
  useColorMode,
  useToast,
  Tooltip,
  Button,
  Heading,
  Avatar,
  Badge,
  Divider,
} from '@chakra-ui/react';
import { 
  FaBars, 
  FaMicrophone, 
  FaHome, 
  FaHeartbeat, 
  FaFileAlt, 
  FaRobot, 
  FaUserMd,
  FaSun,
  FaMoon,
  FaSignOutAlt,
  FaUser,
} from 'react-icons/fa';
import { useLanguage } from './LanguageContext';
import { SUPPORTED_LANGUAGES } from '../utils/languages';

interface MobileFirstLayoutProps {
  children: ReactNode;
  setView?: (view: 'dashboard' | 'symptom' | 'medicalReports' | 'aiPredictor' | 'holographicDoctor') => void;
  onLogout?: () => void;
  user?: { name?: string; avatar?: string } | null;
}

const navLinks = [
  { icon: FaHome, label: 'Dashboard', view: 'dashboard' as const, color: 'blue' },
  { icon: FaHeartbeat, label: 'Symptom Analysis', view: 'symptom' as const, color: 'red' },
      { icon: FaFileAlt, label: 'Medical Reports', view: 'medicalReports' as const, color: 'green' },
  { icon: FaRobot, label: 'AI Health Predictor', view: 'aiPredictor' as const, color: 'purple' },
  { icon: FaUserMd, label: 'Holographic Doctor', view: 'holographicDoctor' as const, color: 'cyan' },
];

const MobileFirstLayout: React.FC<MobileFirstLayoutProps> = ({ children, setView, onLogout, user }) => {
  const { isOpen, onOpen, onClose } = useDisclosure();
  const { colorMode, toggleColorMode } = useColorMode();
  
  // Enhanced color scheme
  const bg = useColorModeValue('white', 'gray.900');
  const border = useColorModeValue('gray.200', 'gray.700');
  const sidebarBg = useColorModeValue('gray.50', 'gray.800');
  const cardBg = useColorModeValue('white', 'gray.800');
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedText = useColorModeValue('gray.600', 'gray.400');
  
  const { language, setLanguage } = useLanguage();
  const [isListening, setIsListening] = React.useState(false);
  const toast = useToast();

  // Voice recognition logic
  const handleVoiceLanguage = () => {
    if (!('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
      alert('Voice recognition not supported in this browser.');
      return;
    }
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.lang = 'en-IN';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    setIsListening(true);
    recognition.start();
    recognition.onresult = (event: any) => {
      const spoken = event.results[0][0].transcript.trim().toLowerCase();
      const match = SUPPORTED_LANGUAGES.find(
        l => l.label.toLowerCase().includes(spoken) || l.code === spoken
      );
      if (match) {
        setLanguage(match.code);
        toast({
          title: 'Language Changed',
          description: `Switched to ${match.label}`,
          status: 'success',
          duration: 2000,
          isClosable: true,
        });
      } else {
        toast({
          title: 'Language Not Recognized',
          description: 'Please try speaking the language name clearly',
          status: 'error',
          duration: 3000,
          isClosable: true,
        });
      }
      setIsListening(false);
    };
    recognition.onerror = () => setIsListening(false);
    recognition.onend = () => setIsListening(false);
  };

  // Get current language display
  const currentLanguage = SUPPORTED_LANGUAGES.find(l => l.code === language);
  const languageDisplay = currentLanguage ? currentLanguage.code.toUpperCase() : 'EN';

  return (
    <Box minH="100vh" bg={useColorModeValue('gray.50', 'gray.900')}>
      {/* Enhanced Header */}
      <Box
        as="header"
        borderBottom="1px solid"
        borderColor={border}
        position="sticky"
        top={0}
        zIndex={10}
        boxShadow="sm"
        backdropFilter="blur(10px)"
        bg={useColorModeValue('rgba(255, 255, 255, 0.95)', 'rgba(26, 32, 44, 0.95)')}
      >
        <Flex align="center" justify="space-between" px={6} py={4} maxW="7xl" mx="auto">
          {/* Logo Section */}
          <Flex align="center" gap={3}>
            <Box
              w={10}
              h={10}
              borderRadius="xl"
              bgGradient="linear(to-br, blue.500, purple.600)"
              display="flex"
              alignItems="center"
              justifyContent="center"
              boxShadow="lg"
              position="relative"
              overflow="hidden"
            >
              <Box
                as="span"
                color="white"
                fontSize="xl"
                fontWeight="bold"
                position="relative"
                zIndex={2}
              >
                M
              </Box>
              <Box
                position="absolute"
                top={0}
                left={0}
                right={0}
                bottom={0}
                bgGradient="linear(to-br, transparent, rgba(255,255,255,0.1))"
              />
            </Box>
            <Box>
              <Heading size="md" color={textColor} fontWeight="bold" letterSpacing="tight">
                MedOli AI
              </Heading>
              <Text fontSize="xs" color={mutedText} fontWeight="medium">
                Healthcare Assistant
              </Text>
            </Box>
          </Flex>

          {/* Header Actions */}
          <HStack spacing={3}>
            {/* Voice Language Selector */}
            <HStack spacing={2} bg={useColorModeValue('gray.100', 'gray.700')} px={3} py={1} borderRadius="full">
              <Tooltip 
                label="Click to change language by voice" 
                placement="bottom" 
                hasArrow
              >
                <IconButton
                  icon={<FaMicrophone color={isListening ? 'red' : undefined} />}
                  aria-label="Voice Language Selector"
                  variant="ghost"
                  size="sm"
                  onClick={handleVoiceLanguage}
                  isLoading={isListening}
                  colorScheme="blue"
                  _hover={{ bg: useColorModeValue('blue.50', 'blue.900') }}
                />
              </Tooltip>
              <Badge 
                colorScheme="blue" 
                variant="subtle" 
                fontSize="xs" 
                fontWeight="bold"
                px={2}
                py={1}
                borderRadius="md"
              >
                {languageDisplay}
              </Badge>
            </HStack>

            {/* User Profile */}
            {user && (
              <HStack spacing={2} bg={useColorModeValue('gray.100', 'gray.700')} px={3} py={1} borderRadius="full">
                <Avatar size="sm" name={user.name} src={user.avatar} />
                <Text fontSize="sm" fontWeight="medium" color={textColor} display={{ base: 'none', lg: 'block' }}>
                  {user.name || 'User'}
                </Text>
              </HStack>
            )}

            {/* Theme Toggle */}
            <IconButton
              icon={colorMode === 'light' ? <FaMoon /> : <FaSun />}
              aria-label="Toggle theme"
              variant="ghost"
              size="sm"
              onClick={toggleColorMode}
              colorScheme="gray"
              _hover={{ bg: useColorModeValue('gray.100', 'gray.700') }}
            />

            {/* Logout Button */}
            {onLogout && (
              <Tooltip label="Logout" placement="bottom" hasArrow>
                <IconButton
                  icon={<FaSignOutAlt />}
                  aria-label="Logout"
                  variant="ghost"
                  size="sm"
                  onClick={onLogout}
                  colorScheme="red"
                  _hover={{ bg: useColorModeValue('red.50', 'red.900') }}
                />
              </Tooltip>
            )}

            {/* Mobile Menu Button */}
            <IconButton
              aria-label="Open menu"
              icon={<FaBars />}
              display={{ base: 'inline-flex', md: 'none' }}
              onClick={onOpen}
              variant="ghost"
              size="sm"
              colorScheme="gray"
              _hover={{ bg: useColorModeValue('gray.100', 'gray.700') }}
            />
          </HStack>
        </Flex>
      </Box>

      {/* Main Layout */}
      <Flex>
        {/* Enhanced Desktop Sidebar */}
        <Box
          display={{ base: 'none', md: 'block' }}
          w="280px"
          bg={sidebarBg}
          borderRight="1px solid"
          borderColor={border}
          position="sticky"
          top="80px"
          h="calc(100vh - 80px)"
          overflowY="auto"
          boxShadow="sm"
        >
          <VStack spacing={2} p={6}>
            <Text fontSize="sm" fontWeight="semibold" color={mutedText} mb={2} alignSelf="flex-start">
              Navigation
            </Text>
            {navLinks.map(link => (
              <Button
                key={link.view}
                leftIcon={<link.icon />}
                variant="ghost"
                justifyContent="flex-start"
                size="lg"
                w="full"
                borderRadius="xl"
                mb={1}
                colorScheme={link.color}
                _hover={{ 
                  bg: useColorModeValue(`${link.color}.50`, `${link.color}.900`),
                  transform: 'translateX(4px)',
                  boxShadow: 'md'
                }}
                _active={{ transform: 'scale(0.98)' }}
                transition="all 0.2s"
                onClick={() => setView && setView(link.view)}
                position="relative"
                overflow="hidden"
              >
                <Box position="relative" zIndex={2}>
                  {link.label}
                </Box>
                <Box
                  position="absolute"
                  top={0}
                  left={0}
                  right={0}
                  bottom={0}
                  bgGradient={`linear(to-r, ${link.color}.500, ${link.color}.600)`}
                  opacity={0}
                  _hover={{ opacity: 0.1 }}
                  transition="opacity 0.2s"
                />
              </Button>
            ))}
            
            <Divider my={4} />
            
            {/* Status Indicator */}
            <Box
              bg={useColorModeValue('green.50', 'green.900')}
              p={3}
              borderRadius="xl"
              w="full"
              border="1px solid"
              borderColor={useColorModeValue('green.200', 'green.700')}
            >
              <HStack spacing={2}>
                <Box w={2} h={2} bg="green.500" borderRadius="full" />
                <Text fontSize="sm" color={useColorModeValue('green.700', 'green.300')} fontWeight="medium">
                  AI System Active
                </Text>
              </HStack>
            </Box>

            {/* Logout Section */}
            {onLogout && (
              <>
                <Divider my={4} />
                <Button
                  leftIcon={<FaSignOutAlt />}
                  variant="outline"
                  colorScheme="red"
                  size="lg"
                  w="full"
                  borderRadius="xl"
                  onClick={onLogout}
                  _hover={{ 
                    bg: useColorModeValue('red.50', 'red.900'),
                    borderColor: 'red.500',
                    transform: 'translateY(-1px)',
                    boxShadow: 'md'
                  }}
                  _active={{ transform: 'scale(0.98)' }}
                  transition="all 0.2s"
                >
                  Logout
                </Button>
              </>
            )}
          </VStack>
        </Box>

        {/* Main Content Area */}
        <Box flex="1" minH="calc(100vh - 80px)" p={[4, 6, 8]}>
          {children}
        </Box>
      </Flex>

      {/* Enhanced Mobile Drawer */}
      <Drawer isOpen={isOpen} placement="left" onClose={onClose} size="xs">
        <DrawerOverlay />
        <DrawerContent bg={cardBg}>
          <DrawerCloseButton />
          <DrawerHeader borderBottomWidth="1px" borderColor={border}>
            <Flex align="center" gap={3}>
              <Box
                w={8}
                h={8}
                borderRadius="lg"
                bgGradient="linear(to-br, blue.500, purple.600)"
                display="flex"
                alignItems="center"
                justifyContent="center"
              >
                <Text color="white" fontSize="sm" fontWeight="bold">M</Text>
              </Box>
              <Box>
                <Text fontWeight="bold" fontSize="md">MedOli AI</Text>
                <Text fontSize="xs" color={mutedText}>Menu</Text>
              </Box>
            </Flex>
          </DrawerHeader>
          <DrawerBody p={0}>
            <VStack spacing={0} align="stretch">
              {navLinks.map(link => (
                <Button
                  key={link.view}
                  leftIcon={<link.icon />}
                  variant="ghost"
                  justifyContent="flex-start"
                  size="lg"
                  borderRadius={0}
                  borderBottom="1px solid"
                  borderColor={border}
                  colorScheme={link.color}
                  _hover={{ bg: useColorModeValue(`${link.color}.50`, `${link.color}.900`) }}
                  _active={{ bg: useColorModeValue(`${link.color}.100`, `${link.color}.800`) }}
                  onClick={() => {
                    setView && setView(link.view);
                    onClose();
                  }}
                >
                  {link.label}
                </Button>
              ))}
              
              {/* Logout in Mobile Drawer */}
              {onLogout && (
                <>
                  <Divider my={2} />
                  <Button
                    leftIcon={<FaSignOutAlt />}
                    variant="ghost"
                    justifyContent="flex-start"
                    size="lg"
                    borderRadius={0}
                    borderBottom="1px solid"
                    borderColor={border}
                    colorScheme="red"
                    _hover={{ bg: useColorModeValue('red.50', 'red.900') }}
                    _active={{ bg: useColorModeValue('red.100', 'red.800') }}
                    onClick={() => {
                      onLogout();
                      onClose();
                    }}
                  >
                    Logout
                  </Button>
                </>
              )}
            </VStack>
          </DrawerBody>
        </DrawerContent>
      </Drawer>
    </Box>
  );
};

export default MobileFirstLayout; 
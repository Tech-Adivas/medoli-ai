import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  Flex,
  VStack,
  HStack,
  Text,
  IconButton,
  useColorMode,
  useColorModeValue,
  Icon,
  Divider,
  Avatar,
  Menu,
  MenuButton,
  MenuList,
  MenuItem,
  MenuGroup,
  useDisclosure,
  Drawer,
  DrawerBody,
  DrawerHeader,
  DrawerOverlay,
  DrawerContent,
  DrawerCloseButton,
  Circle,
  Square,
  Image,
  Badge,
  Select,
} from '@chakra-ui/react';
import { keyframes } from '@emotion/react';
import {
  FiMenu,
  FiHome,
  FiUser,
  FiSettings,
  FiLogOut,
  FiBell,
  FiSearch,
  FiMessageSquare,
  FiCalendar,
  FiFileText,
  FiHeart,
  FiActivity,
  FiShield,
  FiHelpCircle,
  FiBarChart,
  FiGlobe,
  FiDatabase,
  FiCheckCircle,
} from 'react-icons/fi';
import {
  FaUserMd,
  FaBrain,
  FaHeartbeat,
  FaFileAlt,
  FaCrown,
  FaRocket,
  FaShieldAlt,
  FaDna,
  FaAtom,
  FaMicrochip,
  FaSatellite,
  FaShieldVirus,
  FaLungs,
  FaEye,
  FaTooth,
  FaBone,
  FaHospital,
  FaStar,
  FaComments,
  FaMicrophone,
  FaFileUpload,
  FaUserFriends,
  FaVideo,
  FaChartLine,
  FaHeart,
  FaRobot,
  FaStethoscope,
  FaAmbulance,
  FaImage,
  FaFlask,
  FaCalculator,
  FaPills,
  FaExclamationTriangle,
  FaSearch,
  FaBookMedical,
  FaHandshake
} from 'react-icons/fa';
import { SUPPORTED_LANGUAGES } from '../utils/languages';

interface LayoutProps {
  children: React.ReactNode;
  user?: { name?: string; avatar?: string; fullName?: string; email?: string } | null;
  onLogout?: () => void;
  onNavigate?: (view: 'dashboard' | 'symptom' | 'medicalReports' | 'medicalTools' | 'aiPredictor' | 'holographicDoctor' | 'humanAgentConversation' | 'aiVoiceDoctor') => void;
  currentView?: 'dashboard' | 'symptom' | 'medicalReports' | 'medicalTools' | 'aiPredictor' | 'holographicDoctor' | 'humanAgentConversation' | 'aiVoiceDoctor';
}

// Revolutionary Animations
const holographicFloat = keyframes`
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  25% { transform: translateY(-10px) rotate(1deg); }
  50% { transform: translateY(-5px) rotate(-1deg); }
  75% { transform: translateY(-15px) rotate(0.5deg); }
`;

const biometricPulse = keyframes`
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.1); opacity: 0.8; }
`;

const spatialRotate = keyframes`
  0% { transform: rotate(0deg) scale(1); }
  50% { transform: rotate(180deg) scale(1.05); }
  100% { transform: rotate(360deg) scale(1); }
`;

const quantumGlow = keyframes`
  0%, 100% { box-shadow: 0 0 20px rgba(99, 102, 241, 0.3); }
  50% { box-shadow: 0 0 40px rgba(99, 102, 241, 0.6); }
`;

const dnaHelix = keyframes`
  0% { transform: translateY(0px) rotate(0deg); }
  100% { transform: translateY(-20px) rotate(360deg); }
`;

const aiGlow = keyframes`
  0%, 100% { box-shadow: 0 0 20px rgba(99, 102, 241, 0.3); }
  50% { box-shadow: 0 0 40px rgba(99, 102, 241, 0.6); }
`;

const Layout: React.FC<LayoutProps> = ({ children, user, onLogout, onNavigate, currentView = 'dashboard' }) => {
  const { colorMode, toggleColorMode } = useColorMode();
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);
  const [isOpen, setIsOpen] = useState(false);
  const [holographicElements, setHolographicElements] = useState<Array<{id: number, x: number, y: number, type: string}>>([]);
  const [biometricStatus, setBiometricStatus] = useState({
    heartRate: 72,
    oxygen: 98,
    temperature: 98.6,
  });
  const [selectedLanguage, setSelectedLanguage] = useState('en');
  const { isOpen: drawerIsOpen, onOpen: onDrawerOpen, onClose: onDrawerClose } = useDisclosure();

  // Color scheme using blue and green theme with vitality red accents
  const headingColor = useColorModeValue('blue.800', 'blue.200');
  const subHeadingColor = useColorModeValue('green.700', 'green.300');
  const bodyTextColor = useColorModeValue('gray.700', 'gray.200');
  const mutedTextColor = useColorModeValue('gray.600', 'gray.400');
  const cardBgColor = useColorModeValue('white', 'gray.800');
  const cardBorderColor = useColorModeValue('blue.200', 'blue.700');
  const sidebarBgColor = useColorModeValue('blue.50', 'blue.900');
  const sidebarBorderColor = useColorModeValue('blue.200', 'blue.700');
  const primaryColor = useColorModeValue('blue.600', 'blue.400');
  const accentColor = useColorModeValue('green.600', 'green.400');
  const vitalityRed = useColorModeValue('red.600', 'red.400');

  // Generate holographic elements
  useEffect(() => {
    const elements = Array.from({ length: 10 }, (_, i) => ({
      id: i,
      x: Math.random() * 100,
      y: Math.random() * 100,
      type: ['dna', 'atom', 'microchip', 'satellite', 'shield'][Math.floor(Math.random() * 5)],
    }));
    setHolographicElements(elements);
  }, []);

  // Simulate biometric data updates
  useEffect(() => {
    const interval = setInterval(() => {
      setBiometricStatus(prev => ({
        heartRate: prev.heartRate + (Math.random() - 0.5) * 4,
        oxygen: prev.oxygen + (Math.random() - 0.5) * 2,
        temperature: prev.temperature + (Math.random() - 0.5) * 0.2,
      }));
    }, 4000);
    return () => clearInterval(interval);
  }, []);

  // Get user display name
  const getUserDisplayName = () => {
    if (user?.fullName) return user.fullName;
    if (user?.name) return user.name;
    if (user?.email) return user.email.split('@')[0];
    return 'User';
  };

  const getHolographicIcon = (type: string) => {
    switch (type) {
      case 'dna': return FaDna;
      case 'atom': return FaAtom;
      case 'microchip': return FaMicrochip;
      case 'satellite': return FaSatellite;
      case 'shield': return FaShieldVirus;
      default: return FaAtom;
    }
  };

  const menuItems = [
    // Main Dashboard
    { 
      icon: FiHome, 
      label: 'AI Dashboard', 
      view: 'dashboard' as const,
      description: 'Main healthcare interface',
      color: 'blue',
      gradient: 'linear(135deg, blue.500, cyan.400)',
      animation: holographicFloat,
      category: 'main',
      priority: 1
    },
    
    // AI Services
    { 
      icon: FaUserMd, 
      label: 'AI Doctor Consultation', 
      view: 'holographicDoctor' as const,
      description: '3D holographic medical consultation',
      color: 'purple',
      gradient: 'linear(135deg, purple.500, pink.400)',
      animation: biometricPulse,
      category: 'ai-services',
      priority: 2
    },

    { 
      icon: FaStethoscope, 
      label: 'AI Voice Doctor', 
      view: 'aiVoiceDoctor' as const,
      description: 'Professional voice consultation with AI doctor',
      color: 'cyan',
      gradient: 'linear(135deg, cyan.500, blue.400)',
      animation: biometricPulse,
      category: 'ai-services',
      priority: 3
    },
    { 
      icon: FaHandshake, 
      label: 'Human Agent Chat', 
      view: 'humanAgentConversation' as const,
      description: 'Connect with human specialists',
      color: 'orange',
      gradient: 'linear(135deg, orange.500, red.400)',
      animation: biometricPulse,
      category: 'ai-services',
      priority: 4
    },
    { 
      icon: FaBrain, 
      label: 'Detailed Health Assessment', 
      view: 'symptom' as const,
      description: 'Comprehensive form-based symptom analysis',
      color: 'purple',
      gradient: 'linear(135deg, purple.500, pink.400)',
      animation: spatialRotate,
      category: 'ai-services',
      priority: 6
    },
    { 
      icon: FaBrain, 
      label: 'Health Predictor', 
      view: 'aiPredictor' as const,
      description: 'Predictive health analytics',
      color: 'red',
      gradient: 'linear(135deg, red.500, pink.400)',
      animation: biometricPulse,
      category: 'ai-services',
      priority: 7
    },
    
    // Medical Records
    { 
      icon: FaFileAlt, 
      label: 'Medical Reports', 
      view: 'medicalReports' as const,
      description: 'View and manage medical reports',
      color: 'orange',
      gradient: 'linear(135deg, orange.500, yellow.400)',
      animation: holographicFloat,
      category: 'records',
      priority: 5
    },
    { 
      icon: FiFileText, 
      label: 'Health Records', 
      view: 'medicalReports' as const,
      description: 'Complete health history',
      color: 'cyan',
      gradient: 'linear(135deg, cyan.500, blue.400)',
      animation: holographicFloat,
      category: 'records',
      priority: 6
    },
    
    // Monitoring & Analytics
    { 
      icon: FiHeart, 
      label: 'Biometric Monitor', 
      view: 'dashboard' as const,
      description: 'Real-time health tracking',
      color: 'pink',
      gradient: 'linear(135deg, pink.500, purple.400)',
      animation: biometricPulse,
      category: 'monitoring',
      priority: 7
    },
    { 
      icon: FiActivity, 
      label: 'Health Analytics', 
      view: 'aiPredictor' as const,
      description: 'Advanced health insights',
      color: 'indigo',
      gradient: 'linear(135deg, indigo.500, purple.400)',
      animation: spatialRotate,
      category: 'monitoring',
      priority: 8
    },
    
    // Additional items for testing scrolling
    { 
      icon: FiBarChart, 
      label: 'Data Analytics', 
      view: 'dashboard' as const,
      description: 'Advanced data analysis',
      color: 'teal',
      gradient: 'linear(135deg, teal.500, blue.400)',
      animation: spatialRotate,
      category: 'monitoring',
      priority: 9
    },
    { 
      icon: FiGlobe, 
      label: 'Global Health', 
      view: 'dashboard' as const,
      description: 'Worldwide health insights',
      color: 'emerald',
      gradient: 'linear(135deg, emerald.500, green.400)',
      animation: holographicFloat,
      category: 'monitoring',
      priority: 10
    },
    
    // System
    { 
      icon: FiShield, 
      label: 'Security Center', 
      view: 'dashboard' as const,
      description: 'Account security settings',
      color: 'emerald',
      gradient: 'linear(135deg, emerald.500, green.400)',
      animation: holographicFloat,
      category: 'system',
      priority: 11
    },
    { 
      icon: FiSettings, 
      label: 'Settings', 
      view: 'dashboard' as const,
      description: 'System configuration',
      color: 'slate',
      gradient: 'linear(135deg, slate.500, gray.400)',
      animation: biometricPulse,
      category: 'system',
      priority: 12
    },
    { 
      icon: FiHelpCircle, 
      label: 'Support', 
      view: 'dashboard' as const,
      description: 'Get help and assistance',
      color: 'amber',
      gradient: 'linear(135deg, amber.500, orange.400)',
      animation: spatialRotate,
      category: 'system',
      priority: 13
    },
    { 
      icon: FiUser, 
      label: 'User Management', 
      view: 'dashboard' as const,
      description: 'Manage user accounts',
      color: 'purple',
      gradient: 'linear(135deg, purple.500, pink.400)',
      animation: holographicFloat,
      category: 'system',
      priority: 14
    },
    { 
      icon: FiDatabase, 
      label: 'Database', 
      view: 'dashboard' as const,
      description: 'Database management',
      color: 'blue',
      gradient: 'linear(135deg, blue.500, cyan.400)',
      animation: biometricPulse,
      category: 'system',
      priority: 15
    },
    {
      icon: FaCalculator,
      label: 'Medical Tools',
      view: 'medicalTools' as const,
      description: 'Medical calculators and analysis tools',
      color: 'purple'
    }
  ];

  // Group menu items by category
  const groupedMenuItems = menuItems.reduce((acc, item) => {
    const category = item.category || 'other';
    if (!acc[category]) {
      acc[category] = [];
    }
    acc[category].push(item);
    return acc;
  }, {} as Record<string, typeof menuItems>);

  const categoryLabels = {
    main: 'Main',
    'ai-services': 'AI Services',
    records: 'Medical Records',
    monitoring: 'Monitoring',
    system: 'System'
  };

  const handleNavigation = (view: 'dashboard' | 'symptom' | 'medicalReports' | 'aiPredictor' | 'holographicDoctor' | 'humanAgentConversation' | 'aiVoiceDoctor' | 'medicalTools') => {
    if (onNavigate) {
      onNavigate(view);
    }
    onDrawerClose();
  };

  const SidebarContent = () => (
    <VStack spacing={4} h="100vh" position="relative" overflow="hidden" bg={sidebarBgColor}>
      {/* Enhanced Mobile-Responsive Logo Section */}
      <VStack spacing={{ base: 1, md: 2 }} pt={{ base: 3, md: 4 }} pb={{ base: 2, md: 2 }} flexShrink={0}>
        <HStack spacing={{ base: 2, md: 2 }}>
          <Box
            w={{ base: 16, md: 20 }}
            h={{ base: 16, md: 20 }}
            display="flex"
            alignItems="center"
            justifyContent="center"
            position="relative"
            _before={{
              content: '""',
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              background: 'linear(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(16, 185, 129, 0.1) 100%)',
              borderRadius: 'lg',
              animation: `${biometricPulse} 4s infinite ease-in-out`
            }}
          >
            <Image
              src="/logo.png"
              alt="Medoli AI Logo"
              boxSize={{ base: 12, md: 14 }}
              objectFit="contain"
              position="relative"
              zIndex={1}
              _hover={{
                transform: 'scale(1.05) rotate(2deg)',
                filter: 'drop-shadow(0 4px 8px rgba(59, 130, 246, 0.3))'
              }}
              transition="all 0.3s"
            />
          </Box>
          {!isSidebarCollapsed && (
            <VStack align="start" spacing={0.5} display={{ base: 'none', md: 'flex' }}>
              <Text fontSize={{ base: 'sm', md: 'md' }} color={headingColor} fontWeight="black">
                Medoli AI
              </Text>
              <Text fontSize={{ base: 'xs', md: 'sm' }} color={subHeadingColor} fontWeight="semibold">
                AI Healthcare
              </Text>
              <Badge
                colorScheme="blue"
                variant="solid"
                fontSize={{ base: '2xs', md: 'xs' }}
                px={1.5}
                py={0.5}
                borderRadius="full"
                fontWeight="bold"
                boxShadow="0 2px 8px rgba(59, 130, 246, 0.3)"
              >
                <Icon as={FaRocket} mr={0.5} boxSize={2} />
                Premium
              </Badge>
            </VStack>
          )}
        </HStack>
      </VStack>

      <Divider borderColor={sidebarBorderColor} flexShrink={0} />

      {/* Compact Navigation Menu */}
          <Box
        flex={1} 
            w="full"
        overflowY="auto"
        overflowX="hidden"
        px={2}
        css={{
          '&::-webkit-scrollbar': {
            width: '8px',
          },
          '&::-webkit-scrollbar-track': {
            background: 'transparent',
          },
          '&::-webkit-scrollbar-thumb': {
            background: 'rgba(59, 130, 246, 0.4)',
            borderRadius: '4px',
            '&:hover': {
              background: 'rgba(59, 130, 246, 0.6)',
            },
          },
        }}
        sx={{
          scrollbarWidth: 'thin',
          scrollbarColor: 'rgba(59, 130, 246, 0.4) transparent',
        }}
      >
        <VStack spacing={1} w="full" pb={4}>
          {Object.entries(groupedMenuItems).map(([category, items]) => (
            <VStack key={category} align="start" w="full" spacing={1}>
              {!isSidebarCollapsed && (
                <Text fontSize="xs" color={mutedTextColor} fontWeight="semibold" mb={1} px={1}>
                  {categoryLabels[category as keyof typeof categoryLabels] || category}
                </Text>
              )}
              {items.map((item, index) => (
            <HStack
                  key={index}
              w="full"
                  p={{ base: 3, md: 2 }}
                  minH={{ base: 14, md: 8 }}
                  spacing={2}
                  cursor="pointer"
                  borderRadius="md"
                  bg={currentView === item.view ? 'rgba(59, 130, 246, 0.1)' : 'transparent'}
              _hover={{
                    bg: currentView === item.view ? 'rgba(59, 130, 246, 0.15)' : 'rgba(59, 130, 246, 0.05)',
                    transform: 'translateX(2px)',
              }}
              _active={{
                transform: 'scale(0.98)',
                bg: currentView === item.view ? 'rgba(59, 130, 246, 0.2)' : 'rgba(59, 130, 246, 0.1)',
              }}
              transition="all 0.3s cubic-bezier(0.4, 0, 0.2, 1)"
              onClick={() => handleNavigation(item.view)}
              position="relative"
              overflow="hidden"
            >
                  {/* Active Indicator */}
                  {currentView === item.view && (
              <Box
                position="absolute"
                left={0}
                      top={0}
                bottom={0}
                      width="2px"
                      bg={primaryColor}
                      borderRadius="0 1px 1px 0"
                      boxShadow="0 0 6px rgba(59, 130, 246, 0.5)"
                    />
                  )}
                  
                  <Box
                    p={{ base: 2, md: 1.5 }}
                bg={currentView === item.view ? primaryColor : 'rgba(59, 130, 246, 0.1)'}
                color={currentView === item.view ? 'white' : primaryColor}
                    borderRadius="md"
                _hover={{
                      transform: 'scale(1.05)',
                      boxShadow: currentView === item.view ? '0 3px 10px rgba(59, 130, 246, 0.4)' : '0 2px 6px rgba(59, 130, 246, 0.2)'
                }}
                _active={{
                  transform: 'scale(0.95)',
                }}
                transition="all 0.3s"
                position="relative"
                zIndex={1}
              >
                    <Icon as={item.icon} boxSize={{ base: 5, md: 4 }} />
              </Box>
              {!isSidebarCollapsed && (
                    <VStack align="start" spacing={0.5} flex={1} position="relative" zIndex={1}>
                      <Text fontSize={{ base: 'sm', md: 'xs' }} color={currentView === item.view ? headingColor : bodyTextColor} fontWeight="bold">
                    {item.label}
                  </Text>
                  <Text fontSize={{ base: 'xs', md: 'xs' }} color={mutedTextColor} fontWeight="medium" noOfLines={1}>
                    {item.description}
                  </Text>
                </VStack>
              )}
            </HStack>
        ))}
      </VStack>
          ))}
                </VStack>
              </Box>

      <Divider borderColor={sidebarBorderColor} flexShrink={0} />

      {/* Removed Enhanced User Profile Section */}
    </VStack>
  );

  return (
    <Flex h="100vh" bg="linear(135deg, #3B82F6 0%, #10B981 100%)" position="relative" overflow="hidden">
      {/* Revolutionary Holographic Background Elements */}
      {holographicElements.map((element) => (
        <Box
          key={element.id}
          position="absolute"
          left={`${element.x}%`}
          top={`${element.y}%`}
          opacity={0.03}
          zIndex={0}
          animation={`${holographicFloat} ${5 + Math.random() * 5}s infinite ease-in-out`}
        >
          <Icon
            as={getHolographicIcon(element.type)}
            boxSize={5}
            color="white"
            filter="blur(1px)"
          />
        </Box>
      ))}

      {/* DNA Helix Animation */}
      <Box position="absolute" right="2%" top="20%" opacity={0.05}>
        <VStack spacing={1}>
          {Array.from({ length: 8 }, (_, i) => (
            <Box
              key={i}
              w="1px"
              h="15px"
              bg={primaryColor}
              animation={`${dnaHelix} ${3 + i * 0.2}s infinite linear`}
              style={{ animationDelay: `${i * 0.1}s` }}
            />
          ))}
        </VStack>
      </Box>

      {/* Desktop Sidebar */}
      <Box
        display={{ base: 'none', md: 'block' }}
        w={isSidebarCollapsed ? '3rem' : '14rem'}
        transition="width 0.3s cubic-bezier(0.4, 0, 0.2, 1)"
        flexShrink={0}
        position="relative"
        zIndex={10}
      >
        <SidebarContent />
      </Box>

      {/* Mobile Sidebar */}
      <Drawer isOpen={drawerIsOpen} placement="left" onClose={onDrawerClose} size="xs">
        <DrawerOverlay backdropFilter="blur(10px)" />
        <DrawerContent bg={sidebarBgColor} backdropFilter="blur(20px)">
          <DrawerCloseButton color={bodyTextColor} />
          <DrawerHeader p={4} fontSize="sm" color={headingColor}>Medoli AI - Advanced Healthcare</DrawerHeader>
          <DrawerBody p={0}>
            <SidebarContent />
          </DrawerBody>
        </DrawerContent>
      </Drawer>

      {/* Main Content */}
      <Flex direction="column" flex={1} minW={0} position="relative" zIndex={1} bg={cardBgColor}>
        {/* Enhanced Mobile-Responsive Header */}
        <Box
          bg="linear(135deg, rgba(59, 130, 246, 0.95) 0%, rgba(16, 185, 129, 0.95) 100%)"
          backdropFilter="blur(20px)"
          borderBottom="2px solid rgba(255,255,255,0.2)"
          px={{ base: 3, md: 6 }}
          py={{ base: 3, md: 4 }}
          h={{ base: '4rem', md: '5rem' }}
          position="relative"
          zIndex={20}
          _before={{
            content: '""',
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: 'linear(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(16, 185, 129, 0.1) 100%)',
            zIndex: -1
          }}
        >
          <Flex align="center" justify="space-between" h="100%">
            <HStack spacing={6}>
              <IconButton
                aria-label="Open menu"
                icon={<FiMenu />}
                size={{ base: 'lg', md: 'md' }}
                variant="ghost"
                color="gray.700"
                _hover={{ 
                  bg: 'rgba(255,255,255,0.2)',
                  transform: 'scale(1.05)',
                  boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                }}
                _active={{
                  transform: 'scale(0.95)',
                }}
                display={{ base: 'flex', md: 'none' }}
                onClick={onDrawerOpen}
                transition="all 0.3s"
              />
              {isSidebarCollapsed && (
                <IconButton
                  aria-label="Expand sidebar"
                  icon={<FiMenu />}
                  size="md"
                  variant="ghost"
                  color="gray.700"
                  _hover={{ 
                    bg: 'rgba(255,255,255,0.2)',
                    transform: 'scale(1.05)',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                  }}
                  onClick={() => setIsSidebarCollapsed(false)}
                  transition="all 0.3s"
                />
              )}
              
              {/* Enhanced Mobile-Responsive Biometric Status */}
              <HStack spacing={{ base: 2, md: 4 }} display={{ base: 'none', lg: 'flex' }}>
                <HStack spacing={2} bg="rgba(255,255,255,0.15)" px={{ base: 2, md: 3 }} py={{ base: 1.5, md: 2 }} borderRadius="full" backdropFilter="blur(10px)">
                  <Circle size={{ base: 2, md: 3 }} bg="red.500" animation={`${biometricPulse} 2s infinite ease-in-out`} />
                  <Text fontSize={{ base: 'xs', md: 'sm' }} color="gray.800" fontWeight="bold">
                    {biometricStatus.heartRate.toFixed(0)} BPM
                  </Text>
                </HStack>
                <HStack spacing={2} bg="rgba(255,255,255,0.15)" px={{ base: 2, md: 3 }} py={{ base: 1.5, md: 2 }} borderRadius="full" backdropFilter="blur(10px)">
                  <Circle size={{ base: 2, md: 3 }} bg="blue.500" animation={`${biometricPulse} 2.5s infinite ease-in-out`} />
                  <Text fontSize={{ base: 'xs', md: 'sm' }} color="gray.800" fontWeight="bold">
                    {biometricStatus.oxygen.toFixed(0)}% O₂
                  </Text>
                </HStack>
                <HStack spacing={2} bg="rgba(255,255,255,0.15)" px={{ base: 2, md: 3 }} py={{ base: 1.5, md: 2 }} borderRadius="full" backdropFilter="blur(10px)">
                  <Circle size={{ base: 2, md: 3 }} bg="green.500" animation={`${biometricPulse} 3s infinite ease-in-out`} />
                  <Text fontSize={{ base: 'xs', md: 'sm' }} color="gray.800" fontWeight="bold">
                    {biometricStatus.temperature.toFixed(1)}°F
                  </Text>
                </HStack>
              </HStack>
            </HStack>

            <HStack spacing={4}>
              {/* Enhanced Mobile-Responsive Language Selection */}
              <HStack spacing={2} bg="rgba(255,255,255,0.15)" px={{ base: 2, md: 3 }} py={{ base: 1.5, md: 2 }} borderRadius="full" backdropFilter="blur(10px)">
                <Icon as={FiGlobe} color="gray.700" boxSize={{ base: 3, md: 4 }} />
                <Select
                  size={{ base: 'xs', md: 'sm' }}
                  variant="unstyled"
                  color="gray.800"
                  fontWeight="bold"
                  value="en"
                  onChange={(e) => console.log('Language changed to:', e.target.value)}
                  _hover={{ bg: 'rgba(255,255,255,0.2)' }}
                  sx={{
                    '& option': {
                      bg: 'gray.800',
                      color: 'white'
                    }
                  }}
                >
                  <option value="en">English</option>
                  <option value="hi">हिन्दी</option>
                  <option value="bn">বাংলা</option>
                  <option value="te">తెలుగు</option>
                  <option value="mr">మराठी</option>
                  <option value="ta">தமிழ்</option>
                  <option value="gu">ગુજરાતી</option>
                  <option value="kn">ಕನ್ನಡ</option>
                  <option value="ml">മലയാളം</option>
                  <option value="or">ଓଡ଼ିଆ</option>
                  <option value="pa">ਪੰਜਾਬੀ</option>
                </Select>
              </HStack>

              <IconButton
                aria-label="Search"
                icon={<FiSearch />}
                size={{ base: 'lg', md: 'md' }}
                variant="ghost"
                color="gray.700"
                _hover={{ 
                  bg: 'rgba(255,255,255,0.2)',
                  transform: 'scale(1.05)',
                  boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                }}
                _active={{
                  transform: 'scale(0.95)',
                }}
                transition="all 0.3s"
              />
              <IconButton
                aria-label="Notifications"
                icon={<FiBell />}
                size={{ base: 'lg', md: 'md' }}
                variant="ghost"
                color="gray.700"
                _hover={{ 
                  bg: 'rgba(255,255,255,0.2)',
                  transform: 'scale(1.05)',
                  boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                }}
                _active={{
                  transform: 'scale(0.95)',
                }}
                animation={`${aiGlow} 3s infinite ease-in-out`}
                transition="all 0.3s"
              />
              <Menu placement="bottom-end">
                <MenuButton
                  as={IconButton}
                  aria-label="User menu"
                  icon={<Avatar size={{ base: 'md', md: 'md' }} name={getUserDisplayName()} src={user?.avatar} border="2px solid rgba(255,255,255,0.4)" />}
                  size={{ base: 'lg', md: 'md' }}
                  variant="ghost"
                  _hover={{ 
                    bg: 'rgba(255,255,255,0.2)',
                    transform: 'scale(1.05)',
                    boxShadow: '0 4px 12px rgba(255,255,255,0.3)'
                  }}
                  _active={{
                    transform: 'scale(0.95)',
                  }}
                  transition="all 0.3s"
                />
                <MenuList 
                  bg="rgba(15, 23, 42, 0.98)" 
                  backdropFilter="blur(20px)" 
                  border="2px solid rgba(255,255,255,0.2)"
                  borderRadius="xl"
                  boxShadow="0 25px 50px rgba(0, 0, 0, 0.4), 0 0 0 1px rgba(255,255,255,0.1)"
                  zIndex={1000}
                  py={2}
                  minW="280px"
                  _dark={{
                    bg: "rgba(15, 23, 42, 0.98)",
                    borderColor: "rgba(255,255,255,0.2)"
                  }}
                  _light={{
                    bg: "rgba(15, 23, 42, 0.98)",
                    borderColor: "rgba(255,255,255,0.2)"
                  }}
                >
                  {/* User Info Header */}
                  <Box px={4} py={3} borderBottom="1px solid rgba(255,255,255,0.2)" mb={2}>
                    <HStack spacing={3}>
                      <Avatar 
                        size={{ base: 'md', md: 'md' }} 
                        name={getUserDisplayName()} 
                        src={user?.avatar} 
                        border="2px solid rgba(255,255,255,0.6)"
                        boxShadow="0 4px 12px rgba(255,255,255,0.3)"
                      />
                      <VStack align="start" spacing={1} flex={1}>
                        <Text fontSize="sm" color="white" fontWeight="bold">
                          {getUserDisplayName()}
                        </Text>
                        <Text fontSize="xs" color="rgba(255,255,255,0.8)">
                          {user?.email || 'user@medoli.ai'}
                        </Text>
                        <Badge 
                          colorScheme="green" 
                          variant="solid" 
                          size="sm" 
                          fontSize="xs" 
                          px={2} 
                          py={1} 
                          borderRadius="full"
                        >
                          <Icon as={FiCheckCircle} mr={1} boxSize={2} />
                          Active
                        </Badge>
                      </VStack>
                    </HStack>
                  </Box>

                  {/* Menu Items */}
                  <MenuItem 
                    icon={<FiUser />} 
                    fontSize="sm" 
                    color="white" 
                    fontWeight="semibold"
                    _hover={{ 
                      bg: 'rgba(255,255,255,0.15)',
                      transform: 'translateX(4px)',
                      boxShadow: '0 4px 12px rgba(255,255,255,0.2)'
                    }}
                    borderRadius="lg"
                    mb={1}
                    mx={2}
                    transition="all 0.2s"
                    _focus={{ bg: 'rgba(255,255,255,0.1)' }}
                    _dark={{
                      bg: "transparent",
                      color: "white",
                      _hover: { bg: 'rgba(255,255,255,0.15)' },
                      _focus: { bg: 'rgba(255,255,255,0.1)' }
                    }}
                    _light={{
                      bg: "transparent",
                      color: "white",
                      _hover: { bg: 'rgba(255,255,255,0.15)' },
                      _focus: { bg: 'rgba(255,255,255,0.1)' }
                    }}
                  >
                    <VStack align="start" spacing={0} flex={1}>
                      <Text color="white">AI Profile</Text>
                      <Text fontSize="xs" color="rgba(255,255,255,0.7)">View and edit profile</Text>
                    </VStack>
                  </MenuItem>
                  
                  <MenuItem 
                    icon={<FiBell />} 
                    fontSize="sm" 
                    color="white" 
                    fontWeight="semibold"
                    _hover={{ 
                      bg: 'rgba(255,255,255,0.15)',
                      transform: 'translateX(4px)',
                      boxShadow: '0 4px 12px rgba(255,255,255,0.2)'
                    }}
                    borderRadius="lg"
                    mb={1}
                    mx={2}
                    transition="all 0.2s"
                    _focus={{ bg: 'rgba(255,255,255,0.1)' }}
                    _dark={{
                      bg: "transparent",
                      color: "white",
                      _hover: { bg: 'rgba(255,255,255,0.15)' },
                      _focus: { bg: 'rgba(255,255,255,0.1)' }
                    }}
                    _light={{
                      bg: "transparent",
                      color: "white",
                      _hover: { bg: 'rgba(255,255,255,0.15)' },
                      _focus: { bg: 'rgba(255,255,255,0.1)' }
                    }}
                  >
                    <VStack align="start" spacing={0} flex={1}>
                      <HStack justify="space-between" w="full">
                        <Text color="white">Notifications</Text>
                        <Badge colorScheme="red" variant="solid" size="sm" fontSize="xs">3</Badge>
                      </HStack>
                      <Text fontSize="xs" color="rgba(255,255,255,0.7)">Manage alerts</Text>
                    </VStack>
                  </MenuItem>
                  
                  <MenuItem 
                    icon={<FiSettings />} 
                    fontSize="sm" 
                    color="white" 
                    fontWeight="semibold"
                    _hover={{ 
                      bg: 'rgba(255,255,255,0.15)',
                      transform: 'translateX(4px)',
                      boxShadow: '0 4px 12px rgba(255,255,255,0.2)'
                    }}
                    borderRadius="lg"
                    mb={1}
                    mx={2}
                    transition="all 0.2s"
                    _focus={{ bg: 'rgba(255,255,255,0.1)' }}
                    _dark={{
                      bg: "transparent",
                      color: "white",
                      _hover: { bg: 'rgba(255,255,255,0.15)' },
                      _focus: { bg: 'rgba(255,255,255,0.1)' }
                    }}
                    _light={{
                      bg: "transparent",
                      color: "white",
                      _hover: { bg: 'rgba(255,255,255,0.15)' },
                      _focus: { bg: 'rgba(255,255,255,0.1)' }
                    }}
                  >
                    <VStack align="start" spacing={0} flex={1}>
                      <Text color="white">Settings</Text>
                      <Text fontSize="xs" color="rgba(255,255,255,0.7)">Preferences & security</Text>
                    </VStack>
                  </MenuItem>
                  
                  <MenuItem 
                    icon={<FiShield />} 
                    fontSize="sm" 
                    color="white" 
                    fontWeight="semibold"
                    _hover={{ 
                      bg: 'rgba(255,255,255,0.15)',
                      transform: 'translateX(4px)',
                      boxShadow: '0 4px 12px rgba(255,255,255,0.2)'
                    }}
                    borderRadius="lg"
                    mb={1}
                    mx={2}
                    transition="all 0.2s"
                    _focus={{ bg: 'rgba(255,255,255,0.1)' }}
                    _dark={{
                      bg: "transparent",
                      color: "white",
                      _hover: { bg: 'rgba(255,255,255,0.15)' },
                      _focus: { bg: 'rgba(255,255,255,0.1)' }
                    }}
                    _light={{
                      bg: "transparent",
                      color: "white",
                      _hover: { bg: 'rgba(255,255,255,0.15)' },
                      _focus: { bg: 'rgba(255,255,255,0.1)' }
                    }}
                  >
                    <VStack align="start" spacing={0} flex={1}>
                      <Text color="white">Security</Text>
                      <Text fontSize="xs" color="rgba(255,255,255,0.7)">Privacy & protection</Text>
                    </VStack>
                  </MenuItem>
                  
                  <Divider borderColor="rgba(255,255,255,0.2)" my={2} />
                  
                  {onLogout && (
                    <MenuItem 
                      icon={<FiLogOut />} 
                      fontSize="sm" 
                      onClick={onLogout}
                      color="white"
                      fontWeight="semibold"
                      _hover={{ 
                        bg: 'rgba(239, 68, 68, 0.3)',
                        transform: 'translateX(4px)',
                        boxShadow: '0 4px 12px rgba(239, 68, 68, 0.4)'
                      }}
                      borderRadius="lg"
                      mx={2}
                      transition="all 0.2s"
                      _focus={{ bg: 'rgba(239, 68, 68, 0.25)' }}
                      _dark={{
                        bg: "transparent",
                        color: "white",
                        _hover: { bg: 'rgba(239, 68, 68, 0.3)' },
                        _focus: { bg: 'rgba(239, 68, 68, 0.25)' }
                      }}
                      _light={{
                        bg: "transparent",
                        color: "white",
                        _hover: { bg: 'rgba(239, 68, 68, 0.3)' },
                        _focus: { bg: 'rgba(239, 68, 68, 0.25)' }
                      }}
                    >
                      <VStack align="start" spacing={0} flex={1}>
                        <Text color="white">Secure Logout</Text>
                        <Text fontSize="xs" color="rgba(255,255,255,0.7)">Sign out safely</Text>
                      </VStack>
                    </MenuItem>
                  )}
                </MenuList>
              </Menu>
            </HStack>
          </Flex>
        </Box>

        {/* Enhanced Mobile-Responsive Page Content */}
        <Box flex={1} overflowY="auto" p={{ base: 3, md: 4 }}>
          {children}
        </Box>
      </Flex>

      {/* Floating Action Button for Quick Conversation Access */}
      <Box
        position="fixed"
        bottom={{ base: 4, md: 6 }}
        right={{ base: 4, md: 6 }}
        zIndex={1000}
      >
        <Menu placement="top-end">
          <MenuButton
            as={IconButton}
            aria-label="Quick conversation access"
            icon={<FaComments />}
            size="lg"
            colorScheme="teal"
            bg="linear(135deg, #14B8A6 0%, #0D9488 100%)"
            color="white"
            borderRadius="full"
            boxShadow="0 8px 25px rgba(20, 184, 166, 0.4)"
            _hover={{
              transform: 'scale(1.1)',
              boxShadow: '0 12px 35px rgba(20, 184, 166, 0.6)',
              bg: 'linear(135deg, #0D9488 0%, #14B8A6 100%)'
            }}
            _active={{
              transform: 'scale(0.95)',
              boxShadow: '0 4px 15px rgba(20, 184, 166, 0.3)'
            }}
            animation={`${biometricPulse} 3s infinite ease-in-out`}
            transition="all 0.3s cubic-bezier(0.4, 0, 0.2, 1)"
          />
          <MenuList
            bg="rgba(20, 184, 166, 0.95)"
            backdropFilter="blur(20px)"
            border="1px solid rgba(255,255,255,0.2)"
            borderRadius="xl"
            boxShadow="0 20px 40px rgba(0,0,0,0.2)"
            py={2}
            minW="200px"
          >
            <MenuGroup title="Quick Access" color="white" fontSize="sm" fontWeight="bold">
              {/* Removed AI Chat (realTimeConversation) quick access */}
              <MenuItem
                icon={<Icon as={FaUserFriends} color="white" />}
                onClick={() => onNavigate && onNavigate('humanAgentConversation')}
                bg="transparent"
                color="white"
                _hover={{
                  bg: 'rgba(255,255,255,0.15)',
                  transform: 'translateX(4px)'
                }}
                borderRadius="lg"
                mx={2}
                transition="all 0.2s"
              >
                <VStack align="start" spacing={0} flex={1}>
                  <Text color="white" fontWeight="semibold">Human Agent</Text>
                  <Text fontSize="xs" color="rgba(255,255,255,0.8)">Connect with specialists</Text>
                </VStack>
              </MenuItem>
            </MenuGroup>
          </MenuList>
        </Menu>
      </Box>
    </Flex>
  );
};

export default Layout; 
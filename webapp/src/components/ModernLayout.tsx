import React, { useState, useEffect } from 'react';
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
  Badge,
  Button,
  Tooltip,
  useBreakpointValue,
  Container,
  Heading,
  Image,
  Link,
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  useToast,
} from '@chakra-ui/react';
import { motion, AnimatePresence } from 'framer-motion';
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
  FiChevronRight,
  FiChevronDown,
  FiSun,
  FiMoon,
  FiGrid,
  FiLayers,
  FiTrendingUp,
  FiUsers,
  FiBookOpen,
  FiZap,
  FiTarget,
  FiAward,
  FiClock,
  FiMapPin,
  FiMail,
  FiPhone,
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
  FaHandshake,
} from 'react-icons/fa';

const MotionBox = motion(Box);
const MotionFlex = motion(Flex);

interface ModernLayoutProps {
  children: React.ReactNode;
  user?: { name?: string; avatar?: string; fullName?: string; email?: string; role?: string } | null;
  onLogout?: () => void;
  onNavigate?: (view: 'dashboard' | 'symptom' | 'medicalReports' | 'medicalTools' | 'aiPredictor' | 'holographicDoctor' | 'humanAgentConversation' | 'aiVoiceDoctor' | 'digitalTwin' | 'genomicsAI' | 'aiMentalHealthTherapist' | 'arVrMedicalTraining' | 'blockchainHealthRecords' | 'familyHealthManagement' | 'healthGamification' | 'globalHealthIntelligence' | 'autonomousDiagnosticAI' | 'enhancedMultimodalAI' | 'iotDashboard') => void;
  currentView?: string;
  title?: string;
  subtitle?: string;
  breadcrumbs?: Array<{ label: string; href?: string }>;
  showSidebar?: boolean;
  showHeader?: boolean;
  showFooter?: boolean;
}

const navigationItems = [
  {
    label: 'Dashboard',
    icon: FiHome,
    href: 'dashboard',
    badge: null,
  },
  {
    label: 'Symptom Analysis',
    icon: FaStethoscope,
    href: 'symptom',
    badge: 'AI',
  },
  {
    label: 'Medical Reports',
    icon: FaFileAlt,
    href: 'medicalReports',
    badge: null,
  },
  {
    label: 'AI Health Predictor',
    icon: FaBrain,
    href: 'aiPredictor',
    badge: 'ML',
  },
  {
    label: 'Holographic Doctor',
    icon: FaRobot,
    href: 'holographicDoctor',
    badge: 'AR',
  },
  {
    label: 'Voice Consultation',
    icon: FaMicrophone,
    href: 'aiVoiceDoctor',
    badge: 'Voice',
  },
  {
    label: 'Medical Tools',
    icon: FaCalculator,
    href: 'medicalTools',
    badge: null,
  },
  {
    label: 'Digital Health Twin',
    icon: FaUserFriends,
    href: 'digitalTwin',
    badge: '3D',
  },
  {
    label: 'Genomics AI',
    icon: FaDna,
    href: 'genomicsAI',
    badge: 'DNA',
  },
  {
    label: 'Mental Health AI',
    icon: FaHeart,
    href: 'aiMentalHealthTherapist',
    badge: 'AI',
  },
  {
    label: 'AR/VR Training',
    icon: FaVideo,
    href: 'arVrMedicalTraining',
    badge: 'VR',
  },
  {
    label: 'Blockchain Records',
    icon: FaShieldAlt,
    href: 'blockchainHealthRecords',
    badge: 'Blockchain',
  },
  {
    label: 'Family Health',
    icon: FaUserFriends,
    href: 'familyHealthManagement',
    badge: null,
  },
  {
    label: 'Health Gamification',
    icon: FiAward,
    href: 'healthGamification',
    badge: 'Game',
  },
  {
    label: 'Global Health Intelligence',
    icon: FiGlobe,
    href: 'globalHealthIntelligence',
    badge: 'Global',
  },
  {
    label: 'Autonomous Diagnostic AI',
    icon: FaBrain,
    href: 'autonomousDiagnosticAI',
    badge: 'Auto',
  },
  {
    label: 'Enhanced Multimodal AI',
    icon: FaImage,
    href: 'enhancedMultimodalAI',
    badge: 'Multi',
  },
  {
    label: 'IoT Dashboard',
    icon: FaMicrochip,
    href: 'iotDashboard',
    badge: 'IoT',
  },
];

const quickActions = [
  { label: 'Emergency Contact', icon: FaAmbulance, color: 'red.500' },
  { label: 'Book Appointment', icon: FiCalendar, color: 'blue.500' },
  { label: 'View Reports', icon: FaFileAlt, color: 'green.500' },
  { label: 'AI Consultation', icon: FaRobot, color: 'purple.500' },
];

export const ModernLayout: React.FC<ModernLayoutProps> = ({
  children,
  user,
  onLogout,
  onNavigate,
  currentView = 'dashboard',
  title,
  subtitle,
  breadcrumbs = [],
  showSidebar = true,
  showHeader = true,
  showFooter = true,
}) => {
  const { colorMode, toggleColorMode } = useColorMode();
  const { isOpen, onOpen, onClose } = useDisclosure();
  const toast = useToast();
  
  const bgColor = useColorModeValue('gray.50', 'gray.900');
  const sidebarBg = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedTextColor = useColorModeValue('gray.600', 'gray.400');
  
  const isMobile = useBreakpointValue({ base: true, md: false });
  const sidebarWidth = useBreakpointValue({ base: '100%', md: '280px' });

  const [notifications, setNotifications] = useState([
    { id: 1, message: 'New health report available', type: 'info', read: false },
    { id: 2, message: 'AI analysis completed', type: 'success', read: false },
  ]);

  const unreadCount = notifications.filter(n => !n.read).length;

  const handleNavigation = (href: string) => {
    onNavigate?.(href as any);
    if (isMobile) {
      onClose();
    }
  };

  const handleLogout = () => {
    onLogout?.();
    toast({
      title: 'Logged out successfully',
      description: 'You have been logged out of your account.',
      status: 'info',
      duration: 3000,
      isClosable: true,
    });
  };

  const getUserDisplayName = () => {
    return user?.fullName || user?.name || 'User';
  };

  const getUserRole = () => {
    return user?.role || 'Patient';
  };

  const SidebarContent = () => (
    <VStack spacing={0} h="full" align="stretch">
      {/* Logo and Brand */}
      <Box p={6} borderBottom="1px solid" borderColor={borderColor}>
        <HStack spacing={3}>
          <Box
            p={2}
            borderRadius="lg"
            bg="brand.500"
            color="white"
            className="animate-medical-glow"
          >
            <Icon as={FaHospital} boxSize={6} />
          </Box>
          <VStack align="flex-start" spacing={0}>
            <Text fontSize="lg" fontWeight="bold" color={textColor}>
              Medoli AI
            </Text>
            <Text fontSize="xs" color={mutedTextColor}>
              Healthcare Assistant
            </Text>
          </VStack>
        </HStack>
      </Box>

      {/* User Profile */}
      {user && (
        <Box p={4} borderBottom="1px solid" borderColor={borderColor}>
          <HStack spacing={3}>
            <Avatar
              size="md"
              src={user.avatar}
              name={getUserDisplayName()}
              bg="brand.500"
              className="hover-scale"
            />
            <VStack align="flex-start" spacing={0} flex={1}>
              <Text fontSize="sm" fontWeight="semibold" color={textColor}>
                {getUserDisplayName()}
              </Text>
              <Text fontSize="xs" color={mutedTextColor}>
                {getUserRole()}
              </Text>
            </VStack>
          </HStack>
        </Box>
      )}

      {/* Navigation */}
      <VStack spacing={1} p={4} flex={1} overflowY="auto">
        {navigationItems.map((item) => {
          const isActive = currentView === item.href;
          const IconComponent = item.icon;
          
          return (
            <MotionBox
              key={item.href}
              w="full"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.3 }}
            >
              <Button
                w="full"
                justifyContent="flex-start"
                variant={isActive ? 'solid' : 'ghost'}
                colorScheme={isActive ? 'brand' : 'gray'}
                leftIcon={<Icon as={IconComponent} boxSize={4} />}
                rightIcon={item.badge ? (
                  <Badge size="sm" variant="subtle" colorScheme="brand">
                    {item.badge}
                  </Badge>
                ) : undefined}
                onClick={() => handleNavigation(item.href)}
                className="hover-lift"
                h="48px"
                borderRadius="lg"
                mb={1}
              >
                <Text fontSize="sm">{item.label}</Text>
              </Button>
            </MotionBox>
          );
        })}
      </VStack>

      {/* Quick Actions */}
      <Box p={4} borderTop="1px solid" borderColor={borderColor}>
        <Text fontSize="sm" fontWeight="semibold" color={textColor} mb={3}>
          Quick Actions
        </Text>
        <VStack spacing={2}>
          {quickActions.map((action, index) => (
            <Button
              key={index}
              w="full"
              size="sm"
              variant="outline"
              leftIcon={<Icon as={action.icon} color={action.color} />}
              className="hover-lift"
              borderRadius="lg"
            >
              {action.label}
            </Button>
          ))}
        </VStack>
      </Box>
    </VStack>
  );

  return (
    <Flex h="100vh" bg={bgColor}>
      {/* Sidebar */}
      {showSidebar && (
        <>
          {/* Desktop Sidebar */}
          <Box
            display={{ base: 'none', md: 'block' }}
            w={sidebarWidth}
            bg={sidebarBg}
            borderRight="1px solid"
            borderColor={borderColor}
            boxShadow="lg"
            zIndex={10}
          >
            <SidebarContent />
          </Box>

          {/* Mobile Drawer */}
          <Drawer isOpen={isOpen} placement="left" onClose={onClose} size="full">
            <DrawerOverlay />
            <DrawerContent>
              <DrawerCloseButton />
              <DrawerHeader borderBottom="1px solid" borderColor={borderColor}>
                Medoli AI
              </DrawerHeader>
              <DrawerBody p={0}>
                <SidebarContent />
              </DrawerBody>
            </DrawerContent>
          </Drawer>
        </>
      )}

      {/* Main Content */}
      <Flex direction="column" flex={1} overflow="hidden">
        {/* Header */}
        {showHeader && (
          <MotionBox
            as="header"
            bg={sidebarBg}
            borderBottom="1px solid"
            borderColor={borderColor}
            px={6}
            py={4}
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            <Flex justify="space-between" align="center">
              {/* Left Section */}
              <HStack spacing={4}>
                {isMobile && showSidebar && (
                  <IconButton
                    aria-label="Open menu"
                    icon={<Icon as={FiMenu} />}
                    variant="ghost"
                    onClick={onOpen}
                    size="md"
                  />
                )}
                
                <VStack align="flex-start" spacing={0}>
                  {title && (
                    <Heading size="md" color={textColor}>
                      {title}
                    </Heading>
                  )}
                  {subtitle && (
                    <Text fontSize="sm" color={mutedTextColor}>
                      {subtitle}
                    </Text>
                  )}
                </VStack>
              </HStack>

              {/* Right Section */}
              <HStack spacing={3}>
                {/* Notifications */}
                <Menu>
                  <MenuButton
                    as={IconButton}
                    aria-label="Notifications"
                    icon={
                      <Box position="relative">
                        <Icon as={FiBell} boxSize={5} />
                        {unreadCount > 0 && (
                          <Badge
                            position="absolute"
                            top="-8px"
                            right="-8px"
                            colorScheme="red"
                            size="sm"
                            borderRadius="full"
                            minW="18px"
                            h="18px"
                            fontSize="xs"
                          >
                            {unreadCount}
                          </Badge>
                        )}
                      </Box>
                    }
                    variant="ghost"
                    size="md"
                  />
                  <MenuList>
                    <MenuGroup title="Notifications">
                      {notifications.map((notification) => (
                        <MenuItem key={notification.id}>
                          <VStack align="flex-start" spacing={0}>
                            <Text fontSize="sm">{notification.message}</Text>
                            <Text fontSize="xs" color={mutedTextColor}>
                              Just now
                            </Text>
                          </VStack>
                        </MenuItem>
                      ))}
                    </MenuGroup>
                  </MenuList>
                </Menu>

                {/* Color Mode Toggle */}
                <IconButton
                  aria-label="Toggle color mode"
                  icon={<Icon as={colorMode === 'light' ? FiMoon : FiSun} />}
                  variant="ghost"
                  onClick={toggleColorMode}
                  size="md"
                />

                {/* User Menu */}
                <Menu>
                  <MenuButton
                    as={Button}
                    variant="ghost"
                    rightIcon={<Icon as={FiChevronDown} />}
                    leftIcon={
                      <Avatar
                        size="sm"
                        src={user?.avatar}
                        name={getUserDisplayName()}
                        bg="brand.500"
                      />
                    }
                    className="hover-lift"
                  >
                    <VStack align="flex-start" spacing={0}>
                      <Text fontSize="sm" fontWeight="medium">
                        {getUserDisplayName()}
                      </Text>
                      <Text fontSize="xs" color={mutedTextColor}>
                        {getUserRole()}
                      </Text>
                    </VStack>
                  </MenuButton>
                  <MenuList>
                    <MenuGroup title="Profile">
                      <MenuItem icon={<Icon as={FiUser} />}>
                        My Profile
                      </MenuItem>
                      <MenuItem icon={<Icon as={FiSettings} />}>
                        Settings
                      </MenuItem>
                    </MenuGroup>
                    <MenuGroup title="Account">
                      <MenuItem icon={<Icon as={FiHelpCircle} />}>
                        Help & Support
                      </MenuItem>
                      <MenuItem icon={<Icon as={FiLogOut} />} onClick={handleLogout}>
                        Logout
                      </MenuItem>
                    </MenuGroup>
                  </MenuList>
                </Menu>
              </HStack>
            </Flex>

            {/* Breadcrumbs */}
            {breadcrumbs.length > 0 && (
              <Box mt={4}>
                <Breadcrumb
                  spacing="8px"
                  separator={<Icon as={FiChevronRight} color={mutedTextColor} />}
                >
                  {breadcrumbs.map((crumb, index) => (
                    <BreadcrumbItem key={index}>
                      <BreadcrumbLink
                        href={crumb.href}
                        color={index === breadcrumbs.length - 1 ? textColor : mutedTextColor}
                        fontSize="sm"
                      >
                        {crumb.label}
                      </BreadcrumbLink>
                    </BreadcrumbItem>
                  ))}
                </Breadcrumb>
              </Box>
            )}
          </MotionBox>
        )}

        {/* Main Content Area */}
        <Box flex={1} overflow="auto" p={6}>
          <AnimatePresence mode="wait">
            <MotionBox
              key={currentView}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
            >
              {children}
            </MotionBox>
          </AnimatePresence>
        </Box>

        {/* Footer */}
        {showFooter && (
          <MotionBox
            as="footer"
            bg={sidebarBg}
            borderTop="1px solid"
            borderColor={borderColor}
            px={6}
            py={4}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3 }}
          >
            <Flex justify="space-between" align="center">
              <Text fontSize="sm" color={mutedTextColor}>
                © 2024 Medoli AI. All rights reserved.
              </Text>
              <HStack spacing={4}>
                <Link fontSize="sm" color={mutedTextColor} _hover={{ color: 'brand.500' }}>
                  Privacy Policy
                </Link>
                <Link fontSize="sm" color={mutedTextColor} _hover={{ color: 'brand.500' }}>
                  Terms of Service
                </Link>
                <Link fontSize="sm" color={mutedTextColor} _hover={{ color: 'brand.500' }}>
                  Support
                </Link>
              </HStack>
            </Flex>
          </MotionBox>
        )}
      </Flex>
    </Flex>
  );
};

export default ModernLayout; 
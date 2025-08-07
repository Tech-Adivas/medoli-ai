import React from 'react';
import {
  Box,
  Flex,
  VStack,
  HStack,
  Text,
  Heading,
  Button,
  IconButton,
  useColorModeValue,
  Divider,
  Avatar,
  Badge,
  useDisclosure,
  Drawer,
  DrawerBody,
  DrawerHeader,
  DrawerOverlay,
  DrawerContent,
  DrawerCloseButton,
  List,
  ListItem,
  ListIcon,
  useToast,
  Container,
  Icon,
  Tooltip,
} from '@chakra-ui/react';
import {
  FiHome,
  FiDatabase,
  FiGlobe,
  FiUsers,
  FiMenu,
  FiX,
  FiArrowLeft,
  FiSettings,
  FiBell,
  FiUser,
  FiLogOut,
  FiActivity,
  FiShield,
  FiHeart,
  FiTrendingUp,
  FiZap,
} from 'react-icons/fi';
import { motion } from 'framer-motion';

interface AppLayoutProps {
  children: React.ReactNode;
  title: string;
  subtitle?: string;
  onBackToDashboard?: () => void;
  currentView?: string;
  user?: any;
  onLogout?: () => void;
}

const MotionBox = motion(Box);

const AppLayout: React.FC<AppLayoutProps> = ({
  children,
  title,
  subtitle,
  onBackToDashboard,
  currentView = '',
  user,
  onLogout,
}) => {
  const { isOpen, onOpen, onClose } = useDisclosure();
  const toast = useToast();
  
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'white');
  const mutedText = useColorModeValue('gray.600', 'gray.400');
  const primaryColor = useColorModeValue('blue.500', 'blue.300');
  const accentColor = useColorModeValue('purple.500', 'purple.300');

  const navigationItems = [
    {
      title: 'Dashboard',
      icon: FiHome,
      path: 'dashboard',
      color: 'blue',
      description: 'Main dashboard'
    },
    {
      title: 'PS4: Advanced RAG',
      icon: FiDatabase,
      path: 'ps4AdvancedRAG',
      color: 'blue',
      description: 'Medical Knowledge Retrieval'
    },
    {
      title: 'PS5: Multilingual Docs',
      icon: FiGlobe,
      path: 'ps5MultilingualDocs',
      color: 'purple',
      description: 'Document Processing & Analysis'
    },
    {
      title: 'PS6: Speaker ID',
      icon: FiUsers,
      path: 'ps6SpeakerIdentification',
      color: 'teal',
      description: 'Audio & Speaker Analysis'
    },
  ];

  const handleNavigation = (path: string) => {
    if (path === 'dashboard' && onBackToDashboard) {
      onBackToDashboard();
    } else {
      // Handle other navigation
      toast({
        title: 'Navigation',
        description: `Navigating to ${path}`,
        status: 'info',
        duration: 2000,
        isClosable: true,
      });
    }
    onClose();
  };

  const handleLogout = () => {
    if (onLogout) {
      onLogout();
      toast({
        title: 'Logged out',
        description: 'Successfully logged out',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    }
  };

  return (
    <Box minH="100vh" bg={useColorModeValue('gray.50', 'gray.900')}>
      {/* Header */}
      <Box
        as="header"
        bg={useColorModeValue('rgba(255, 255, 255, 0.95)', 'rgba(26, 32, 44, 0.95)')}
        borderBottom="1px"
        borderColor={borderColor}
        position="sticky"
        top={0}
        zIndex={10}
        backdropFilter="blur(10px)"
      >
        <Container maxW="7xl" px={4}>
          <Flex justify="space-between" align="center" py={4}>
            {/* Left Section */}
            <HStack spacing={4}>
              <IconButton
                aria-label="Open menu"
                icon={<Icon as={FiMenu} />}
                variant="ghost"
                onClick={onOpen}
                display={{ base: 'flex', lg: 'none' }}
              />
              
              <HStack spacing={3}>
                <Box
                  w={8}
                  h={8}
                  bgGradient="linear(to-r, blue.400, purple.500)"
                  borderRadius="lg"
                  display="flex"
                  alignItems="center"
                  justifyContent="center"
                >
                  <Icon as={FiZap} color="white" boxSize={4} />
                </Box>
                <VStack spacing={0} align="start">
                  <Heading size="sm" color={textColor}>
                    Medoli AI
                  </Heading>
                  <Text fontSize="xs" color={mutedText}>
                    Advanced Healthcare Platform
                  </Text>
                </VStack>
              </HStack>
            </HStack>

            {/* Center Section - Page Title */}
            <VStack spacing={0} display={{ base: 'none', md: 'flex' }}>
              <Heading size="md" color={textColor}>
                {title}
              </Heading>
              {subtitle && (
                <Text fontSize="sm" color={mutedText}>
                  {subtitle}
                </Text>
              )}
            </VStack>

            {/* Right Section */}
            <HStack spacing={3}>
              <Tooltip label="Notifications">
                <IconButton
                  aria-label="Notifications"
                  icon={<Icon as={FiBell} />}
                  variant="ghost"
                  size="sm"
                />
              </Tooltip>
              
              <Tooltip label="Settings">
                <IconButton
                  aria-label="Settings"
                  icon={<Icon as={FiSettings} />}
                  variant="ghost"
                  size="sm"
                />
              </Tooltip>

              <Divider orientation="vertical" h={6} />

              <HStack spacing={2}>
                <Avatar
                  size="sm"
                  name={user?.name || user?.fullName || 'User'}
                  src={user?.avatar}
                  bgGradient="linear(to-r, blue.400, purple.500)"
                />
                <VStack spacing={0} align="start" display={{ base: 'none', lg: 'flex' }}>
                  <Text fontSize="sm" fontWeight="medium" color={textColor}>
                    {user?.name || user?.fullName || 'User'}
                  </Text>
                  <Text fontSize="xs" color={mutedText}>
                    {user?.role || 'Healthcare Professional'}
                  </Text>
                </VStack>
              </HStack>

              <Tooltip label="Logout">
                <IconButton
                  aria-label="Logout"
                  icon={<Icon as={FiLogOut} />}
                  variant="ghost"
                  size="sm"
                  onClick={handleLogout}
                />
              </Tooltip>
            </HStack>
          </Flex>
        </Container>
      </Box>

      {/* Main Content */}
      <Flex>
        {/* Sidebar - Desktop */}
        <Box
          as="aside"
          w="280px"
          bg={bgColor}
          borderRight="1px"
          borderColor={borderColor}
          display={{ base: 'none', lg: 'block' }}
          position="sticky"
          top="73px"
          h="calc(100vh - 73px)"
          overflowY="auto"
        >
          <VStack spacing={0} p={4}>
            {/* Back to Dashboard Button */}
            {onBackToDashboard && (
              <Button
                leftIcon={<Icon as={FiArrowLeft} />}
                variant="outline"
                colorScheme="blue"
                size="sm"
                w="full"
                mb={4}
                onClick={onBackToDashboard}
                _hover={{
                  bg: useColorModeValue('blue.50', 'blue.900'),
                  transform: 'translateY(-1px)',
                }}
                transition="all 0.2s"
              >
                Back to Dashboard
              </Button>
            )}

            {/* Navigation Items */}
            <VStack spacing={2} w="full">
              {navigationItems.map((item) => (
                <MotionBox
                  key={item.path}
                  w="full"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                >
                  <Button
                    leftIcon={<Icon as={item.icon} />}
                    variant={currentView === item.path ? 'solid' : 'ghost'}
                    colorScheme={item.color as any}
                    size="md"
                    w="full"
                    justifyContent="start"
                    onClick={() => handleNavigation(item.path)}
                    position="relative"
                    overflow="hidden"
                    _before={{
                      content: '""',
                      position: 'absolute',
                      top: 0,
                      left: 0,
                      right: 0,
                      bottom: 0,
                      bg: currentView === item.path 
                        ? `${item.color}.100` 
                        : 'transparent',
                      opacity: 0,
                      transition: 'opacity 0.2s',
                    }}
                    _hover={{
                      _before: { opacity: 1 },
                      transform: 'translateY(-1px)',
                    }}
                    transition="all 0.2s"
                  >
                    <VStack spacing={0} align="start" flex={1}>
                      <Text fontWeight="medium">{item.title}</Text>
                      <Text fontSize="xs" color={mutedText}>
                        {item.description}
                      </Text>
                    </VStack>
                    {currentView === item.path && (
                      <Badge
                        colorScheme={item.color as any}
                        variant="solid"
                        size="sm"
                        position="absolute"
                        right={2}
                      >
                        Active
                      </Badge>
                    )}
                  </Button>
                </MotionBox>
              ))}
            </VStack>

            {/* Quick Stats */}
            <Box w="full" mt={6} p={4} bg={useColorModeValue('gray.50', 'gray.700')} borderRadius="lg">
              <Text fontSize="sm" fontWeight="medium" color={textColor} mb={3}>
                Quick Stats
              </Text>
              <VStack spacing={2} align="start">
                <HStack justify="space-between" w="full">
                  <Text fontSize="xs" color={mutedText}>Services Active</Text>
                  <Badge colorScheme="green" variant="subtle">3/3</Badge>
                </HStack>
                <HStack justify="space-between" w="full">
                  <Text fontSize="xs" color={mutedText}>Processing Queue</Text>
                  <Badge colorScheme="blue" variant="subtle">0</Badge>
                </HStack>
                <HStack justify="space-between" w="full">
                  <Text fontSize="xs" color={mutedText}>System Health</Text>
                  <Badge colorScheme="green" variant="subtle">Healthy</Badge>
                </HStack>
              </VStack>
            </Box>
          </VStack>
        </Box>

        {/* Main Content Area */}
        <Box flex={1} minH="calc(100vh - 73px)">
          <Container maxW="7xl" px={4} py={6}>
            {children}
          </Container>
        </Box>
      </Flex>

      {/* Mobile Drawer */}
      <Drawer isOpen={isOpen} placement="left" onClose={onClose}>
        <DrawerOverlay />
        <DrawerContent>
          <DrawerCloseButton />
          <DrawerHeader borderBottomWidth="1px">
            <HStack spacing={3}>
              <Box
                w={8}
                h={8}
                bgGradient="linear(to-r, blue.400, purple.500)"
                borderRadius="lg"
                display="flex"
                alignItems="center"
                justifyContent="center"
              >
                <Icon as={FiZap} color="white" boxSize={4} />
              </Box>
              <VStack spacing={0} align="start">
                <Heading size="sm">Medoli AI</Heading>
                <Text fontSize="xs" color={mutedText}>
                  Advanced Healthcare Platform
                </Text>
              </VStack>
            </HStack>
          </DrawerHeader>
          <DrawerBody p={0}>
            <VStack spacing={0} p={4}>
              {/* Back to Dashboard Button */}
              {onBackToDashboard && (
                <Button
                  leftIcon={<Icon as={FiArrowLeft} />}
                  variant="outline"
                  colorScheme="blue"
                  size="sm"
                  w="full"
                  mb={4}
                  onClick={onBackToDashboard}
                >
                  Back to Dashboard
                </Button>
              )}

              {/* Navigation Items */}
              <VStack spacing={2} w="full">
                {navigationItems.map((item) => (
                  <Button
                    key={item.path}
                    leftIcon={<Icon as={item.icon} />}
                    variant={currentView === item.path ? 'solid' : 'ghost'}
                    colorScheme={item.color as any}
                    size="md"
                    w="full"
                    justifyContent="start"
                    onClick={() => handleNavigation(item.path)}
                  >
                    <VStack spacing={0} align="start" flex={1}>
                      <Text fontWeight="medium">{item.title}</Text>
                      <Text fontSize="xs" color={mutedText}>
                        {item.description}
                      </Text>
                    </VStack>
                  </Button>
                ))}
              </VStack>
            </VStack>
          </DrawerBody>
        </DrawerContent>
      </Drawer>

      {/* Footer */}
      <Box
        as="footer"
        bg={bgColor}
        borderTop="1px"
        borderColor={borderColor}
        py={4}
        mt="auto"
      >
        <Container maxW="7xl" px={4}>
          <Flex justify="space-between" align="center">
            <Text fontSize="sm" color={mutedText}>
              © 2024 Medoli AI. Advanced Healthcare Platform.
            </Text>
            <HStack spacing={4}>
              <Text fontSize="sm" color={mutedText}>
                Version 2.0.0
              </Text>
              <HStack spacing={2}>
                <Icon as={FiActivity} color="green.400" />
                <Text fontSize="sm" color="green.400" fontWeight="medium">
                  System Online
                </Text>
              </HStack>
            </HStack>
          </Flex>
        </Container>
      </Box>
    </Box>
  );
};

export default AppLayout; 
import React from 'react';
import {
  Box,
  Button,
  Card,
  CardBody,
  CardHeader,
  Text,
  Badge,
  Progress,
  VStack,
  HStack,
  Icon,
  useColorModeValue,
  Flex,
  Heading,
  Divider,
  Avatar,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Input,
  Textarea,
  Select,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  useDisclosure,
  Tooltip,
  CircularProgress,
  CircularProgressLabel,
  SimpleGrid,
  Grid,
  GridItem,
  FormControl,
  FormLabel,
  FormErrorMessage,
} from '@chakra-ui/react';
import {
  FiActivity,
  FiHeart,
  FiTrendingUp,
  FiTrendingDown,
  FiCheckCircle,
  FiAlertCircle,
  FiUser,
  FiFileText,
  FiShield,
  FiBell,
  FiSettings,
  FiHelpCircle,
  FiBarChart,
  FiGlobe,
  FiTarget,
  FiZap,
  FiCpu,
  FiDatabase,
  FiEye,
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

// Medical Status Card Component
export const MedicalStatusCard: React.FC<{
  title: string;
  value: string | number;
  status: 'healthy' | 'warning' | 'critical' | 'normal';
  icon: React.ReactElement;
  trend?: 'up' | 'down' | 'stable';
  change?: string;
}> = ({ title, value, status, icon, trend, change }) => {
  const statusColors = {
    healthy: { bg: 'health.50', color: 'health.700', border: 'health.200' },
    warning: { bg: 'warning.50', color: 'warning.700', border: 'warning.200' },
    critical: { bg: 'error.50', color: 'error.700', border: 'error.200' },
    normal: { bg: 'gray.50', color: 'gray.700', border: 'gray.200' },
  };

  const colors = statusColors[status];

  return (
    <Card
      variant="elevated"
      className="medical-card hover-lift"
      borderColor={colors.border}
      bg={colors.bg}
    >
      <CardBody>
        <HStack justify="space-between" align="flex-start">
          <VStack align="flex-start" spacing={2}>
            <HStack>
              {icon}
              <Text fontSize="sm" color={colors.color} fontWeight="medium">
                {title}
              </Text>
            </HStack>
            <Text fontSize="2xl" fontWeight="bold" color={colors.color}>
              {value}
            </Text>
            {trend && change && (
              <HStack>
                <Stat>
                  <StatArrow
                    type={trend === 'up' ? 'increase' : 'decrease'}
                    color={trend === 'up' ? 'health.500' : 'error.500'}
                  />
                </Stat>
                <Text fontSize="sm" color="gray.600">
                  {change}
                </Text>
              </HStack>
            )}
          </VStack>
          <Badge
            variant={status === 'healthy' ? 'health-success' : status === 'warning' ? 'medical-warning' : 'medical-error'}
            size="sm"
          >
            {status}
          </Badge>
        </HStack>
      </CardBody>
    </Card>
  );
};

// Enhanced Medical Dashboard Card
export const MedicalDashboardCard: React.FC<{
  title: string;
  subtitle?: string;
  icon: React.ReactElement;
  children: React.ReactNode;
  variant?: 'default' | 'highlight' | 'emergency';
  onClick?: () => void;
}> = ({ title, subtitle, icon, children, variant = 'default', onClick }) => {
  const cardVariants = {
    default: {
      bg: 'white',
      borderColor: 'gray.200',
      _hover: { borderColor: 'brand.300' },
    },
    highlight: {
      bg: 'brand.50',
      borderColor: 'brand.200',
      _hover: { borderColor: 'brand.400' },
    },
    emergency: {
      bg: 'error.50',
      borderColor: 'error.200',
      _hover: { borderColor: 'error.400' },
    },
  };

  const variantStyle = cardVariants[variant];

  return (
    <Card
      variant="elevated"
      className="medical-card hover-lift"
      cursor={onClick ? 'pointer' : 'default'}
      onClick={onClick}
      {...variantStyle}
    >
      <CardHeader pb={2}>
        <HStack justify="space-between">
          <HStack>
            <Box
              p={2}
              borderRadius="lg"
              bg={variant === 'highlight' ? 'brand.100' : variant === 'emergency' ? 'error.100' : 'gray.100'}
              color={variant === 'highlight' ? 'brand.600' : variant === 'emergency' ? 'error.600' : 'gray.600'}
            >
              {icon}
            </Box>
            <VStack align="flex-start" spacing={0}>
              <Text fontWeight="semibold" fontSize="lg">
                {title}
              </Text>
              {subtitle && (
                <Text fontSize="sm" color="gray.500">
                  {subtitle}
                </Text>
              )}
            </VStack>
          </HStack>
        </HStack>
      </CardHeader>
      <CardBody pt={0}>
        {children}
      </CardBody>
    </Card>
  );
};

// Professional Medical Button
export const MedicalButton: React.FC<{
  children: React.ReactNode;
  variant?: 'primary' | 'secondary' | 'health' | 'emergency' | 'outline';
  size?: 'sm' | 'md' | 'lg';
  leftIcon?: React.ReactElement;
  rightIcon?: React.ReactElement;
  isLoading?: boolean;
  onClick?: () => void;
}> = ({ children, variant = 'primary', size = 'md', leftIcon, rightIcon, isLoading, onClick }) => {
  const buttonVariants = {
    primary: 'solid',
    secondary: 'outline',
    health: 'health-primary',
    emergency: 'medical-emergency',
    outline: 'outline',
  };

  return (
    <Button
      variant={buttonVariants[variant]}
      size={size}
      leftIcon={leftIcon}
      rightIcon={rightIcon}
      isLoading={isLoading}
      onClick={onClick}
      className="hover-lift"
    >
      {children}
    </Button>
  );
};

// Medical Progress Indicator
export const MedicalProgress: React.FC<{
  value: number;
  label: string;
  colorScheme?: 'brand' | 'health' | 'warning' | 'error';
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
  showValue?: boolean;
}> = ({ value, label, colorScheme = 'brand', size = 'md', showLabel = true, showValue = true }) => {
  const progressVariants = {
    brand: 'brand-gradient',
    health: 'health-gradient',
    warning: 'warning',
    error: 'error',
  };

  return (
    <VStack align="stretch" spacing={2}>
      {showLabel && (
        <HStack justify="space-between">
          <Text fontSize="sm" fontWeight="medium">
            {label}
          </Text>
          {showValue && (
            <Text fontSize="sm" color="gray.600">
              {value}%
            </Text>
          )}
        </HStack>
      )}
      <Progress
        value={value}
        variant={progressVariants[colorScheme]}
        size={size}
        borderRadius="full"
      />
    </VStack>
  );
};

// Medical Alert Component
export const MedicalAlert: React.FC<{
  status: 'info' | 'warning' | 'success' | 'error';
  title: string;
  description?: string;
  icon?: React.ReactElement;
}> = ({ status, title, description, icon }) => {
  const statusIcons = {
    info: <FiHelpCircle />,
    warning: <FiAlertCircle />,
    success: <FiCheckCircle />,
    error: <FiAlertCircle />,
  };

  return (
    <Alert
      status={status}
      variant="subtle"
      flexDirection="column"
      alignItems="flex-start"
      justifyContent="center"
      textAlign="left"
      borderRadius="lg"
      className="animate-fade-in"
    >
      <HStack>
        <AlertIcon boxSize="20px" />
        {icon && icon}
        <VStack align="flex-start" spacing={0}>
          <AlertTitle>{title}</AlertTitle>
          {description && <AlertDescription>{description}</AlertDescription>}
        </VStack>
      </HStack>
    </Alert>
  );
};

// Medical Stats Display
export const MedicalStats: React.FC<{
  stats: Array<{
    label: string;
    value: string | number;
    change?: string;
    trend?: 'up' | 'down' | 'stable';
    icon?: React.ReactElement;
  }>;
  columns?: number;
}> = ({ stats, columns = 4 }) => {
  return (
    <SimpleGrid columns={{ base: 1, md: 2, lg: columns }} spacing={6}>
      {stats.map((stat, index) => (
        <Stat key={index} className="animate-fade-in" style={{ animationDelay: `${index * 0.1}s` }}>
          <HStack>
            {stat.icon && stat.icon}
            <StatLabel fontSize="sm" color="gray.600">
              {stat.label}
            </StatLabel>
          </HStack>
          <StatNumber fontSize="2xl" fontWeight="bold" color="gray.900">
            {stat.value}
          </StatNumber>
          {stat.change && stat.trend && (
            <StatHelpText>
              <HStack>
                <StatArrow
                  type={stat.trend === 'up' ? 'increase' : 'decrease'}
                  color={stat.trend === 'up' ? 'health.500' : 'error.500'}
                />
                <Text>{stat.change}</Text>
              </HStack>
            </StatHelpText>
          )}
        </Stat>
      ))}
    </SimpleGrid>
  );
};

// Medical Circular Progress
export const MedicalCircularProgress: React.FC<{
  value: number;
  label: string;
  colorScheme?: 'brand' | 'health' | 'warning' | 'error';
  size?: number;
  thickness?: number;
}> = ({ value, label, colorScheme = 'brand', size = 120, thickness = 8 }) => {
  const colors = {
    brand: 'brand.500',
    health: 'health.500',
    warning: 'warning.500',
    error: 'error.500',
  };

  return (
    <VStack spacing={3}>
      <CircularProgress
        value={value}
        color={colors[colorScheme]}
        size={size}
        thickness={thickness}
        className="animate-scale-in"
      >
        <CircularProgressLabel fontSize="lg" fontWeight="bold">
          {value}%
        </CircularProgressLabel>
      </CircularProgress>
      <Text fontSize="sm" fontWeight="medium" textAlign="center">
        {label}
      </Text>
    </VStack>
  );
};

// Medical Form Input
export const MedicalInput: React.FC<{
  label: string;
  placeholder?: string;
  value?: string;
  onChange?: (value: string) => void;
  type?: string;
  isRequired?: boolean;
  error?: string;
}> = ({ label, placeholder, value, onChange, type = 'text', isRequired, error }) => {
  return (
    <FormControl isRequired={isRequired} isInvalid={!!error}>
      <FormLabel fontSize="sm" fontWeight="medium" color="gray.700">
        {label}
      </FormLabel>
      <Input
        type={type}
        placeholder={placeholder}
        value={value}
        onChange={(e) => onChange?.(e.target.value)}
        isInvalid={!!error}
        className="hover-lift"
      />
      {error && (
        <FormErrorMessage fontSize="sm">
          {error}
        </FormErrorMessage>
      )}
    </FormControl>
  );
};

// Medical Modal
export const MedicalModal: React.FC<{
  isOpen: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
  size?: 'sm' | 'md' | 'lg' | 'xl' | '2xl' | 'full';
}> = ({ isOpen, onClose, title, children, size = 'md' }) => {
  return (
    <Modal isOpen={isOpen} onClose={onClose} size={size} isCentered>
      <ModalOverlay bg="blackAlpha.300" backdropFilter="blur(10px)" />
      <ModalContent className="animate-scale-in">
        <ModalHeader borderBottom="1px solid" borderColor="gray.200">
          {title}
        </ModalHeader>
        <ModalCloseButton />
        <ModalBody py={6}>
          {children}
        </ModalBody>
      </ModalContent>
    </Modal>
  );
};

// Medical Tabs
export const MedicalTabs: React.FC<{
  tabs: Array<{
    label: string;
    content: React.ReactNode;
    icon?: React.ReactElement;
  }>;
  defaultIndex?: number;
}> = ({ tabs, defaultIndex = 0 }) => {
  return (
    <Tabs defaultIndex={defaultIndex} variant="enclosed" colorScheme="brand">
      <TabList>
        {tabs.map((tab, index) => (
          <Tab key={index}>
            <HStack spacing={2}>
              {tab.icon && tab.icon}
              <Text>{tab.label}</Text>
            </HStack>
          </Tab>
        ))}
      </TabList>
      <TabPanels>
        {tabs.map((tab, index) => (
          <TabPanel key={index} className="animate-fade-in">
            {tab.content}
          </TabPanel>
        ))}
      </TabPanels>
    </Tabs>
  );
};

// Medical Loading Skeleton
export const MedicalLoadingSkeleton: React.FC<{
  type: 'card' | 'text' | 'avatar' | 'button';
  width?: string;
  height?: string;
}> = ({ type, width, height }) => {
  const skeletonStyles = {
    card: { width: width || '100%', height: height || '200px', borderRadius: 'lg' },
    text: { width: width || '100%', height: height || '20px', borderRadius: 'md' },
    avatar: { width: width || '40px', height: height || '40px', borderRadius: 'full' },
    button: { width: width || '120px', height: height || '40px', borderRadius: 'lg' },
  };

  return (
    <Box
      className="loading-skeleton"
      {...skeletonStyles[type]}
    />
  );
};

// Medical Avatar with Status
export const MedicalAvatar: React.FC<{
  src?: string;
  name: string;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  status?: 'online' | 'offline' | 'away' | 'busy';
  isDoctor?: boolean;
}> = ({ src, name, size = 'md', status, isDoctor }) => {
  const statusColors = {
    online: 'health.500',
    offline: 'gray.400',
    away: 'warning.500',
    busy: 'error.500',
  };

  return (
    <Box position="relative">
      <Avatar
        src={src}
        name={name}
        size={size}
        bg={isDoctor ? 'brand.500' : 'gray.500'}
        className="hover-scale"
      />
      {status && (
        <Box
          position="absolute"
          bottom="0"
          right="0"
          w="12px"
          h="12px"
          borderRadius="full"
          bg={statusColors[status]}
          border="2px solid"
          borderColor="white"
          className="status-online"
        />
      )}
    </Box>
  );
};

// Medical Badge
export const MedicalBadge: React.FC<{
  children: React.ReactNode;
  variant?: 'default' | 'success' | 'warning' | 'error' | 'info';
  size?: 'sm' | 'md' | 'lg';
}> = ({ children, variant = 'default', size = 'md' }) => {
  const badgeVariants = {
    default: 'subtle',
    success: 'health-success',
    warning: 'medical-warning',
    error: 'medical-error',
    info: 'subtle',
  };

  return (
    <Badge variant={badgeVariants[variant]} size={size}>
      {children}
    </Badge>
  );
};

// Medical Divider
export const MedicalDivider: React.FC<{
  orientation?: 'horizontal' | 'vertical';
  variant?: 'solid' | 'dashed';
}> = ({ orientation = 'horizontal', variant = 'solid' }) => {
  return (
    <Divider
      orientation={orientation}
      variant={variant}
      borderColor="gray.200"
      _dark={{ borderColor: 'gray.700' }}
    />
  );
};

// Medical Tooltip
export const MedicalTooltip: React.FC<{
  label: string;
  children: React.ReactNode;
  placement?: 'top' | 'bottom' | 'left' | 'right';
}> = ({ label, children, placement = 'top' }) => {
  return (
    <Tooltip
      label={label}
      placement={placement}
      hasArrow
      bg="gray.800"
      color="white"
      borderRadius="md"
      fontSize="sm"
    >
      {children}
    </Tooltip>
  );
};

export default {
  MedicalStatusCard,
  MedicalDashboardCard,
  MedicalButton,
  MedicalProgress,
  MedicalAlert,
  MedicalStats,
  MedicalCircularProgress,
  MedicalInput,
  MedicalModal,
  MedicalTabs,
  MedicalLoadingSkeleton,
  MedicalAvatar,
  MedicalBadge,
  MedicalDivider,
  MedicalTooltip,
}; 
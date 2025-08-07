import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Badge,
  Button,
  useColorModeValue,
  Flex,
  Icon,
  SimpleGrid,
  Progress,
  CircularProgress,
  CircularProgressLabel,
  Divider,
  Tooltip,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  useDisclosure,
  Input,
  Textarea,
  FormControl,
  FormLabel,
  Select,
  Slider,
  SliderTrack,
  SliderFilledTrack,
  SliderThumb,
  SliderMark,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
} from '@chakra-ui/react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  FaCalendarAlt,
  FaChartLine,
  FaArrowUp,
  FaArrowDown,
  FaMinus,
  FaPlus,
  FaEdit,
  FaTrash,
  FaEye,
  FaDownload,
  FaShare,
  FaClock,
  FaThermometerHalf,
  FaHeartbeat,
  FaBrain,
  FaLungs,
  FaBone,
  FaExclamationTriangle,
  FaCheckCircle,
  FaInfoCircle,
  FaStar,
  FaComment,
  FaImage,
  FaVideo,
  FaMicrophone,
  FaFileAlt,
} from 'react-icons/fa';

interface ProgressEntry {
  id: string;
  date: Date;
  severity: number;
  symptoms: string[];
  notes: string;
  mood: number;
  triggers: string[];
  medications: string[];
  activities: string[];
  weather: string;
  sleep: number;
  attachments: Array<{
    type: 'image' | 'video' | 'audio' | 'document';
    url: string;
    name: string;
  }>;
}

interface ProgressTrackingTimelineProps {
  entries: ProgressEntry[];
  onAddEntry: (entry: Omit<ProgressEntry, 'id'>) => void;
  onUpdateEntry: (id: string, entry: Partial<ProgressEntry>) => void;
  onDeleteEntry: (id: string) => void;
  onExportData: () => void;
  symptomCategories: string[];
}

const MotionBox = motion(Box);
const MotionCard = motion(Card);

const ProgressTrackingTimeline: React.FC<ProgressTrackingTimelineProps> = ({
  entries,
  onAddEntry,
  onUpdateEntry,
  onDeleteEntry,
  onExportData,
  symptomCategories,
}) => {
  const [selectedEntry, setSelectedEntry] = useState<ProgressEntry | null>(null);
  const [newEntry, setNewEntry] = useState<Omit<ProgressEntry, 'id'>>({
    date: new Date(),
    severity: 5,
    symptoms: [],
    notes: '',
    mood: 5,
    triggers: [],
    medications: [],
    activities: [],
    weather: '',
    sleep: 7,
    attachments: [],
  });
  const [viewMode, setViewMode] = useState<'timeline' | 'chart' | 'calendar'>('timeline');
  const [timeRange, setTimeRange] = useState<'week' | 'month' | '3months' | 'year'>('month');
  
  const { isOpen: isAddModalOpen, onOpen: onAddModalOpen, onClose: onAddModalClose } = useDisclosure();
  const { isOpen: isDetailModalOpen, onOpen: onDetailModalOpen, onClose: onDetailModalClose } = useDisclosure();
  
  const textColor = useColorModeValue('gray.800', 'gray.100');
  const mutedColor = useColorModeValue('gray.600', 'gray.400');
  const cardBg = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.600');
  const accentColor = useColorModeValue('blue.500', 'blue.400');
  
  const sortedEntries = [...entries].sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());
  
  const getFilteredEntries = () => {
    const now = new Date();
    const cutoffDate = new Date();
    
    switch (timeRange) {
      case 'week':
        cutoffDate.setDate(now.getDate() - 7);
        break;
      case 'month':
        cutoffDate.setMonth(now.getMonth() - 1);
        break;
      case '3months':
        cutoffDate.setMonth(now.getMonth() - 3);
        break;
      case 'year':
        cutoffDate.setFullYear(now.getFullYear() - 1);
        break;
    }
    
    return sortedEntries.filter(entry => new Date(entry.date) >= cutoffDate);
  };
  
  const filteredEntries = getFilteredEntries();
  
  const averageSeverity = filteredEntries.length > 0 
    ? filteredEntries.reduce((sum, entry) => sum + entry.severity, 0) / filteredEntries.length
    : 0;
  
  const trend = filteredEntries.length >= 2 
    ? filteredEntries[0].severity - filteredEntries[filteredEntries.length - 1].severity
    : 0;
  
  const getTrendIcon = () => {
    if (trend > 1) return FaArrowUp;
    if (trend < -1) return FaArrowDown;
    return FaMinus;
  };
  
  const getTrendColor = () => {
    if (trend > 1) return 'red.500';
    if (trend < -1) return 'green.500';
    return 'blue.500';
  };
  
  const getSeverityColor = (severity: number) => {
    if (severity >= 8) return 'red';
    if (severity >= 6) return 'orange';
    if (severity >= 4) return 'yellow';
    return 'green';
  };
  
  const handleAddEntry = () => {
    onAddEntry(newEntry);
    setNewEntry({
      date: new Date(),
      severity: 5,
      symptoms: [],
      notes: '',
      mood: 5,
      triggers: [],
      medications: [],
      activities: [],
      weather: '',
      sleep: 7,
      attachments: [],
    });
    onAddModalClose();
  };
  
  const handleViewDetails = (entry: ProgressEntry) => {
    setSelectedEntry(entry);
    onDetailModalOpen();
  };
  
  const formatDate = (date: Date) => {
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    }).format(date);
  };
  
  const formatTime = (date: Date) => {
    return new Intl.DateTimeFormat('en-US', {
      hour: 'numeric',
      minute: '2-digit',
      hour12: true,
    }).format(date);
  };
  
  return (
    <VStack spacing={6} align="stretch">
      {/* Header */}
      <MotionBox
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <Card bg={cardBg} borderRadius="2xl" boxShadow="xl" border="1px solid" borderColor={borderColor}>
          <CardHeader>
            <HStack spacing={4} justify="space-between">
              <HStack spacing={3}>
                <Icon as={FaChartLine} color="blue.500" boxSize={8} />
                <VStack align="start" spacing={0}>
                  <Heading size="lg" color={textColor}>
                    Progress Tracking
                  </Heading>
                  <Text fontSize="sm" color={mutedColor}>
                    Monitor your symptom progression over time
                  </Text>
                </VStack>
              </HStack>
              <HStack spacing={2}>
                <Select
                  value={timeRange}
                  onChange={(e) => setTimeRange(e.target.value as any)}
                  size="sm"
                  w="120px"
                >
                  <option value="week">Past Week</option>
                  <option value="month">Past Month</option>
                  <option value="3months">3 Months</option>
                  <option value="year">Past Year</option>
                </Select>
                <Button
                  size="sm"
                  variant="outline"
                  leftIcon={<FaDownload />}
                  onClick={onExportData}
                >
                  Export
                </Button>
                <Button
                  size="sm"
                  colorScheme="blue"
                  leftIcon={<FaPlus />}
                  onClick={onAddModalOpen}
                >
                  Add Entry
                </Button>
              </HStack>
            </HStack>
          </CardHeader>
        </Card>
      </MotionBox>
      
      {/* Statistics */}
      <SimpleGrid columns={{ base: 1, md: 2, lg: 4 }} spacing={6}>
        <MotionCard
          bg={cardBg}
          borderRadius="xl"
          border="1px solid"
          borderColor={borderColor}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, delay: 0.1 }}
        >
          <CardBody textAlign="center">
            <CircularProgress
              value={averageSeverity * 10}
              size="60px"
              color={getSeverityColor(averageSeverity) + '.500'}
              thickness="8px"
            >
              <CircularProgressLabel fontSize="sm" fontWeight="bold">
                {averageSeverity.toFixed(1)}
              </CircularProgressLabel>
            </CircularProgress>
            <Text fontWeight="semibold" color={textColor} mt={2} fontSize="sm">
              Average Severity
            </Text>
          </CardBody>
        </MotionCard>
        
        <MotionCard
          bg={cardBg}
          borderRadius="xl"
          border="1px solid"
          borderColor={borderColor}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          <CardBody textAlign="center">
            <HStack justify="center" spacing={2}>
              <Icon as={getTrendIcon()} color={getTrendColor()} boxSize={6} />
              <Text fontSize="2xl" fontWeight="bold" color={textColor}>
                {Math.abs(trend).toFixed(1)}
              </Text>
            </HStack>
            <Text fontWeight="semibold" color={textColor} mt={2} fontSize="sm">
              Trend
            </Text>
            <Text fontSize="xs" color={mutedColor}>
              {trend > 0 ? 'Worsening' : trend < 0 ? 'Improving' : 'Stable'}
            </Text>
          </CardBody>
        </MotionCard>
        
        <MotionCard
          bg={cardBg}
          borderRadius="xl"
          border="1px solid"
          borderColor={borderColor}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, delay: 0.3 }}
        >
          <CardBody textAlign="center">
            <Text fontSize="2xl" fontWeight="bold" color={textColor}>
              {filteredEntries.length}
            </Text>
            <Text fontWeight="semibold" color={textColor} mt={2} fontSize="sm">
              Entries
            </Text>
            <Text fontSize="xs" color={mutedColor}>
              {timeRange.replace(/(\d+)/, '$1 ')}
            </Text>
          </CardBody>
        </MotionCard>
        
        <MotionCard
          bg={cardBg}
          borderRadius="xl"
          border="1px solid"
          borderColor={borderColor}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, delay: 0.4 }}
        >
          <CardBody textAlign="center">
            <Text fontSize="2xl" fontWeight="bold" color={textColor}>
              {filteredEntries.filter(e => e.severity >= 7).length}
            </Text>
            <Text fontWeight="semibold" color={textColor} mt={2} fontSize="sm">
              High Severity
            </Text>
            <Text fontSize="xs" color={mutedColor}>
              Days with 7+ severity
            </Text>
          </CardBody>
        </MotionCard>
      </SimpleGrid>
      
      {/* Timeline */}
      <MotionBox
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.5 }}
      >
        <Card bg={cardBg} borderRadius="2xl" boxShadow="xl" border="1px solid" borderColor={borderColor}>
          <CardHeader>
            <HStack justify="space-between">
              <Heading size="md" color={textColor}>
                Timeline
              </Heading>
              <HStack spacing={2}>
                <Button
                  size="sm"
                  variant={viewMode === 'timeline' ? 'solid' : 'outline'}
                  colorScheme="blue"
                  onClick={() => setViewMode('timeline')}
                >
                  Timeline
                </Button>
                <Button
                  size="sm"
                  variant={viewMode === 'chart' ? 'solid' : 'outline'}
                  colorScheme="blue"
                  onClick={() => setViewMode('chart')}
                >
                  Chart
                </Button>
              </HStack>
            </HStack>
          </CardHeader>
          <CardBody>
            {viewMode === 'timeline' ? (
              <VStack spacing={6} align="stretch">
                {filteredEntries.length === 0 ? (
                  <Alert status="info" borderRadius="lg">
                    <AlertIcon />
                    <Box>
                      <AlertTitle>No entries yet</AlertTitle>
                      <AlertDescription>
                        Start tracking your symptoms by adding your first entry.
                      </AlertDescription>
                    </Box>
                  </Alert>
                ) : (
                  filteredEntries.map((entry, index) => (
                    <MotionBox
                      key={entry.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ duration: 0.4, delay: index * 0.1 }}
                    >
                      <Card
                        bg={useColorModeValue('gray.50', 'gray.700')}
                        borderRadius="lg"
                        border="1px solid"
                        borderColor={borderColor}
                        _hover={{ borderColor: accentColor, transform: 'translateY(-2px)' }}
                        transition="all 0.2s"
                        cursor="pointer"
                        onClick={() => handleViewDetails(entry)}
                      >
                        <CardBody>
                          <HStack justify="space-between" mb={3}>
                            <VStack align="start" spacing={0}>
                              <Text fontWeight="bold" color={textColor}>
                                {formatDate(entry.date)}
                              </Text>
                              <Text fontSize="sm" color={mutedColor}>
                                {formatTime(entry.date)}
                              </Text>
                            </VStack>
                            <HStack spacing={2}>
                              <Badge colorScheme={getSeverityColor(entry.severity)} variant="solid">
                                {entry.severity}/10
                              </Badge>
                              <Badge colorScheme="blue" variant="outline">
                                {entry.symptoms.length} symptoms
                              </Badge>
                            </HStack>
                          </HStack>
                          
                          <Progress
                            value={entry.severity * 10}
                            colorScheme={getSeverityColor(entry.severity)}
                            size="sm"
                            borderRadius="full"
                            mb={3}
                          />
                          
                          <HStack spacing={2} mb={2}>
                            {entry.symptoms.slice(0, 3).map((symptom, i) => (
                              <Badge key={i} colorScheme="purple" variant="subtle" fontSize="xs">
                                {symptom}
                              </Badge>
                            ))}
                            {entry.symptoms.length > 3 && (
                              <Badge colorScheme="gray" variant="subtle" fontSize="xs">
                                +{entry.symptoms.length - 3} more
                              </Badge>
                            )}
                          </HStack>
                          
                          {entry.notes && (
                            <Text fontSize="sm" color={mutedColor} noOfLines={2}>
                              {entry.notes}
                            </Text>
                          )}
                        </CardBody>
                      </Card>
                    </MotionBox>
                  ))
                )}
              </VStack>
            ) : (
              <Box h="400px" display="flex" alignItems="center" justifyContent="center">
                <Text color={mutedColor}>Chart view coming soon...</Text>
              </Box>
            )}
          </CardBody>
        </Card>
      </MotionBox>
      
      {/* Add Entry Modal */}
      <Modal isOpen={isAddModalOpen} onClose={onAddModalClose} size="xl">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader>Add New Entry</ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={6}>
            <VStack spacing={4} align="stretch">
              <FormControl>
                <FormLabel>Date & Time</FormLabel>
                <Input
                  type="datetime-local"
                  value={newEntry.date.toISOString().slice(0, 16)}
                  onChange={(e) => setNewEntry({ ...newEntry, date: new Date(e.target.value) })}
                />
              </FormControl>
              
              <FormControl>
                <FormLabel>Overall Severity (1-10)</FormLabel>
                <Slider
                  value={newEntry.severity}
                  onChange={(value) => setNewEntry({ ...newEntry, severity: value })}
                  min={1}
                  max={10}
                  step={1}
                  colorScheme="red"
                >
                  <SliderTrack>
                    <SliderFilledTrack />
                  </SliderTrack>
                  <SliderThumb boxSize={6}>
                    <Text fontSize="xs" fontWeight="bold">
                      {newEntry.severity}
                    </Text>
                  </SliderThumb>
                </Slider>
              </FormControl>
              
              <FormControl>
                <FormLabel>Symptoms</FormLabel>
                <Input
                  placeholder="Enter symptoms separated by commas"
                  value={newEntry.symptoms.join(', ')}
                  onChange={(e) => setNewEntry({ 
                    ...newEntry, 
                    symptoms: e.target.value.split(',').map(s => s.trim()).filter(Boolean)
                  })}
                />
              </FormControl>
              
              <FormControl>
                <FormLabel>Notes</FormLabel>
                <Textarea
                  placeholder="Additional notes about your symptoms, triggers, or treatments..."
                  value={newEntry.notes}
                  onChange={(e) => setNewEntry({ ...newEntry, notes: e.target.value })}
                  rows={3}
                />
              </FormControl>
              
              <HStack spacing={4}>
                <Button colorScheme="blue" onClick={handleAddEntry}>
                  Add Entry
                </Button>
                <Button variant="outline" onClick={onAddModalClose}>
                  Cancel
                </Button>
              </HStack>
            </VStack>
          </ModalBody>
        </ModalContent>
      </Modal>
      
      {/* Detail Modal */}
      <Modal isOpen={isDetailModalOpen} onClose={onDetailModalClose} size="xl">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader>
            Entry Details - {selectedEntry && formatDate(selectedEntry.date)}
          </ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={6}>
            {selectedEntry && (
              <VStack spacing={4} align="stretch">
                <SimpleGrid columns={2} spacing={4}>
                  <Box>
                    <Text fontWeight="bold" color={textColor} mb={2}>
                      Severity
                    </Text>
                    <Badge colorScheme={getSeverityColor(selectedEntry.severity)} variant="solid" fontSize="md" p={2}>
                      {selectedEntry.severity}/10
                    </Badge>
                  </Box>
                  <Box>
                    <Text fontWeight="bold" color={textColor} mb={2}>
                      Mood
                    </Text>
                    <Badge colorScheme="purple" variant="solid" fontSize="md" p={2}>
                      {selectedEntry.mood}/10
                    </Badge>
                  </Box>
                </SimpleGrid>
                
                <Box>
                  <Text fontWeight="bold" color={textColor} mb={2}>
                    Symptoms
                  </Text>
                  <HStack spacing={2} flexWrap="wrap">
                    {selectedEntry.symptoms.map((symptom, i) => (
                      <Badge key={i} colorScheme="red" variant="subtle">
                        {symptom}
                      </Badge>
                    ))}
                  </HStack>
                </Box>
                
                {selectedEntry.notes && (
                  <Box>
                    <Text fontWeight="bold" color={textColor} mb={2}>
                      Notes
                    </Text>
                    <Text color={mutedColor}>
                      {selectedEntry.notes}
                    </Text>
                  </Box>
                )}
              </VStack>
            )}
          </ModalBody>
        </ModalContent>
      </Modal>
    </VStack>
  );
};

export default ProgressTrackingTimeline; 
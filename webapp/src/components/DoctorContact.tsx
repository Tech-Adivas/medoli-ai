import React, { useState, useEffect } from 'react';
import {
  Box,
  VStack,
  HStack,
  Text,
  Button,
  useToast,
  Card,
  CardBody,
  CardHeader,
  Heading,
  Badge,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  useDisclosure,
  Input,
  InputGroup,
  InputLeftElement,
  Select,
  Avatar,
  Grid,
  GridItem,
  Flex,
  Spinner,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  useColorModeValue,
} from '@chakra-ui/react';
import {
  FaSearch,
  FaFilter,
  FaStar,
  FaClock,
  FaPhone,
  FaVideo,
  FaMapMarkerAlt,
  FaLanguage,
  FaGraduationCap,
  FaUserMd,
  FaCalendar,
  FaCheck,
  FaExclamationTriangle,
  FaHeartbeat,
  FaThermometerHalf,
} from 'react-icons/fa';
import { ConsultationRequest } from '../types';

interface Doctor {
  id: string;
  name: string;
  specialization: string;
  languages: string[];
  experience: number;
  rating: number;
  availability: string;
  location: string;
  consultationFee: number;
  image: string;
  bio: string;
  qualifications: string[];
  emergencyAvailable: boolean;
}

interface DoctorContactProps {
  symptomSeverity?: string;
  onDoctorSelected?: (doctor: Doctor) => void;
  onConsultationRequested?: (request: ConsultationRequest) => void;
}

const specializations = [
  'Cardiology',
  'Dermatology',
  'Endocrinology',
  'Gastroenterology',
  'General Medicine',
  'Neurology',
  'Oncology',
  'Orthopedics',
  'Pediatrics',
  'Psychiatry',
  'Pulmonology',
  'Radiology',
  'Surgery',
  'Urology',
];

const languages = [
  'English',
  'Hindi',
  'Tamil',
  'Telugu',
  'Bengali',
  'Marathi',
  'Gujarati',
  'Kannada',
  'Malayalam',
  'Punjabi',
];

// Mock data - replace with API call
const mockDoctors: Doctor[] = [
  {
    id: '1',
    name: 'Dr. Sarah Johnson',
    specialization: 'Cardiology',
    languages: ['English', 'Hindi'],
    experience: 15,
    rating: 4.8,
    availability: 'Available Today',
    location: 'Mumbai, Maharashtra',
    consultationFee: 1500,
    image: 'https://images.unsplash.com/photo-1559839734-2b71ea197ec2?w=150',
    bio: 'Experienced cardiologist with expertise in interventional cardiology and heart failure management.',
    qualifications: ['MBBS', 'MD Cardiology', 'Fellowship in Interventional Cardiology'],
    emergencyAvailable: true,
  },
  {
    id: '2',
    name: 'Dr. Rajesh Kumar',
    specialization: 'General Medicine',
    languages: ['English', 'Hindi', 'Tamil'],
    experience: 12,
    rating: 4.6,
    availability: 'Available Tomorrow',
    location: 'Chennai, Tamil Nadu',
    consultationFee: 1200,
    image: 'https://images.unsplash.com/photo-1612349317150-e413f6a5b16d?w=150',
    bio: 'General physician with focus on preventive medicine and chronic disease management.',
    qualifications: ['MBBS', 'MD General Medicine'],
    emergencyAvailable: false,
  },
  {
    id: '3',
    name: 'Dr. Priya Sharma',
    specialization: 'Pediatrics',
    languages: ['English', 'Hindi', 'Bengali'],
    experience: 8,
    rating: 4.9,
    availability: 'Available Now',
    location: 'Kolkata, West Bengal',
    consultationFee: 1000,
    image: 'https://images.unsplash.com/photo-1594824476967-48c8b964273f?w=150',
    bio: 'Pediatrician specializing in child development and vaccination programs.',
    qualifications: ['MBBS', 'MD Pediatrics'],
    emergencyAvailable: true,
  },
  {
    id: '4',
    name: 'Dr. Ahmed Khan',
    specialization: 'Neurology',
    languages: ['English', 'Hindi', 'Urdu'],
    experience: 20,
    rating: 4.7,
    availability: 'Available Today',
    location: 'Delhi, NCR',
    consultationFee: 2000,
    image: 'https://images.unsplash.com/photo-1622253692010-333f2da6031d?w=150',
    bio: 'Neurologist with expertise in stroke management and movement disorders.',
    qualifications: ['MBBS', 'MD Neurology', 'DM Neurology'],
    emergencyAvailable: true,
  },
];

export const DoctorContact: React.FC<DoctorContactProps> = ({ symptomSeverity, onDoctorSelected, onConsultationRequested }) => {
  const [doctors, setDoctors] = useState<Doctor[]>(mockDoctors);
  const [filteredDoctors, setFilteredDoctors] = useState<Doctor[]>(mockDoctors);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedSpecialization, setSelectedSpecialization] = useState('');
  const [selectedLanguage, setSelectedLanguage] = useState('');
  const [sortBy, setSortBy] = useState('rating');
  const [selectedDoctor, setSelectedDoctor] = useState<Doctor | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  
  const toast = useToast();
  const { isOpen: isDoctorOpen, onOpen: onDoctorOpen, onClose: onDoctorClose } = useDisclosure();
  const { isOpen: isBookingOpen, onOpen: onBookingOpen, onClose: onBookingClose } = useDisclosure();

  useEffect(() => {
    filterAndSortDoctors();
  }, [searchTerm, selectedSpecialization, selectedLanguage, sortBy, doctors]);

  const filterAndSortDoctors = () => {
    let filtered = doctors.filter(doctor => {
      const matchesSearch = doctor.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           doctor.specialization.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesSpecialization = !selectedSpecialization || doctor.specialization === selectedSpecialization;
      const matchesLanguage = !selectedLanguage || doctor.languages.includes(selectedLanguage);
      
      return matchesSearch && matchesSpecialization && matchesLanguage;
    });

    // Sort doctors
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'rating':
          return b.rating - a.rating;
        case 'experience':
          return b.experience - a.experience;
        case 'fee':
          return a.consultationFee - b.consultationFee;
        case 'availability':
          return a.availability === 'Available Now' ? -1 : 1;
        default:
          return 0;
      }
    });

    setFilteredDoctors(filtered);
  };

  const handleDoctorSelect = (doctor: Doctor) => {
    setSelectedDoctor(doctor);
    onDoctorOpen();
  };

  const handleBookConsultation = async (doctor: Doctor) => {
    setIsLoading(true);
    try {
      // Create consultation request
      const consultationRequest: ConsultationRequest = {
        id: Date.now().toString(),
        patientId: 'current-user-id', // Replace with actual user ID
        doctorId: doctor.id,
        symptoms: symptomSeverity ? [symptomSeverity] : [],
        urgency: symptomSeverity === 'critical' ? 'emergency' : 
                symptomSeverity === 'high' ? 'urgent' : 
                symptomSeverity === 'medium' ? 'soon' : 'routine',
        preferredLanguage: 'en', // Replace with user's preferred language
        status: 'pending',
        createdAt: new Date(),
      };

      // Call the callback if provided
      if (onConsultationRequested) {
        onConsultationRequested(consultationRequest);
      }
      
      toast({
        title: 'Consultation Requested',
        description: `Your consultation request with ${doctor.name} has been submitted.`,
        status: 'success',
        duration: 5000,
        isClosable: true,
      });
      
      onBookingClose();
    } catch (error) {
      console.error('Error booking consultation:', error);
      toast({
        title: 'Error',
        description: 'Failed to book consultation. Please try again.',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const getPriorityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'red';
      case 'high': return 'orange';
      case 'medium': return 'yellow';
      case 'low': return 'green';
      default: return 'gray';
    }
  };

  const getPriorityIcon = (severity: string) => {
    switch (severity) {
      case 'critical': return <FaHeartbeat />;
      case 'high': return <FaExclamationTriangle />;
      case 'medium': return <FaThermometerHalf />;
      case 'low': return <FaCheck />;
      default: return <FaCheck />;
    }
  };

  return (
    <Box>
      {/* Priority Alert */}
      {symptomSeverity && (
        <Alert status={symptomSeverity === 'critical' ? 'error' : 'warning'} mb={4}>
          <AlertIcon />
          <Box>
            <AlertTitle>
              {symptomSeverity === 'critical' ? 'Critical Priority' : 'High Priority'}
            </AlertTitle>
            <AlertDescription>
              Based on your symptoms, we recommend consulting a doctor {symptomSeverity === 'critical' ? 'immediately' : 'soon'}.
            </AlertDescription>
          </Box>
        </Alert>
      )}

      {/* Search and Filters */}
      <Card mb={4}>
        <CardHeader>
          <Heading size="md">Find a Doctor</Heading>
        </CardHeader>
        <CardBody>
          <VStack spacing={4}>
            <HStack w="full" spacing={4}>
              <InputGroup>
                <InputLeftElement pointerEvents="none">
                  <FaSearch color="gray.300" />
                </InputLeftElement>
              <Input
                placeholder="Search doctors by name or specialization..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
              </InputGroup>
              <Select
                value={selectedSpecialization}
                onChange={(e) => setSelectedSpecialization(e.target.value)}
                placeholder="All Specializations"
                w="200px"
              >
                {specializations.map((spec) => (
                  <option key={spec} value={spec}>{spec}</option>
                ))}
              </Select>
              <Select
                value={selectedLanguage}
                onChange={(e) => setSelectedLanguage(e.target.value)}
                placeholder="All Languages"
                w="150px"
              >
                {languages.map((lang) => (
                  <option key={lang} value={lang}>{lang}</option>
                ))}
              </Select>
            </HStack>

            <HStack w="full" justify="space-between">
              <Text fontSize="sm" color="gray.600">
                {filteredDoctors.length} doctors found
              </Text>
              <Select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                w="150px"
                size="sm"
              >
                <option value="rating">Sort by Rating</option>
                <option value="experience">Sort by Experience</option>
                <option value="fee">Sort by Fee</option>
                <option value="availability">Sort by Availability</option>
              </Select>
            </HStack>
          </VStack>
        </CardBody>
      </Card>

      {/* Doctors List */}
      <Grid templateColumns="repeat(auto-fill, minmax(300px, 1fr))" gap={4}>
        {filteredDoctors.map((doctor) => (
          <Card key={doctor.id} cursor="pointer" onClick={() => handleDoctorSelect(doctor)}>
            <CardBody>
              <HStack spacing={4}>
                <Avatar size="lg" src={doctor.image} name={doctor.name} />
                <VStack align="start" spacing={2} flex={1}>
                  <Heading size="md">{doctor.name}</Heading>
                  <Text color="blue.600" fontWeight="medium">{doctor.specialization}</Text>
                  
                  <HStack spacing={2}>
                    <FaStar color="gold" />
                    <Text fontSize="sm">{doctor.rating} ({doctor.experience} years exp.)</Text>
                  </HStack>
                  
                  <HStack spacing={2}>
                    <FaClock color="green" />
                    <Text fontSize="sm" color="green.600">{doctor.availability}</Text>
                  </HStack>
                  
                  <HStack spacing={2}>
                    <FaMapMarkerAlt color="gray" />
                    <Text fontSize="sm" color="gray.600">{doctor.location}</Text>
                  </HStack>
                  
                  <HStack spacing={2}>
                    <FaLanguage color="blue" />
                    <Text fontSize="sm" color="gray.600">{doctor.languages.join(', ')}</Text>
                  </HStack>
                  
                  <HStack justify="space-between" w="full">
                    <Text fontWeight="bold" color="green.600">₹{doctor.consultationFee}</Text>
                    {doctor.emergencyAvailable && (
                      <Badge colorScheme="red" size="sm">Emergency</Badge>
                    )}
                  </HStack>
                </VStack>
              </HStack>
            </CardBody>
          </Card>
        ))}
      </Grid>

      {/* Doctor Details Modal */}
      <Modal isOpen={isDoctorOpen} onClose={onDoctorClose} size="xl">
        <ModalOverlay />
        <ModalContent>
          <ModalHeader>Doctor Profile</ModalHeader>
          <ModalCloseButton />
          <ModalBody pb={6}>
            {selectedDoctor && (
              <VStack spacing={6} align="stretch">
                {/* Doctor Header */}
                <HStack spacing={4}>
                  <Avatar size="xl" src={selectedDoctor.image} name={selectedDoctor.name} />
                  <VStack align="start" spacing={2}>
                    <Heading size="lg">{selectedDoctor.name}</Heading>
                    <Text color="blue.600" fontWeight="medium" fontSize="lg">{selectedDoctor.specialization}</Text>
                    <HStack spacing={2}>
                      <FaStar color="gold" />
                      <Text>{selectedDoctor.rating} ({selectedDoctor.experience} years experience)</Text>
                    </HStack>
                  </VStack>
                </HStack>

                {/* Bio */}
                <Box>
                  <Heading size="sm" mb={2}>About</Heading>
                  <Text>{selectedDoctor.bio}</Text>
                </Box>

                {/* Qualifications */}
                <Box>
                  <Heading size="sm" mb={2}>Qualifications</Heading>
                  <VStack spacing={1} align="stretch">
                    {selectedDoctor.qualifications.map((qual, index) => (
                      <HStack key={index} spacing={2}>
                        <FaGraduationCap color="blue" />
                        <Text>{qual}</Text>
                      </HStack>
                    ))}
                  </VStack>
                </Box>

                {/* Languages */}
                <Box>
                  <Heading size="sm" mb={2}>Languages Spoken</Heading>
                  <HStack spacing={2} wrap="wrap">
                    {selectedDoctor.languages.map((lang) => (
                      <Badge key={lang} colorScheme="blue">{lang}</Badge>
                    ))}
                  </HStack>
                </Box>

                {/* Availability & Location */}
                <HStack justify="space-between">
                  <VStack align="start" spacing={1}>
                    <HStack spacing={2}>
                      <FaClock color="green" />
                      <Text fontWeight="medium">{selectedDoctor.availability}</Text>
                    </HStack>
                    <HStack spacing={2}>
                      <FaMapMarkerAlt color="gray" />
                      <Text>{selectedDoctor.location}</Text>
                    </HStack>
                  </VStack>
                  <VStack align="end" spacing={1}>
                    <Text fontSize="lg" fontWeight="bold" color="green.600">
                      ₹{selectedDoctor.consultationFee}
                    </Text>
                    <Text fontSize="sm" color="gray.600">per consultation</Text>
                  </VStack>
                </HStack>

                {/* Action Buttons */}
                <HStack spacing={4}>
                  <Button
                    leftIcon={<FaPhone />}
                    colorScheme="blue"
                    onClick={() => handleBookConsultation(selectedDoctor)}
                    isLoading={isLoading}
                    flex={1}
                  >
                    Book Consultation
                  </Button>
                  <Button
                    leftIcon={<FaVideo />}
                    colorScheme="green"
                    onClick={() => handleBookConsultation(selectedDoctor)}
                    isLoading={isLoading}
                    flex={1}
                  >
                    Video Call
                  </Button>
                </HStack>

                {selectedDoctor.emergencyAvailable && (
                  <Alert status="info">
                    <AlertIcon />
                    <Text>This doctor is available for emergency consultations</Text>
                  </Alert>
                )}
              </VStack>
            )}
          </ModalBody>
        </ModalContent>
      </Modal>
    </Box>
  );
}; 
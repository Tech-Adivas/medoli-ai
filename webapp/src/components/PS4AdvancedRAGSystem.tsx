import React, { useState, useEffect } from 'react';
import { ps4AuthService } from '../services/ps4AuthService';
import {
  Box,
  VStack,
  HStack,
  Text,
  Heading,
  SimpleGrid,
  useColorModeValue,
  Flex,
  Spinner,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Button,
  Icon,
  useToast,
  Card,
  CardBody,
  CardHeader,
  IconButton,
  Tooltip,
  Divider,
  Badge,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  FormControl,
  FormLabel,
  Input,
  Textarea,
  Select,
  Progress,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  useDisclosure,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalCloseButton,
  List,
  ListItem,
  ListIcon,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
} from '@chakra-ui/react';
import {
  FiSearch,
  FiClock,
  FiDatabase,
  FiFileText,
  FiCheckCircle,
  FiAlertCircle,
  FiInfo,
  FiDownload,
  FiTrash2,
  FiEye,
  FiBarChart,
  FiBookOpen,
  FiTarget,
  FiZap,
} from 'react-icons/fi';
import AppLayout from './shared/AppLayout';

interface SearchResult {
  id: string;
    title: string;
    content: string;
  source: string;
  category: string;
  confidence: number;
  timestamp: string;
  metadata?: {
    authors?: string[];
    publication_date?: string;
    doi?: string;
    keywords?: string[];
  };
}

interface QueryHistory {
  id: string;
  query: string;
  timestamp: string;
  resultCount: number;
  category: string;
}

interface KnowledgeSource {
  id: string;
  name: string;
  description: string;
  category: string;
  status: 'active' | 'inactive';
  lastUpdated: string;
  documentCount: number;
}

// Mock knowledge sources for fallback
const mockKnowledgeSources: KnowledgeSource[] = [
  {
    id: 'technical_docs',
    name: 'Technical Documentation',
    description: 'Comprehensive technical documentation and API references',
    category: 'technical_docs',
    status: 'active',
    lastUpdated: new Date().toISOString(),
    documentCount: 50000
  },
  {
    id: 'research_papers',
    name: 'Research Papers Database',
    description: 'Academic research papers and scientific publications',
    category: 'research_papers',
    status: 'active',
    lastUpdated: new Date().toISOString(),
    documentCount: 1000000
  },
  {
    id: 'best_practices',
    name: 'Best Practices Library',
    description: 'Industry best practices and guidelines',
    category: 'best_practices',
    status: 'active',
    lastUpdated: new Date().toISOString(),
    documentCount: 25000
  },
  {
    id: 'case_studies',
    name: 'Case Studies Database',
    description: 'Real-world case studies and implementation examples',
    category: 'case_studies',
    status: 'active',
    lastUpdated: new Date().toISOString(),
    documentCount: 15000
  },
  {
    id: 'tutorials',
    name: 'Tutorials & Guides',
    description: 'Step-by-step tutorials and learning resources',
    category: 'tutorials',
    status: 'active',
    lastUpdated: new Date().toISOString(),
    documentCount: 30000
  },
  {
    id: 'standards',
    name: 'Standards & Guidelines',
    description: 'Industry standards and compliance guidelines',
    category: 'standards',
    status: 'active',
    lastUpdated: new Date().toISOString(),
    documentCount: 20000
  }
];

const PS4AdvancedRAGSystem: React.FC = () => {
  const [activeTab, setActiveTab] = useState(0);
  const [serviceStatus, setServiceStatus] = useState<'online' | 'offline' | 'error'>('online');
  const [isSearching, setIsSearching] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchCategory, setSearchCategory] = useState('all');
  const [searchResults, setSearchResults] = useState<SearchResult[]>([]);
  const [queryHistory, setQueryHistory] = useState<QueryHistory[]>([]);
  const [knowledgeSources, setKnowledgeSources] = useState<KnowledgeSource[]>([]);
  const [selectedResult, setSelectedResult] = useState<SearchResult | null>(null);
  const [isResultModalOpen, setIsResultModalOpen] = useState(false);
  
  const toast = useToast();
  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');

  // PS4 is for querying pre-configured knowledge bases across any domain
  const tabs = [
    { name: 'Knowledge Search', icon: FiSearch },
    { name: 'Query History', icon: FiClock },
    { name: 'Knowledge Sources', icon: FiDatabase }
  ];

  const searchCategories = [
    { value: 'all', label: 'All Sources' },
    { value: 'technical_docs', label: 'Technical Documentation' },
    { value: 'research_papers', label: 'Research Papers' },
    { value: 'best_practices', label: 'Best Practices' },
    { value: 'case_studies', label: 'Case Studies' },
    { value: 'tutorials', label: 'Tutorials & Guides' },
    { value: 'standards', label: 'Standards & Guidelines' },
    { value: 'news_articles', label: 'News & Articles' }
  ];

  const getStatusColor = (status: 'online' | 'offline' | 'error') => {
    switch (status) {
      case 'online': return 'success';
      case 'offline': return 'warning';
      case 'error': return 'error';
      default: return 'info';
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      toast({
        title: "Search Error",
        description: "Please enter a search query",
        status: "warning",
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsSearching(true);
    
    try {
      // Get authentication headers
      const headers = ps4AuthService.getAuthHeaders();
      
      console.log('Attempting to call real PS4 backend API...');
      console.log('Auth headers:', headers);
      console.log('Auth token:', ps4AuthService.getAuthToken());
      
      const response = await fetch('/api/ps4-ps5-ps6/ps4/search', {
        method: 'POST',
        headers,
        body: JSON.stringify({
          query: searchQuery,
          category: searchCategory,
          max_results: 20
        })
      });

      if (response.ok) {
        const result = await response.json();
        console.log('✅ Real backend API call successful:', result);
        
        setSearchResults(result.results || []);
        
        // Add to query history
        const newHistoryItem: QueryHistory = {
          id: Date.now().toString(),
          query: searchQuery,
          category: searchCategory,
          timestamp: new Date().toISOString(),
          resultCount: result.results?.length || 0
        };
        setQueryHistory(prev => [newHistoryItem, ...prev.slice(0, 9)]);
        
        toast({
          title: "Search Successful",
          description: `Found ${result.results?.length || 0} results from real backend`,
          status: "success",
          duration: 3000,
          isClosable: true,
        });
      } else {
        console.log('❌ Real backend API call failed, status:', response.status);
        throw new Error(`Backend API failed with status: ${response.status}`);
      }
    } catch (error) {
      console.error('❌ PS4 Search failed:', error);
      
      // Show user-friendly error message
      toast({
        title: "Backend Unavailable",
        description: "Real backend is not running. Using mock data for demonstration.",
        status: "warning",
        duration: 5000,
        isClosable: true,
      });
      
      // Fallback to mock data for demonstration
      await simulateSearch();
    } finally {
      setIsSearching(false);
    }
  };

  const simulateSearch = async () => {
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    // Generate mock search results based on query
    const mockResults: SearchResult[] = [
      {
        id: '1',
        title: `Search Results for "${searchQuery}"`,
        content: `This is a comprehensive analysis of ${searchQuery}. The search found relevant information across multiple knowledge sources including technical documentation, research papers, and best practices.`,
        source: 'Technical Documentation',
        category: searchCategory,
        confidence: 0.95,
        timestamp: new Date().toISOString(),
        metadata: {
          authors: ['AI System'],
          publication_date: new Date().toISOString(),
          keywords: [searchQuery, 'analysis', 'research']
        }
      },
      {
        id: '2',
        title: `${searchQuery} - Best Practices`,
        content: `Best practices and guidelines related to ${searchQuery}. This includes industry standards, implementation recommendations, and common patterns.`,
        source: 'Best Practices Library',
        category: searchCategory,
        confidence: 0.88,
        timestamp: new Date().toISOString(),
        metadata: {
          authors: ['Industry Experts'],
          publication_date: new Date().toISOString(),
          keywords: [searchQuery, 'best practices', 'guidelines']
        }
      },
      {
        id: '3',
        title: `${searchQuery} - Research Insights`,
        content: `Recent research findings and academic insights on ${searchQuery}. This includes peer-reviewed studies, experimental results, and theoretical frameworks.`,
        source: 'Research Papers Database',
        category: searchCategory,
        confidence: 0.92,
        timestamp: new Date().toISOString(),
        metadata: {
          authors: ['Research Team'],
          publication_date: new Date().toISOString(),
          keywords: [searchQuery, 'research', 'academic']
        }
      }
    ];

    setSearchResults(mockResults);
    
    // Add to query history
    const newHistoryItem: QueryHistory = {
      id: Date.now().toString(),
      query: searchQuery,
      timestamp: new Date().toISOString(),
      resultCount: mockResults.length,
      category: searchCategory
    };
    setQueryHistory(prev => [newHistoryItem, ...prev]);

    toast({
      title: 'Search completed (Demo Mode)',
      description: `Found ${mockResults.length} results using demo data`,
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  const viewResult = (result: SearchResult) => {
    setSelectedResult(result);
    setIsResultModalOpen(true);
  };

  const loadKnowledgeSources = async () => {
    try {
      // Get authentication headers
      const headers = ps4AuthService.getAuthHeaders();
      
      console.log('Loading knowledge sources...');
      console.log('Auth headers for sources:', headers);
      console.log('Auth token for sources:', ps4AuthService.getAuthToken());
      
      const response = await fetch('/api/ps4-ps5-ps6/ps4/sources', {
        method: 'GET',
        headers
      });

      if (response.ok) {
        const result = await response.json();
        console.log('✅ Real knowledge sources loaded from backend:', result);
        setKnowledgeSources(result.sources || []);
        
        toast({
          title: "Knowledge Sources Loaded",
          description: `Loaded ${result.sources?.length || 0} sources from real backend`,
          status: "success",
          duration: 3000,
          isClosable: true,
        });
      } else {
        console.log('❌ Real knowledge sources API call failed, status:', response.status);
        console.log('Response headers:', response.headers);
        const errorText = await response.text();
        console.log('Error response:', errorText);
        throw new Error(`Backend API failed with status: ${response.status} - ${errorText}`);
      }
    } catch (error) {
      console.error('❌ Failed to load real knowledge sources:', error);
      
      // Show user-friendly error message
      toast({
        title: "Backend Unavailable",
        description: "Real backend is not running. Using mock knowledge sources for demonstration.",
        status: "warning",
        duration: 5000,
        isClosable: true,
      });
      
      // Fallback to mock data for demonstration
      setKnowledgeSources(mockKnowledgeSources);
    }
  };

  useEffect(() => {
    // Force initialize authentication with a specific test token
    ps4AuthService.forceInitializeWithToken('test_token_1234567890');
    
    // Add a small delay to ensure auth token is set
    setTimeout(() => {
      loadKnowledgeSources();
    }, 100);
  }, []);

  const StatCard: React.FC<{
    title: string;
    value: number;
    icon: any;
    color: string;
    change?: number;
  }> = ({ title, value, icon, color, change }) => (
    <Card bg={bgColor} border="1px" borderColor={borderColor}>
      <CardBody>
        <HStack justify="space-between">
          <VStack align="start" spacing={1}>
            <Text fontSize="sm" color="gray.500">{title}</Text>
            <Stat>
              <StatNumber fontSize="2xl" color={`${color}.500`}>{value}</StatNumber>
              {change !== undefined && (
                <StatHelpText>
                  <StatArrow type={change >= 0 ? 'increase' : 'decrease'} />
                  {Math.abs(change)}%
                </StatHelpText>
              )}
            </Stat>
          </VStack>
          <Icon as={icon} boxSize={8} color={`${color}.500`} />
        </HStack>
      </CardBody>
    </Card>
  );

  return (
    <AppLayout title="PS4: Advanced RAG System" subtitle="Intelligent Knowledge Retrieval & Analysis">
      <Box p={6}>
        {/* Service Status Banner */}
        <Alert
          status={getStatusColor(serviceStatus)}
          variant="subtle"
          borderRadius="lg"
          border="1px"
          borderColor={getStatusColor(serviceStatus) === 'success' ? 'green.200' : 'red.200'}
          mb={6}
        >
          <AlertIcon />
          <Box>
            <AlertTitle>PS4 Service Status</AlertTitle>
            <AlertDescription>
              Advanced RAG System: {serviceStatus === 'online' ? 'Connected to knowledge bases' : 'Service unavailable'}
            </AlertDescription>
          </Box>
        </Alert>

        {/* Quick Stats */}
        <SimpleGrid columns={{ base: 1, md: 3 }} spacing={6} mb={8}>
          <StatCard
            title="Knowledge Sources"
            value={knowledgeSources.filter(s => s.status === 'active').length}
            icon={FiDatabase}
            color="blue"
          />
          <StatCard
            title="Total Documents"
            value={knowledgeSources.reduce((sum, source) => sum + source.documentCount, 0)}
            icon={FiFileText}
            color="green"
          />
          <StatCard
            title="Search Queries"
            value={queryHistory.length}
            icon={FiSearch}
            color="orange"
          />
        </SimpleGrid>

        {/* Main Content */}
        <Tabs index={activeTab} onChange={(index) => setActiveTab(index)} variant="enclosed" colorScheme="blue">
          <TabList>
            {tabs.map((tab, index) => (
              <Tab key={index} display="flex" alignItems="center" gap={2}>
                <Icon as={tab.icon} />
                {tab.name}
            </Tab>
            ))}
          </TabList>

          <TabPanels>
            {/* Knowledge Search Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Heading size="md">Intelligent Knowledge Search</Heading>
                <Text color="gray.600">
                  Search across pre-configured knowledge bases for domain-specific information and insights
                        </Text>
                
                {/* Search Interface */}
                <Card bg={bgColor} border="1px" borderColor={borderColor}>
                  <CardBody>
                    <VStack spacing={4}>
                      <FormControl>
                        <FormLabel>Search Query</FormLabel>
                        <Textarea
                          placeholder="Enter your search query (e.g., 'machine learning algorithms', 'best practices for API design', 'project management methodologies')"
                          value={searchQuery}
                          onChange={(e) => setSearchQuery(e.target.value)}
                          rows={3}
                        />
                      </FormControl>

                        <FormControl>
                        <FormLabel>Knowledge Category</FormLabel>
                        <Select value={searchCategory} onChange={(e) => setSearchCategory(e.target.value)}>
                          {searchCategories.map(category => (
                            <option key={category.value} value={category.value}>
                              {category.label}
                              </option>
                            ))}
                          </Select>
                        </FormControl>

                      <Button
                        colorScheme="blue"
                        size="lg"
                        onClick={handleSearch}
                        isLoading={isSearching}
                        loadingText="Searching..."
                        leftIcon={<Icon as={FiSearch} />}
                        w="full"
                      >
                        Search Knowledge Base
                      </Button>
                    </VStack>
                  </CardBody>
                </Card>

                {/* Search Results */}
                {searchResults.length > 0 && (
                      <VStack spacing={4} align="stretch">
                    <Heading size="md">Search Results ({searchResults.length})</Heading>
                    {searchResults.map((result) => (
                      <Card key={result.id} bg={bgColor} border="1px" borderColor={borderColor}>
                            <CardBody>
                              <VStack align="start" spacing={3}>
                                <HStack justify="space-between" w="full">
                              <Text fontWeight="medium" fontSize="lg">{result.title}</Text>
                              <Badge colorScheme="blue">{result.category}</Badge>
                                </HStack>
                            <Text fontSize="sm" color="gray.600" noOfLines={3}>
                              {result.content}
                                </Text>
                            <HStack justify="space-between" w="full">
                              <Text fontSize="xs" color="gray.500">Source: {result.source}</Text>
                              <Text fontSize="xs" color="gray.500">
                                Confidence: {result.confidence}% • {new Date(result.timestamp).toLocaleDateString()}
                                    </Text>
                                  </HStack>
                            <HStack>
                              <Button
                                size="sm"
                                leftIcon={<Icon as={FiEye} />}
                                onClick={() => viewResult(result)}
                              >
                                View Details
                              </Button>
                              <Button
                                size="sm"
                                variant="outline"
                                leftIcon={<Icon as={FiDownload} />}
                              >
                                Export
                              </Button>
                                </HStack>
                              </VStack>
                            </CardBody>
                      </Card>
                        ))}
                      </VStack>
                )}

                {searchResults.length === 0 && !isSearching && (
                  <Card bg={bgColor} border="1px" borderColor={borderColor}>
                    <CardBody textAlign="center" py={12}>
                      <Icon as={FiSearch} boxSize={12} color="gray.400" mb={4} />
                      <Text color="gray.500">Enter a search query to find relevant knowledge</Text>
                    </CardBody>
                  </Card>
                )}
              </VStack>
            </TabPanel>

            {/* Query History Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Heading size="md">Search History</Heading>
                {queryHistory.length === 0 ? (
                  <Text color="gray.500">No search queries yet</Text>
                ) : (
                  <VStack spacing={4} align="stretch">
                    {queryHistory.map((item) => (
                      <Card key={item.id} bg={bgColor} border="1px" borderColor={borderColor}>
                        <CardBody>
                          <HStack justify="space-between" align="start">
                            <VStack align="start" spacing={2} flex={1}>
                              <Text fontWeight="medium">{item.query}</Text>
                              <HStack>
                                <Badge colorScheme="blue">{item.category}</Badge>
                                <Text fontSize="sm" color="gray.600">
                                  {item.resultCount} results • {new Date(item.timestamp).toLocaleString()}
                        </Text>
                    </HStack>
                            </VStack>
                            <HStack>
                              <IconButton
                                aria-label="Repeat search"
                                icon={<Icon as={FiSearch} />}
                                size="sm"
                                onClick={() => {
                                  setSearchQuery(item.query);
                                  setSearchCategory(item.category);
                                  setActiveTab(0);
                                }}
                              />
                              <IconButton
                                aria-label="Delete"
                                icon={<Icon as={FiTrash2} />}
                                    size="sm"
                                colorScheme="red"
                                variant="ghost"
                              />
                            </HStack>
                          </HStack>
                            </CardBody>
                          </Card>
                        ))}
                      </VStack>
                )}
              </VStack>
            </TabPanel>

            {/* Knowledge Sources Tab */}
            <TabPanel>
              <VStack spacing={6} align="stretch">
                <Heading size="md">Knowledge Sources</Heading>
                <Text color="gray.600">
                  Pre-configured knowledge bases and their status
                        </Text>
                
                {knowledgeSources.length === 0 ? (
                  <Text color="gray.500">No knowledge sources available</Text>
                ) : (
                  <VStack spacing={4} align="stretch">
                    {knowledgeSources.map((source) => (
                      <Card key={source.id} bg={bgColor} border="1px" borderColor={borderColor}>
                        <CardBody>
                          <VStack align="start" spacing={3}>
                          <HStack justify="space-between" w="full">
                              <Text fontWeight="medium">{source.name}</Text>
                              <Badge
                                colorScheme={source.status === 'active' ? 'green' : 'red'}
                              >
                                {source.status}
                              </Badge>
                          </HStack>
                            <Text fontSize="sm" color="gray.600">{source.description}</Text>
                          <HStack justify="space-between" w="full">
                              <Text fontSize="xs" color="gray.500">Category: {source.category}</Text>
                              <Text fontSize="xs" color="gray.500">
                                {source.documentCount} documents • Updated: {new Date(source.lastUpdated).toLocaleDateString()}
                              </Text>
                          </HStack>
                        </VStack>
                  </CardBody>
                </Card>
                    ))}
                  </VStack>
                )}
              </VStack>
            </TabPanel>
          </TabPanels>
        </Tabs>

        {/* Result Modal */}
        <Modal isOpen={isResultModalOpen} onClose={() => setIsResultModalOpen(false)} size="xl">
        <ModalOverlay />
        <ModalContent>
            <ModalHeader>Knowledge Result</ModalHeader>
          <ModalCloseButton />
            <ModalBody pb={6}>
            {selectedResult && (
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                    <Text fontWeight="medium">{selectedResult.title}</Text>
                    <Badge colorScheme="blue">{selectedResult.category}</Badge>
                </HStack>
                
                  <Box>
                    <Text fontWeight="medium" mb={2}>Content:</Text>
                    <Box p={3} bg="gray.50" borderRadius="md" maxH="300px" overflowY="auto">
                      <Text fontSize="sm">{selectedResult.content}</Text>
                    </Box>
                  </Box>

                  <Accordion allowToggle>
                    <AccordionItem>
                      <AccordionButton>
                        <Box flex="1" textAlign="left">
                          <Text fontWeight="medium">Metadata</Text>
                        </Box>
                        <AccordionIcon />
                      </AccordionButton>
                      <AccordionPanel pb={4}>
                            <VStack align="start" spacing={2}>
                          <Text fontSize="sm"><strong>Source:</strong> {selectedResult.source}</Text>
                          <Text fontSize="sm"><strong>Confidence:</strong> {selectedResult.confidence}%</Text>
                          <Text fontSize="sm"><strong>Timestamp:</strong> {new Date(selectedResult.timestamp).toLocaleString()}</Text>
                          {selectedResult.metadata && (
                            <>
                              {selectedResult.metadata.authors && (
                                <Text fontSize="sm"><strong>Authors:</strong> {selectedResult.metadata.authors.join(', ')}</Text>
                              )}
                              {selectedResult.metadata.publication_date && (
                                <Text fontSize="sm"><strong>Publication Date:</strong> {selectedResult.metadata.publication_date}</Text>
                              )}
                              {selectedResult.metadata.doi && (
                                <Text fontSize="sm"><strong>DOI:</strong> {selectedResult.metadata.doi}</Text>
                              )}
                              {selectedResult.metadata.keywords && (
                                <Text fontSize="sm"><strong>Keywords:</strong> {selectedResult.metadata.keywords.join(', ')}</Text>
                              )}
                            </>
                              )}
                            </VStack>
                      </AccordionPanel>
                    </AccordionItem>
                  </Accordion>
              </VStack>
            )}
          </ModalBody>
        </ModalContent>
      </Modal>
      </Box>
    </AppLayout>
  );
};

export default PS4AdvancedRAGSystem; 
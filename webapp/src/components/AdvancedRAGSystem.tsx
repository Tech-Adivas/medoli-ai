import React, { useState, useEffect } from 'react';
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
import { ps4AuthService } from '../services/ps4AuthService';
import {
  Box,
  VStack,
  HStack,
  Text,
  Heading,
  SimpleGrid,
  useColorModeValue,
  Button,
  Icon,
  useToast,
  Card,
  CardBody,
  CardHeader,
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
  Switch,
  Grid,
  InputGroup,
  InputLeftElement,
  Progress,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Divider,
  List,
  ListItem,
  ListIcon,
} from '@chakra-ui/react';
import {
  FiSearch,
  FiDatabase,
  FiCheckCircle,
  FiAlertCircle,
  FiSettings,
  FiUpload,
  FiGlobe,
  FiFile,
  FiExternalLink,
  FiDownload,
  FiTrash2,
} from 'react-icons/fi';
import { FaRobot, FaGoogle } from 'react-icons/fa';
import AppLayout from './shared/AppLayout';

interface SearchResult {
  id: string;
  title: string;
  content: string;
  answer?: string;  // Added answer field
  source: string;
  category: string;
  confidence: number;
  timestamp: string;
  url?: string;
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

interface UploadedFile {
  id: string;
  name: string;
  size: number;
  type: string;
  status: 'uploading' | 'processing' | 'completed' | 'error';
  progress: number;
  uploadedAt: string;
}

interface WebSearchResult {
  id: string;
  title: string;
  snippet: string;
  url: string;
  source: string;
  relevance: number;
}

interface AdvancedRAGSystemProps {
  onBackToDashboard?: () => void;
}

const AdvancedRAGSystem: React.FC<AdvancedRAGSystemProps> = ({ onBackToDashboard }) => {
  // State management
  const [query, setQuery] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [searchResults, setSearchResults] = useState<SearchResult[]>([]);
  const [queryHistory, setQueryHistory] = useState<QueryHistory[]>([]);
  const [knowledgeSources, setKnowledgeSources] = useState<KnowledgeSource[]>([]);
  const [isBackendAvailable, setIsBackendAvailable] = useState(false);
  const [activeTab, setActiveTab] = useState('0');
  const [useHybridSearch, setUseHybridSearch] = useState(true);
  const [enableReranking, setEnableReranking] = useState(true);
  const [maxResults, setMaxResults] = useState(10);
  const [similarityThreshold, setSimilarityThreshold] = useState(0.7);
  const [selectedAIProvider, setSelectedAIProvider] = useState('openai');
  const [aiProviderQuery, setAiProviderQuery] = useState('');
  const [aiProviderResponse, setAiProviderResponse] = useState<string>('');
  const [isAiProcessing, setIsAiProcessing] = useState(false);
  
  // Upload functionality
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  
  // Web search functionality
  const [webSearchQuery, setWebSearchQuery] = useState('');
  const [webSearchResults, setWebSearchResults] = useState<WebSearchResult[]>([]);
  const [isWebSearching, setIsWebSearching] = useState(false);
  const [searchMode, setSearchMode] = useState<'knowledge' | 'web' | 'hybrid'>('knowledge');

  // Add search functionality for uploaded documents
  const [uploadSearchQuery, setUploadSearchQuery] = useState('');
  const [uploadSearchResults, setUploadSearchResults] = useState<SearchResult[]>([]);
  const [isUploadSearching, setIsUploadSearching] = useState(false);
  
  const toast = useToast();
  const bgColor = useColorModeValue('gray.50', 'gray.900');
  const cardBg = useColorModeValue('white', 'gray.800');

  // Initialize authentication and load data
  useEffect(() => {
    ps4AuthService.forceInitializeWithToken('test_token_1234567890');
    setTimeout(() => {
      loadKnowledgeSources();
    }, 100);
  }, []);

  const handleSearch = async () => {
    if (!query.trim()) {
      toast({
        title: 'Query Required',
        description: 'Please enter a search query',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsProcessing(true);
    try {
      const headers = ps4AuthService.getAuthHeaders();
      
      console.log('Making API call to backend...');
      console.log('Request URL:', '/api/v1/ps4-ps5-ps6/ps4/search');
      console.log('Request headers:', headers);
      
      const requestBody = {
        query: query,
        category: 'all',
        max_results: maxResults,
        use_hybrid_search: useHybridSearch,
        enable_reranking: enableReranking,
        similarity_threshold: similarityThreshold,
      };
      
      console.log('Request body:', requestBody);
      
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/search`, {
        method: 'POST',
        headers: {
          ...headers,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody),
      });

      console.log('Response status:', response.status);
      console.log('Response headers:', response.headers);
      
      if (response.ok) {
        const result = await response.json();
        console.log('Backend response:', result);
        
        // Transform backend results to frontend format
        const transformedResults: SearchResult[] = (result.results || []).map((item: any, index: number) => ({
          id: item.id || `result-${index}`,
          title: item.title || item.content?.substring(0, 50) || 'Search Result',
          content: item.content || item.snippet || 'No content available',
          source: item.source || 'Knowledge Base',
          category: item.category || 'general',
          confidence: item.confidence || item.score || 0.8,
          timestamp: item.timestamp || new Date().toISOString(),
          url: item.url,
        }));
        
        setSearchResults(transformedResults);
        setIsBackendAvailable(true);
        
        const newHistoryItem: QueryHistory = {
          id: Date.now().toString(),
          query: query,
          timestamp: new Date().toISOString(),
          resultCount: transformedResults.length,
          category: 'all',
        };
        setQueryHistory(prev => [newHistoryItem, ...prev.slice(0, 9)]);
      
      toast({
          title: 'Search Complete',
          description: `Found ${transformedResults.length} results from backend`,
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
      } else {
        const errorText = await response.text();
        console.error('Backend error:', errorText);
        throw new Error(`Backend API failed with status: ${response.status} - ${errorText}`);
      }
    } catch (error) {
      console.error('Search failed:', error);
      setIsBackendAvailable(false);
      
      // Only fallback to mock results if there's a real error
      if (error instanceof Error && error.message.includes('Failed to fetch')) {
        await simulateSearch();
        
        toast({
          title: 'Backend Unavailable',
          description: 'Using mock search results. Backend connection failed.',
          status: 'warning',
          duration: 5000,
          isClosable: true,
        });
      } else {
        toast({
          title: 'Search Failed',
          description: 'Failed to perform search. Please try again.',
          status: 'error',
          duration: 3000,
          isClosable: true,
        });
      }
    } finally {
      setIsProcessing(false);
    }
  };

  const simulateSearch = async () => {
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    const mockResults: SearchResult[] = [
          {
            id: '1',
        title: 'Advanced RAG System Overview',
        content: 'The Advanced RAG System provides advanced knowledge retrieval capabilities with hybrid search, reranking, and AI provider integration.',
        source: 'System Documentation',
        category: 'technical',
            confidence: 0.95,
        timestamp: new Date().toISOString(),
          },
          {
            id: '2',
        title: 'Document Upload and Processing',
        content: 'Upload documents in various formats (PDF, DOC, TXT) for processing and indexing in the knowledge base.',
        source: 'Feature Guide',
        category: 'technical',
            confidence: 0.88,
        timestamp: new Date().toISOString(),
      },
      {
        id: '3',
        title: 'Web Search Integration',
        content: 'Search the web for real-time information and integrate results with local knowledge base.',
        source: 'Integration Guide',
        category: 'technical',
        confidence: 0.82,
        timestamp: new Date().toISOString(),
      },
      {
        id: '4',
        title: 'Uploaded Document Search',
        content: 'Search through uploaded documents and processed content for relevant information.',
        source: 'Uploaded Files',
        category: 'documents',
        confidence: 0.78,
        timestamp: new Date().toISOString(),
      },
      {
        id: '5',
        title: 'Multi-format Document Support',
        content: 'Support for PDF, DOC, DOCX, TXT, RTF and other text-based document formats.',
        source: 'Documentation',
        category: 'technical',
        confidence: 0.75,
        timestamp: new Date().toISOString(),
      },
    ];

    setSearchResults(mockResults);
    
    const newHistoryItem: QueryHistory = {
      id: Date.now().toString(),
      query: query,
      timestamp: new Date().toISOString(),
      resultCount: mockResults.length,
      category: 'all',
    };
    setQueryHistory(prev => [newHistoryItem, ...prev.slice(0, 9)]);
  };

  // Add search functionality for uploaded documents
  const handleUploadSearch = async () => {
    if (!uploadSearchQuery.trim()) {
      toast({
        title: 'Query Required',
        description: 'Please enter a search query for uploaded documents',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    if (uploadedFiles.length === 0) {
      toast({
        title: 'No Uploaded Files',
        description: 'Please upload some documents first to search through them',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    // Find all completed uploads
    const completedFiles = uploadedFiles.filter(f => f.status === 'completed');
    if (completedFiles.length === 0) {
      const processingFiles = uploadedFiles.filter(f => f.status === 'processing');
      if (processingFiles.length > 0) {
        toast({
          title: 'Files Still Processing',
          description: 'Please wait for document processing to complete',
          status: 'warning',
          duration: 3000,
          isClosable: true,
        });
      } else {
        toast({
          title: 'No Processed Files',
          description: 'Please upload and process some documents first',
          status: 'warning',
          duration: 3000,
          isClosable: true,
        });
      }
      return;
    }

    setIsUploadSearching(true);
    try {
      const headers = ps4AuthService.getAuthHeaders();
      
      console.log('Searching uploaded documents in backend...');
      console.log('Document IDs:', completedFiles.map(f => f.id));
      
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/search`, {
        method: 'POST',
        headers: {
          ...headers,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: uploadSearchQuery,
          category: 'documents',
          max_results: maxResults,
          use_hybrid_search: useHybridSearch,
          enable_reranking: enableReranking,
          similarity_threshold: similarityThreshold,
          document_ids: completedFiles.map(f => f.id)
        }),
      });

      console.log('Upload search response status:', response.status);
      
      if (!response.ok) {
        const errorText = await response.text();
        console.error('Backend upload search error:', errorText);
        throw new Error(`Backend API failed with status: ${response.status} - ${errorText}`);
      }

      const result = await response.json();
      console.log('Backend upload search response:', result);
      
      if (!result.results || result.results.length === 0) {
        setUploadSearchResults([]);
        toast({
          title: 'No Results Found',
          description: 'No matches found in the uploaded document',
          status: 'info',
          duration: 3000,
          isClosable: true,
        });
        return;
      }
      
      // Transform backend results to frontend format
      const transformedResults: SearchResult[] = result.results.map((item: any, index: number) => ({
        id: item.id || `upload-result-${index}`,
        title: item.title || item.content?.substring(0, 50) || 'Uploaded Document Result',
        content: item.content || item.snippet || 'No content available',
        answer: item.answer || null,
        source: item.source || (item.document_id && completedFiles.find(f => f.id === item.document_id)?.name) || 'Uploaded Document',
        category: 'documents',
        confidence: item.confidence || item.score || 0.8,
        timestamp: item.timestamp || new Date().toISOString(),
      }));
      
      setUploadSearchResults(transformedResults);
      
      toast({
        title: 'Search Complete',
        description: `Found ${transformedResults.length} results in uploaded document`,
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      console.error('Upload search failed:', error);
      setUploadSearchResults([]);
      
      toast({
        title: 'Search Failed',
        description: 'Failed to search the document. Please try again.',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsUploadSearching(false);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files;
    if (!files || files.length === 0) return;

    // Validate files before upload
    const maxSize = 10 * 1024 * 1024; // 10MB
    const allowedTypes = [
      'application/pdf',
      'application/msword',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
      'text/plain'
    ];
    const allowedExtensions = ['.pdf', '.doc', '.docx', '.txt'];

    // Validate each file
    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      const extension = file.name.toLowerCase().substring(file.name.lastIndexOf('.'));

      // Check file size
      if (file.size > maxSize) {
        toast({
          title: 'File Too Large',
          description: `${file.name} is larger than 10MB. Please upload a smaller file.`,
          status: 'error',
          duration: 5000,
          isClosable: true,
        });
        return;
      }

      // Check file type
      if (!allowedTypes.includes(file.type) && !allowedExtensions.includes(extension)) {
        toast({
          title: 'Invalid File Type',
          description: `${file.name} is not a supported file type. Please upload PDF, DOC, DOCX, or TXT files.`,
          status: 'error',
          duration: 5000,
          isClosable: true,
        });
        return;
      }
    }

    setIsUploading(true);
    
    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      const fileId = Date.now().toString() + i;
      
      // Add file to uploaded files list
      const newFile: UploadedFile = {
        id: fileId,
      name: file.name,
      size: file.size,
      type: file.type,
      status: 'uploading',
        progress: 0,
        uploadedAt: new Date().toISOString(),
      };
      
      setUploadedFiles(prev => [...prev, newFile]);
      
      try {
        // Create form data
        const formData = new FormData();
        formData.append('file', file);
        formData.append('document_type', 'TEXT');
        
        // Get auth token only, don't use the full headers as they include Content-Type: application/json
        const authToken = ps4AuthService.getAuthToken();
        const headers: Record<string, string> = {
          'Accept': 'application/json',
        };
        if (authToken) {
          headers['Authorization'] = `Bearer ${authToken}`;
        }
        
        // Upload file
        console.log('Starting file upload...');
        console.log('File details:', {
          name: file.name,
          size: file.size,
          type: file.type,
          id: fileId
        });
        console.log('Auth headers:', headers);

        console.log('Sending request to:', `${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/upload-document`);
        const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/upload-document`, {
          method: 'POST',
          headers: {
            ...headers,
            // Don't set Content-Type, let the browser set it with the boundary
            'Accept': 'application/json',
          },
          body: formData
        });
        
        console.log('Upload response status:', response.status);
        console.log('Upload response headers:', response.headers);
        
        if (!response.ok) {
          const errorText = await response.text();
          console.error('Upload failed:', errorText);
          throw new Error(`Upload failed with status ${response.status}: ${errorText}`);
        } else {
          const result = await response.json();
          console.log('Upload successful:', result);
          
          // Update file status to processing
          setUploadedFiles(prev => 
            prev.map(f => 
              f.id === fileId 
                ? { ...f, status: 'processing', progress: 100 }
                : f
            )
          );

          // Poll for processing status
          const pollInterval = setInterval(async () => {
            try {
              const statusResponse = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/document/${result.document_id}/status`, {
                headers: headers
              });
              
              if (statusResponse.ok) {
                const statusResult = await statusResponse.json();
                console.log('Processing status:', statusResult);
                
                if (statusResult.status === 'completed') {
                  clearInterval(pollInterval);
                  setUploadedFiles(prev => 
                    prev.map(f => 
                      f.id === fileId 
                        ? { ...f, status: 'completed', progress: 100 }
                        : f
                    )
                  );
        toast({
                    title: 'Processing Complete',
                    description: `File ${file.name} has been processed and is ready for search`,
          status: 'success',
          duration: 3000,
          isClosable: true,
        });
                } else if (statusResult.status === 'error') {
                  clearInterval(pollInterval);
                  setUploadedFiles(prev => 
                    prev.map(f => 
                      f.id === fileId 
                        ? { ...f, status: 'error', progress: 0 }
                        : f
                    )
                  );
                  throw new Error(statusResult.error || 'Processing failed');
                }
              }
            } catch (error) {
              console.error('Error checking processing status:', error);
              clearInterval(pollInterval);
              setUploadedFiles(prev => 
                prev.map(f => 
                  f.id === fileId 
                    ? { ...f, status: 'error', progress: 0 }
                    : f
                )
              );
              throw error;
            }
          }, 2000); // Poll every 2 seconds
          
          // Clear interval after 5 minutes (timeout)
          setTimeout(() => {
            clearInterval(pollInterval);
          }, 5 * 60 * 1000);
          
          // Don't show individual file upload success toasts
          console.log(`File ${file.name} uploaded successfully`);
        }
      } catch (error) {
        console.error('File upload failed:', error);
        
        // Update file status to error
        setUploadedFiles(prev => 
          prev.map(f => 
            f.id === fileId 
              ? { ...f, status: 'error', progress: 0 }
              : f
          )
        );
        
        // Extract error message
        let errorMessage = 'Please try again.';
        if (error instanceof Error) {
          if (error.message.includes('401')) {
            errorMessage = 'Authentication failed. Please log in again.';
          } else if (error.message.includes('413')) {
            errorMessage = 'File is too large. Maximum size is 10MB.';
          } else if (error.message.includes('415')) {
            errorMessage = 'File type not supported. Please upload PDF, DOC, DOCX, or TXT files.';
          } else if (error.message.includes('429')) {
            errorMessage = 'Too many upload attempts. Please wait a moment and try again.';
          } else if (error.message.includes('5')) {
            errorMessage = 'Server error. Please try again later.';
          } else {
            errorMessage = error.message;
          }
        }

        toast({
          title: 'Upload Failed',
          description: `Failed to upload ${file.name}. ${errorMessage}`,
          status: 'error',
          duration: 5000,
          isClosable: true,
        });
      }
    }
    
    setIsUploading(false);
    
    // Only show one success toast at the end if any files were uploaded successfully
    const successfulUploads = uploadedFiles.filter(f => f.status === 'processing' || f.status === 'completed').length;
    if (successfulUploads > 0) {
      toast({
        title: 'Upload Complete',
        description: `Successfully uploaded ${successfulUploads} file(s)`,
          status: 'success',
          duration: 3000,
          isClosable: true,
        });
      }
  };

  const handleWebSearch = async () => {
    if (!webSearchQuery.trim()) {
      toast({
        title: 'Query Required',
        description: 'Please enter a web search query',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsWebSearching(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const mockWebResults: WebSearchResult[] = [
        {
          id: '1',
          title: 'Advanced RAG Systems: A Comprehensive Guide',
          snippet: 'Learn about advanced retrieval-augmented generation systems and their applications in modern AI.',
          url: 'https://example.com/advanced-rag-guide',
          source: 'Web Search',
          relevance: 0.95,
        },
        {
          id: '2',
          title: 'Document Processing and AI Integration',
          snippet: 'Explore how document processing systems integrate with AI for enhanced knowledge retrieval.',
          url: 'https://example.com/document-processing-ai',
          source: 'Web Search',
          relevance: 0.88,
        },
        {
          id: '3',
          title: 'Real-time Web Search APIs',
          snippet: 'Understanding real-time web search APIs and their integration with knowledge management systems.',
          url: 'https://example.com/web-search-apis',
          source: 'Web Search',
          relevance: 0.82,
        },
      ];
      
      setWebSearchResults(mockWebResults);

      toast({
        title: 'Web Search Complete',
        description: `Found ${mockWebResults.length} web results`,
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      console.error('Web search failed:', error);
      toast({
        title: 'Web Search Failed',
        description: 'Failed to perform web search',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsWebSearching(false);
    }
  };

  const loadKnowledgeSources = async () => {
    try {
      const headers = ps4AuthService.getAuthHeaders();
      
      console.log('Loading knowledge sources from backend...');
      const response = await fetch(`${API_BASE_URL}/api/v1/ps4-ps5-ps6/ps4/sources`, {
        method: 'GET',
        headers: headers,
      });

      console.log('Sources response status:', response.status);
      
      if (response.ok) {
        const result = await response.json();
        console.log('Backend sources response:', result);
        
        // Transform backend sources to frontend format
        const transformedSources: KnowledgeSource[] = (result.sources || []).map((source: any) => ({
          id: source.id || source.name,
          name: source.name || 'Unknown Source',
          description: source.description || 'No description available',
          category: source.category || 'general',
          status: source.status || 'active',
          lastUpdated: source.last_updated || source.updated_at || new Date().toISOString(),
          documentCount: source.document_count || source.count || 0,
        }));
        
        setKnowledgeSources(transformedSources);
        setIsBackendAvailable(true);
        
        toast({
          title: 'Knowledge Sources Loaded',
          description: `Loaded ${transformedSources.length} sources from backend`,
          status: 'success',
          duration: 3000,
          isClosable: true,
        });
      } else {
        const errorText = await response.text();
        console.error('Backend sources error:', errorText);
        throw new Error(`Backend API failed with status: ${response.status} - ${errorText}`);
      }
    } catch (error) {
      console.error('Failed to load knowledge sources:', error);
      setIsBackendAvailable(false);
      
      // Fallback to mock sources
      const mockSources: KnowledgeSource[] = [
        {
          id: '1',
          name: 'Advanced RAG Database',
          description: 'Primary knowledge base with advanced search capabilities',
          category: 'technical',
          status: 'active',
          lastUpdated: new Date().toISOString(),
          documentCount: 1250,
        },
        {
          id: '2',
          name: 'AI Provider Integration',
          description: 'Direct access to multiple AI providers for enhanced queries',
          category: 'ai',
          status: 'active',
          lastUpdated: new Date().toISOString(),
          documentCount: 500,
        },
        {
          id: '3',
          name: 'Document Upload Repository',
          description: 'Storage for uploaded documents and processed content',
          category: 'documents',
          status: 'active',
          lastUpdated: new Date().toISOString(),
          documentCount: 750,
        },
      ];
      
      setKnowledgeSources(mockSources);
      
      toast({
        title: 'Backend Unavailable',
        description: 'Using mock knowledge sources. Backend connection failed.',
        status: 'warning',
        duration: 5000,
        isClosable: true,
      });
    }
  };

  const handleAIProviderQuery = async () => {
    if (!aiProviderQuery.trim()) {
      toast({
        title: 'Query Required',
        description: 'Please enter a query for the AI provider',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    setIsAiProcessing(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const mockResponse = `AI Provider Response (${selectedAIProvider}):
      
This is a simulated response from the ${selectedAIProvider} AI provider.

Query: "${aiProviderQuery}"

The Advanced RAG System supports multiple AI providers including OpenAI, Anthropic, and other leading AI services. Each provider offers different capabilities and response formats.

Key Features:
- Multi-provider support
- Configurable parameters
- Response formatting
- Error handling
- Rate limiting

This demonstrates the advanced AI integration capabilities of the Advanced RAG System.`;
      
      setAiProviderResponse(mockResponse);
      
      toast({
        title: 'AI Query Complete',
        description: 'Response received from AI provider',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      console.error('AI provider query failed:', error);
      toast({
        title: 'AI Query Failed',
        description: 'Failed to get response from AI provider',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsAiProcessing(false);
    }
  };

  const removeFile = (fileId: string) => {
    setUploadedFiles(prev => prev.filter(f => f.id !== fileId));
    toast({
      title: 'File Removed',
      description: 'File has been removed from the system',
      status: 'info',
      duration: 3000,
      isClosable: true,
    });
  };

  return (
    <AppLayout title="Advanced RAG System" subtitle="Advanced Knowledge Retrieval & Analysis">
      <Box p={6} bg={bgColor} minH="100vh">
        <VStack spacing={6} align="stretch">
          {/* Header */}
          <HStack justify="space-between" align="center">
            <VStack align="start" spacing={2}>
              <Heading size="lg" color="blue.600">
                Advanced RAG System
              </Heading>
              <Text color="gray.600">
                Advanced Knowledge Retrieval & Analysis Platform
              </Text>
            </VStack>
            <HStack spacing={4}>
              <Badge
                colorScheme={isBackendAvailable ? 'green' : 'red'}
                variant="subtle"
                px={3}
                py={1}
              >
                <Icon as={isBackendAvailable ? FiCheckCircle : FiAlertCircle} mr={2} />
                {isBackendAvailable ? 'Backend Connected' : 'Backend Unavailable'}
            </Badge>
          </HStack>
          </HStack>

          {/* Statistics */}
          <SimpleGrid columns={{ base: 1, md: 2, lg: 4 }} spacing={4}>
            <Card bg={cardBg} p={4}>
            <HStack spacing={4}>
                <Icon as={FiDatabase} boxSize={8} color="blue.500" />
                <VStack align="start" spacing={1}>
                  <Text fontSize="sm" color="gray.500">Total Documents</Text>
                  <Text fontSize="2xl" fontWeight="bold">
                    {knowledgeSources.reduce((sum, source) => sum + source.documentCount, 0).toLocaleString()}
                  </Text>
                </VStack>
            </HStack>
            </Card>
            <Card bg={cardBg} p={4}>
              <HStack spacing={4}>
                <Icon as={FiUpload} boxSize={8} color="green.500" />
                <VStack align="start" spacing={1}>
                  <Text fontSize="sm" color="gray.500">Uploaded Files</Text>
                  <Text fontSize="2xl" fontWeight="bold">
                    {uploadedFiles.length}
            </Text>
          </VStack>
              </HStack>
            </Card>
            <Card bg={cardBg} p={4}>
              <HStack spacing={4}>
                <Icon as={FiSearch} boxSize={8} color="purple.500" />
                <VStack align="start" spacing={1}>
                  <Text fontSize="sm" color="gray.500">Search Queries</Text>
                  <Text fontSize="2xl" fontWeight="bold">{queryHistory.length}</Text>
                </VStack>
              </HStack>
            </Card>
            <Card bg={cardBg} p={4}>
              <HStack spacing={4}>
                <Icon as={FiGlobe} boxSize={8} color="orange.500" />
                <VStack align="start" spacing={1}>
                  <Text fontSize="sm" color="gray.500">Web Results</Text>
                  <Text fontSize="2xl" fontWeight="bold">{webSearchResults.length}</Text>
                </VStack>
              </HStack>
            </Card>
          </SimpleGrid>

          {/* Main Interface */}
          <Tabs index={parseInt(activeTab) || 0} onChange={(index) => setActiveTab(index.toString())}>
            <TabList>
              <Tab>
                <HStack>
                  <Icon as={FiSearch} />
                  <Text>Knowledge Search</Text>
                </HStack>
              </Tab>
              <Tab>
                <HStack>
                  <Icon as={FiUpload} />
                  <Text>Document Upload</Text>
                </HStack>
              </Tab>
              <Tab>
                <HStack>
                  <Icon as={FiGlobe} />
                  <Text>Web Search</Text>
                </HStack>
              </Tab>
              <Tab>
                <HStack>
                  <Icon as={FaRobot} />
                  <Text>AI Provider</Text>
                </HStack>
              </Tab>
              <Tab>
                <HStack>
                  <Icon as={FiDatabase} />
                  <Text>Knowledge Sources</Text>
                </HStack>
              </Tab>
              <Tab>
                <HStack>
                  <Icon as={FiSettings} />
                  <Text>Settings</Text>
                </HStack>
              </Tab>
            </TabList>

            <TabPanels>
              {/* Knowledge Search Tab */}
              <TabPanel>
                <VStack spacing={6}>
                  <Card bg={cardBg} w="100%">
                    <CardHeader>
                      <Heading size="md">Advanced Knowledge Search</Heading>
                    </CardHeader>
            <CardBody>
                      <VStack spacing={4}>
                  <FormControl>
                          <FormLabel>Search Mode</FormLabel>
                    <Select
                            value={searchMode}
                            onChange={(e) => setSearchMode(e.target.value as 'knowledge' | 'web' | 'hybrid')}
                          >
                            <option value="knowledge">Knowledge Base Only</option>
                            <option value="web">Web Search Only</option>
                            <option value="hybrid">Hybrid Search</option>
                    </Select>
                  </FormControl>
                        
                        <HStack w="100%" spacing={4}>
                        <Input
                            placeholder="Enter your search query..."
                          value={query}
                          onChange={(e) => setQuery(e.target.value)}
                          size="lg"
                            flex={1}
                        />
                        <Button
                          colorScheme="blue"
                            leftIcon={<FiSearch />}
                            onClick={handleSearch}
                          isLoading={isProcessing}
                            loadingText="Searching..."
                            size="lg"
                        >
                            Search
                        </Button>
                      </HStack>
                      </VStack>
                    </CardBody>
                  </Card>

                  {/* Search Results */}
                  {searchResults.length > 0 && (
                    <Card bg={cardBg} w="100%">
                      <CardHeader>
                        <Heading size="md">Search Results ({searchResults.length})</Heading>
                      </CardHeader>
                      <CardBody>
                        <VStack spacing={4}>
                          {searchResults.map((result) => (
                            <Box
                              key={result.id}
                              p={4}
                              border="1px"
                              borderColor="gray.200"
                              borderRadius="md"
                              w="100%"
                              _hover={{ bg: 'gray.50' }}
                            >
                              <VStack align="start" spacing={2}>
                                <HStack justify="space-between" w="100%">
                                  <Text fontWeight="bold" fontSize="lg">
                                    {result.title}
                                  </Text>
                                  <Badge colorScheme="blue">
                                    {Math.round(result.confidence * 100)}% Match
                                  </Badge>
                      </HStack>
                                <Text color="gray.600" noOfLines={2}>
                                  {result.content}
                                </Text>
                                <HStack spacing={4} fontSize="sm" color="gray.500">
                                  <HStack>
                                    <Icon as={FiDatabase} />
                                    <Text>{result.source}</Text>
                                  </HStack>
                                  <HStack>
                                    <Icon as={FiCheckCircle} />
                                    <Text>{new Date(result.timestamp).toLocaleDateString()}</Text>
                                  </HStack>
                                  {result.url && (
                                    <HStack>
                                      <Icon as={FiExternalLink} />
                                      <Text>Web Result</Text>
                                    </HStack>
                                  )}
                                </HStack>
                              </VStack>
                            </Box>
                          ))}
                        </VStack>
                      </CardBody>
                    </Card>
                  )}
                </VStack>
              </TabPanel>

              {/* Document Upload Tab */}
              <TabPanel>
                <VStack spacing={6}>
                  <Card bg={cardBg} w="100%">
                    <CardHeader>
                      <Heading size="md">Document Upload</Heading>
                    </CardHeader>
                    <CardBody>
                      <VStack spacing={4}>
                        <Alert status="info">
                          <AlertIcon />
                          <Box>
                            <AlertTitle>Supported Formats</AlertTitle>
                            <AlertDescription>
                              PDF, DOC, DOCX, TXT, RTF, and other text-based formats
                            </AlertDescription>
                          </Box>
                        </Alert>
                        
                        <FormControl>
                          <FormLabel>Upload Documents</FormLabel>
                          <Input
                        type="file"
                            multiple
                            accept=".pdf,.doc,.docx,.txt,.rtf"
                            onChange={handleFileUpload}
                            disabled={isUploading}
                          />
                        </FormControl>
                        
                        {isUploading && (
                          <Box w="100%">
                            <Text mb={2}>Uploading files...</Text>
                            <Progress value={uploadProgress} colorScheme="blue" />
                      </Box>
                        )}
                      </VStack>
                    </CardBody>
                  </Card>

                  {/* Uploaded Files */}
                  {uploadedFiles.length > 0 && (
                    <Card bg={cardBg} w="100%">
                      <CardHeader>
                        <Heading size="md">Uploaded Files ({uploadedFiles.length})</Heading>
                      </CardHeader>
                      <CardBody>
                        <VStack spacing={4}>
                          {uploadedFiles.map((file) => (
                            <Box
                              key={file.id}
                              p={4}
                              border="1px"
                              borderColor="gray.200"
                              borderRadius="md"
                              w="100%"
                            >
                              <HStack justify="space-between">
                                <HStack spacing={4}>
                                  <Icon as={FiFile} color="blue.500" />
                                  <VStack align="start" spacing={1}>
                                    <Text fontWeight="bold">{file.name}</Text>
                                    <Text fontSize="sm" color="gray.500">
                                      {(file.size / 1024).toFixed(1)} KB
                                    </Text>
                                  </VStack>
                                </HStack>
                                <HStack spacing={2}>
                                    <Badge
                                      colorScheme={
                                      file.status === 'completed' ? 'green' :
                                      file.status === 'processing' ? 'yellow' :
                                      file.status === 'error' ? 'red' : 'blue'
                                    }
                                  >
                                    {file.status}
                                    </Badge>
                                  {file.status === 'uploading' && (
                                    <Progress value={file.progress} size="sm" w="100px" />
                                  )}
                                <Button
                                  size="sm"
                                  colorScheme="red"
                                    variant="ghost"
                                    onClick={() => removeFile(file.id)}
                                >
                                    <Icon as={FiTrash2} />
                                </Button>
                                </HStack>
                              </HStack>
                            </Box>
                          ))}
                        </VStack>
                </CardBody>
              </Card>
                  )}

                  {/* Search Uploaded Documents */}
                  {uploadedFiles.length > 0 && (
                    <Card bg={cardBg} w="100%">
                    <CardHeader>
                        <Heading size="md">Search Uploaded Documents</Heading>
                    </CardHeader>
                    <CardBody>
                        <VStack spacing={4}>
                          <Alert status="info">
                            <AlertIcon />
                        <Box>
                              <AlertTitle>Search Uploaded Content</AlertTitle>
                              <AlertDescription>
                                Search through the content of your uploaded documents for specific information
                              </AlertDescription>
                        </Box>
                          </Alert>
                          
                          <HStack w="100%" spacing={4}>
                            <Input
                              placeholder="Search uploaded documents..."
                              value={uploadSearchQuery}
                              onChange={(e) => setUploadSearchQuery(e.target.value)}
                              size="lg"
                              flex={1}
                            />
                            <Button
                              colorScheme="green"
                              leftIcon={<FiSearch />}
                              onClick={handleUploadSearch}
                              isLoading={isUploadSearching}
                              loadingText="Searching..."
                              size="lg"
                            >
                              Search Documents
                            </Button>
                          </HStack>
                      </VStack>
                    </CardBody>
                  </Card>
                  )}

                  {/* Upload Search Results */}
                  {uploadSearchResults.length > 0 && (
                    <Card bg={cardBg} w="100%">
              <CardHeader>
                        <Heading size="md">Document Search Results ({uploadSearchResults.length})</Heading>
              </CardHeader>
              <CardBody>
                        <VStack spacing={4}>
                          {uploadSearchResults.map((result) => (
                            <Box
                              key={result.id}
                              p={4}
                              border="1px"
                              borderColor="gray.200"
                              borderRadius="md"
                              w="100%"
                              _hover={{ bg: 'gray.50' }}
                            >
                              <VStack align="start" spacing={2}>
                                <HStack justify="space-between" w="100%">
                                  <Text fontWeight="bold" fontSize="lg">
                                    {result.title}
                                  </Text>
                                  <Badge colorScheme="green">
                                    {Math.round(result.confidence * 100)}% Match
                              </Badge>
                                </HStack>
                                {result.answer && (
                                  <Box bg="blue.50" p={3} borderRadius="md" w="100%">
                                    <Text fontWeight="bold" mb={1}>Answer:</Text>
                                    <Text color="blue.800">{result.answer}</Text>
                                  </Box>
                                )}
                                <Box>
                                  <Text fontWeight="bold" mb={1}>Context:</Text>
                                  <Text color="gray.600">{result.content}</Text>
                                </Box>
                                <HStack spacing={4} fontSize="sm" color="gray.500">
                                  <HStack>
                                    <Icon as={FiFile} />
                                    <Text>{result.source}</Text>
                            </HStack>
                                  <HStack>
                                    <Icon as={FiCheckCircle} />
                                    <Text>{new Date(result.timestamp).toLocaleDateString()}</Text>
                                  </HStack>
                            </HStack>
                          </VStack>
                            </Box>
                  ))}
                </VStack>
              </CardBody>
            </Card>
                  )}
                </VStack>
              </TabPanel>

              {/* Web Search Tab */}
              <TabPanel>
                <VStack spacing={6}>
                  <Card bg={cardBg} w="100%">
                    <CardHeader>
                      <Heading size="md">Web Search</Heading>
                    </CardHeader>
            <CardBody>
                      <VStack spacing={4}>
                        <Alert status="info">
                          <AlertIcon />
                          <Box>
                            <AlertTitle>Real-time Web Search</AlertTitle>
                            <AlertDescription>
                              Search the web for current information and integrate with knowledge base
                            </AlertDescription>
                          </Box>
                        </Alert>
                        
                        <HStack w="100%" spacing={4}>
                          <Input
                            placeholder="Enter web search query..."
                            value={webSearchQuery}
                            onChange={(e) => setWebSearchQuery(e.target.value)}
                            size="lg"
                            flex={1}
                          />
                          <Button
                            colorScheme="green"
                            leftIcon={<FaGoogle />}
                            onClick={handleWebSearch}
                            isLoading={isWebSearching}
                            loadingText="Searching..."
                            size="lg"
                          >
                            Web Search
                          </Button>
                        </HStack>
                              </VStack>
                            </CardBody>
                          </Card>

                  {/* Web Search Results */}
                  {webSearchResults.length > 0 && (
                    <Card bg={cardBg} w="100%">
                      <CardHeader>
                        <Heading size="md">Web Search Results ({webSearchResults.length})</Heading>
                      </CardHeader>
                      <CardBody>
                        <VStack spacing={4}>
                          {webSearchResults.map((result) => (
                            <Box
                              key={result.id}
                              p={4}
                              border="1px"
                        borderColor="gray.200"
                              borderRadius="md"
                              w="100%"
                              _hover={{ bg: 'gray.50' }}
                            >
                              <VStack align="start" spacing={2}>
                                <HStack justify="space-between" w="100%">
                                  <Text fontWeight="bold" fontSize="lg" color="blue.600">
                                    <a href={result.url} target="_blank" rel="noopener noreferrer">
                                      {result.title}
                                    </a>
                                  </Text>
                                  <Badge colorScheme="green">
                                    {Math.round(result.relevance * 100)}% Relevant
                                  </Badge>
                                </HStack>
                                <Text color="gray.600" noOfLines={3}>
                                  {result.snippet}
                                </Text>
                                <HStack spacing={4} fontSize="sm" color="gray.500">
                                  <HStack>
                                    <Icon as={FiGlobe} />
                                    <Text>{result.source}</Text>
                                  </HStack>
                                  <HStack>
                                    <Icon as={FiExternalLink} />
                                    <Text>{result.url}</Text>
                                  </HStack>
                                </HStack>
                              </VStack>
                      </Box>
                          ))}
                        </VStack>
                      </CardBody>
                    </Card>
                  )}
                    </VStack>
                  </TabPanel>
                  
              {/* AI Provider Tab */}
                  <TabPanel>
                <VStack spacing={6}>
                  <Card bg={cardBg} w="100%">
                    <CardHeader>
                      <Heading size="md">AI Provider Queries</Heading>
                    </CardHeader>
                          <CardBody>
                            <VStack spacing={4}>
                        <FormControl>
                          <FormLabel>AI Provider</FormLabel>
                          <Select
                            value={selectedAIProvider}
                            onChange={(e) => setSelectedAIProvider(e.target.value)}
                          >
                            <option value="openai">OpenAI GPT-4</option>
                            <option value="anthropic">Anthropic Claude</option>
                            <option value="google">Google Gemini</option>
                            <option value="azure">Azure OpenAI</option>
                          </Select>
                        </FormControl>
                        
                        <FormControl>
                          <FormLabel>Query</FormLabel>
                          <Textarea
                            placeholder="Ask the AI provider a question..."
                            value={aiProviderQuery}
                            onChange={(e) => setAiProviderQuery(e.target.value)}
                            rows={4}
                          />
                        </FormControl>
                        
                        <Button
                          colorScheme="purple"
                          leftIcon={<FaRobot />}
                          onClick={handleAIProviderQuery}
                          isLoading={isAiProcessing}
                          loadingText="Querying..."
                          w="100%"
                        >
                          Query AI Provider
                        </Button>
                            </VStack>
                          </CardBody>
                        </Card>
                        
                  {aiProviderResponse && (
                    <Card bg={cardBg} w="100%">
                      <CardHeader>
                        <HStack justify="space-between">
                          <Heading size="md">AI Provider Response</Heading>
                          <Badge colorScheme="purple">{selectedAIProvider}</Badge>
                        </HStack>
                      </CardHeader>
                          <CardBody>
                        <VStack spacing={4} align="stretch">
                          <Text fontSize="lg" whiteSpace="pre-wrap">
                            {aiProviderResponse}
                                </Text>
                            </VStack>
                          </CardBody>
                        </Card>
                  )}
                    </VStack>
                  </TabPanel>
                  
              {/* Knowledge Sources Tab */}
                  <TabPanel>
                <VStack spacing={6}>
                  <Card bg={cardBg} w="100%">
                    <CardHeader>
                      <HStack justify="space-between">
                        <Heading size="md">Knowledge Sources</Heading>
                        <Button
                          colorScheme="blue"
                          onClick={loadKnowledgeSources}
                          size="sm"
                        >
                          Refresh
                        </Button>
                      </HStack>
                    </CardHeader>
                          <CardBody>
                      <VStack spacing={4}>
                        {knowledgeSources.map((source) => (
                          <Box
                            key={source.id}
                            p={4}
                            border="1px"
                            borderColor="gray.200"
                            borderRadius="md"
                            w="100%"
                          >
                            <HStack justify="space-between">
                              <VStack align="start" spacing={2}>
                                <HStack>
                                  <Icon as={FiDatabase} color={source.status === 'active' ? 'green.500' : 'red.500'} />
                                  <Text fontWeight="bold">{source.name}</Text>
                                  <Badge colorScheme={source.status === 'active' ? 'green' : 'red'}>
                                    {source.status}
                                  </Badge>
                                </HStack>
                                <Text color="gray.600">{source.description}</Text>
                                <HStack spacing={4} fontSize="sm" color="gray.500">
                                  <HStack>
                                    <Icon as={FiDatabase} />
                                    <Text>{source.documentCount} documents</Text>
                                  </HStack>
                                  <HStack>
                                    <Icon as={FiCheckCircle} />
                                    <Text>Updated: {new Date(source.lastUpdated).toLocaleDateString()}</Text>
                                  </HStack>
                                </HStack>
                              </VStack>
                            </HStack>
                          </Box>
                        ))}
                            </VStack>
                          </CardBody>
                        </Card>
                </VStack>
              </TabPanel>

              {/* Settings Tab */}
              <TabPanel>
                <VStack spacing={6}>
                  <Card bg={cardBg} w="100%">
                    <CardHeader>
                      <Heading size="md">System Settings</Heading>
                    </CardHeader>
                          <CardBody>
                      <VStack spacing={6}>
                        <Grid templateColumns="repeat(auto-fit, minmax(300px, 1fr))" gap={6} w="100%">
                          <VStack align="start" spacing={4}>
                            <Heading size="sm">Search Settings</Heading>
                            <FormControl display="flex" alignItems="center">
                              <FormLabel mb="0">Enable Hybrid Search</FormLabel>
                              <Switch
                                isChecked={useHybridSearch}
                                onChange={(e) => setUseHybridSearch(e.target.checked)}
                              />
                            </FormControl>
                            <FormControl display="flex" alignItems="center">
                              <FormLabel mb="0">Enable Reranking</FormLabel>
                              <Switch
                                isChecked={enableReranking}
                                onChange={(e) => setEnableReranking(e.target.checked)}
                              />
                            </FormControl>
                            </VStack>
                          
                          <VStack align="start" spacing={4}>
                            <Heading size="sm">Performance Settings</Heading>
                            <FormControl>
                              <FormLabel>Max Results</FormLabel>
                              <Input
                                type="number"
                                value={maxResults}
                                onChange={(e) => setMaxResults(Number(e.target.value))}
                                min={1}
                                max={50}
                              />
                            </FormControl>
                            <FormControl>
                              <FormLabel>Similarity Threshold</FormLabel>
                              <Input
                                type="number"
                                step="0.1"
                                value={similarityThreshold}
                                onChange={(e) => setSimilarityThreshold(Number(e.target.value))}
                                min={0}
                                max={1}
                              />
                            </FormControl>
                          </VStack>
                        </Grid>
                            </VStack>
                          </CardBody>
                        </Card>
                    </VStack>
                  </TabPanel>
                </TabPanels>
              </Tabs>
        </VStack>
    </Box>
    </AppLayout>
  );
};

export default AdvancedRAGSystem; 
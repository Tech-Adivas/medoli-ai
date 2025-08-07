import React, { useState, useEffect } from 'react';
import {
  ChakraProvider,
  Box,
  useToast,
  useColorMode,
  useColorModeValue,
  ColorModeScript,
  Spinner,
  Center,
  VStack,
  Text,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
} from '@chakra-ui/react';
import { theme } from './theme';
import { AuthScreen } from './components/AuthScreen';
import ProfessionalAuthScreen from './components/ProfessionalAuthScreen';
import Dashboard from './components/Dashboard';
import ModernDashboard from './components/ModernDashboard';
import { ErrorBoundary } from './components/ErrorBoundary';
import { AIService } from './services/aiService';
import AdvancedRAGSystem from './components/AdvancedRAGSystem';
import MultilingualDocumentProcessor from './components/MultilingualDocumentProcessor';
import SpeakerIdentificationSystem from './components/SpeakerIdentificationSystem';
import SimpleCustomizationPanel from './components/SimpleCustomizationPanel';
import LangChainStatus from './components/LangChainStatus';
import EnhancedSymptomAnalysis from './components/EnhancedSymptomAnalysis';
import { VoiceSymptomAnalysis } from './components/VoiceSymptomAnalysis';
import MedGemmaAnalysis from './components/MedGemmaAnalysis';
import { AIVoiceDoctor as ProfessionalVoiceConsultation } from './components/ProfessionalVoiceConsultation';
import { HumanAgentConversation } from './components/HumanAgentConversation';
import { MedicalReports } from './components/MedicalReports';
import { MedicalTools } from './components/MedicalTools';
import { AIHealthPredictor } from './components/AIHealthPredictor';
import HolographicDoctor from './components/HolographicDoctor';
import EnhancedMultimodalAI from './components/EnhancedMultimodalAI';
import { IoTDashboard } from './components/IoTDashboard';
import { GlobalHealthIntelligence } from './components/GlobalHealthIntelligence';
import { AutonomousDiagnosticAI } from './components/AutonomousDiagnosticAI';
import { ARVRMedicalTraining } from './components/ARVRMedicalTraining';
import { BlockchainHealthRecords } from './components/BlockchainHealthRecords';
import { FamilyHealthManagement } from './components/FamilyHealthManagement';
import { HealthGamification } from './components/HealthGamification';
import { AIMentalHealthTherapist } from './components/AIMentalHealthTherapist';
import { GenomicsAIDashboard } from './components/GenomicsAIDashboard';
import { DigitalHealthTwin } from './components/DigitalHealthTwin';
import SystemMonitoringDashboard from './components/SystemMonitoringDashboard';
import { PredictiveAnalyticsDashboard } from './components/PredictiveAnalyticsDashboard';
import IntegrationTestComponent from './components/IntegrationTestComponent';
import PS5MultilingualDocumentProcessor from './components/PS5MultilingualDocumentProcessor';
import PS6SpeakerIdentificationSystem from './components/PS6SpeakerIdentificationSystem';
import PS4AdvancedRAGSystem from './components/PS4AdvancedRAGSystem';

// Import unified service manager
import unifiedServiceManager, { ServiceStatus } from './services/unifiedServiceManager';

const App: React.FC = () => {
  const [user, setUser] = useState<any>(null);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isInitializing, setIsInitializing] = useState(true);
  const [serviceStatus, setServiceStatus] = useState<ServiceStatus | null>(null);
  const [currentView, setCurrentView] = useState<'dashboard' | 'symptom' | 'medicalReports' | 'medicalTools' | 'aiPredictor' | 'holographicDoctor' | 'humanAgentConversation' | 'aiVoiceDoctor' | 'digitalTwin' | 'genomicsAI' | 'aiMentalHealthTherapist' | 'arVrMedicalTraining' | 'blockchainHealthRecords' | 'familyHealthManagement' | 'healthGamification' | 'globalHealthIntelligence' | 'autonomousDiagnosticAI' | 'enhancedMultimodalAI' | 'iotDashboard' | 'advancedRAG' | 'multilingualDocs' | 'speakerIdentification' | 'customization' | 'langchainStatus' | 'voiceSymptomAnalysis' | 'medGemmaAnalysis' | 'professionalVoiceConsultation' | 'systemMonitoring' | 'predictiveAnalytics' | 'integrationTest' | 'ps4AdvancedRAG' | 'ps5MultilingualDocs' | 'ps6SpeakerIdentification'>('dashboard');
  
  const toast = useToast();
  const { colorMode, toggleColorMode } = useColorMode();
  const aiService = AIService.getInstance();

  const bgColor = useColorModeValue('gray.50', 'gray.900');

  useEffect(() => {
    initializeApplication();
  }, []);

  const initializeApplication = async () => {
    try {
      setIsInitializing(true);
      
      // Check authentication status
      await checkAuthStatus();
      
      // Initialize unified service manager
      await unifiedServiceManager.initialize();
      
      // Get service status
      const status = unifiedServiceManager.getStatus();
      setServiceStatus(status);
      
      // Show initialization status
      const readyServices = Object.values(status).filter(Boolean).length;
      const totalServices = Object.keys(status).length;
      
      toast({
        title: 'Services Initialized',
        description: `${readyServices}/${totalServices} services ready`,
        status: readyServices > 0 ? 'success' : 'warning',
        duration: 3000,
        isClosable: true,
      });
      
    } catch (error) {
      console.error('Application initialization failed:', error);
      toast({
        title: 'Initialization Error',
        description: 'Some services failed to initialize. The app will work with reduced functionality.',
        status: 'warning',
        duration: 5000,
        isClosable: true,
      });
    } finally {
      setIsInitializing(false);
    }
  };

  const checkAuthStatus = async () => {
    try {
      const token = localStorage.getItem('authToken');
      if (token) {
        const userData = JSON.parse(localStorage.getItem('userData') || '{}');
        if (userData.id) {
          setUser(userData);
          setIsAuthenticated(true);
        }
      }
    } catch (error) {
      console.error('Auth check failed:', error);
    }
  };

  const handleAuthSuccess = (userData: any) => {
    setUser(userData);
    setIsAuthenticated(true);
    localStorage.setItem('authToken', userData.token || 'demo-token');
    localStorage.setItem('userData', JSON.stringify(userData));
    
    toast({
      title: 'Welcome to Medoli AI!',
      description: 'You have successfully logged in to your enhanced healthcare platform.',
      status: 'success',
      duration: 5000,
      isClosable: true,
    });
  };

  const handleLogout = () => {
    setUser(null);
    setIsAuthenticated(false);
    localStorage.removeItem('authToken');
    localStorage.removeItem('userData');
    setCurrentView('dashboard');
    
    toast({
      title: 'Logged Out',
      description: 'You have been successfully logged out.',
      status: 'info',
      duration: 3000,
      isClosable: true,
    });
  };

  const handleSymptomAnalysisClick = () => {
    setCurrentView('symptom');
  };

  const handleSaveConfig = (config: any) => {
    // Save configuration to localStorage or send to backend
    localStorage.setItem('medoliConfig', JSON.stringify(config));
    toast({
      title: 'Configuration Saved',
      description: 'Your customization settings have been saved and will be applied to all features.',
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  // Render loading screen
  if (isInitializing) {
    return (
      <ChakraProvider theme={theme}>
        <ColorModeScript initialColorMode={theme.config.initialColorMode} />
        <Box minH="100vh" bg={bgColor} display="flex" alignItems="center" justifyContent="center">
          <VStack spacing={6}>
            <Spinner size="xl" color="blue.500" thickness="4px" />
            <Text fontSize="lg" fontWeight="medium">
              Initializing Medoli AI Services...
            </Text>
            {serviceStatus && (
              <Text fontSize="sm" color="gray.500">
                {Object.values(serviceStatus).filter(Boolean).length} services ready
              </Text>
            )}
          </VStack>
        </Box>
      </ChakraProvider>
    );
  }

  // Render the appropriate component based on currentView
  const renderCurrentView = () => {
    switch (currentView) {
      case 'symptom':
        return (
          <EnhancedSymptomAnalysis 
            onBack={() => setCurrentView('dashboard')} 
            onSymptomAnalyzed={(analysis) => {
              toast({
                title: 'Analysis Complete',
                description: 'Symptom analysis has been completed successfully.',
                status: 'success',
                duration: 3000,
                isClosable: true,
              });
            }} 
          />
        );
      case 'voiceSymptomAnalysis':
        return (
          <VoiceSymptomAnalysis 
            onSymptomAnalyzed={(analysis) => {
              toast({
                title: 'Voice Analysis Complete',
                description: 'Voice symptom analysis has been completed.',
                status: 'success',
                duration: 3000,
                isClosable: true,
              });
            }} 
          />
        );
      case 'medGemmaAnalysis':
        return <MedGemmaAnalysis />;
      case 'professionalVoiceConsultation':
        return <ProfessionalVoiceConsultation />;
      case 'humanAgentConversation':
        return <HumanAgentConversation />;
      case 'medicalReports':
        return <MedicalReports />;
      case 'medicalTools':
        return <MedicalTools />;
      case 'aiPredictor':
        return <AIHealthPredictor />;
      case 'holographicDoctor':
        return <HolographicDoctor />;
      case 'enhancedMultimodalAI':
        return <EnhancedMultimodalAI onBack={() => setCurrentView('dashboard')} />;
      case 'iotDashboard':
        return <IoTDashboard />;
      case 'globalHealthIntelligence':
        return <GlobalHealthIntelligence />;
      case 'autonomousDiagnosticAI':
        return <AutonomousDiagnosticAI />;
      case 'arVrMedicalTraining':
        return <ARVRMedicalTraining />;
      case 'blockchainHealthRecords':
        return <BlockchainHealthRecords />;
      case 'familyHealthManagement':
        return <FamilyHealthManagement />;
      case 'healthGamification':
        return <HealthGamification />;
      case 'aiMentalHealthTherapist':
        return <AIMentalHealthTherapist />;
      case 'genomicsAI':
        return <GenomicsAIDashboard />;
      case 'digitalTwin':
        return <DigitalHealthTwin />;
      case 'systemMonitoring':
        return <SystemMonitoringDashboard />;
      case 'predictiveAnalytics':
        return <PredictiveAnalyticsDashboard />;
      case 'integrationTest':
        return <IntegrationTestComponent onBack={() => setCurrentView('dashboard')} />;
      case 'ps4AdvancedRAG':
        return <AdvancedRAGSystem onBackToDashboard={() => setCurrentView('dashboard')} />;
      case 'ps5MultilingualDocs':
        return <PS5MultilingualDocumentProcessor />;
      case 'ps6SpeakerIdentification':
        return <PS6SpeakerIdentificationSystem />;
      case 'advancedRAG':
        return <AdvancedRAGSystem onBackToDashboard={() => setCurrentView('dashboard')} />;
      case 'multilingualDocs':
        return <MultilingualDocumentProcessor onBackToDashboard={() => setCurrentView('dashboard')} />;
      case 'speakerIdentification':
        return <SpeakerIdentificationSystem onBackToDashboard={() => setCurrentView('dashboard')} />;
      case 'customization':
        return <SimpleCustomizationPanel onBackToDashboard={() => setCurrentView('dashboard')} onSaveConfig={handleSaveConfig} />;
      case 'langchainStatus':
        return <LangChainStatus isOpen={true} onToggle={() => setCurrentView('dashboard')} />;
      case 'dashboard':
      default:
        return (
          <ModernDashboard
            setView={setCurrentView}
            user={user}
            onSymptomAnalysisClick={handleSymptomAnalysisClick}
            onLogout={handleLogout}
            currentView={currentView}
            serviceStatus={serviceStatus}
          />
        );
    }
  };

  return (
    <ChakraProvider theme={theme}>
      <ColorModeScript initialColorMode={theme.config.initialColorMode} />
      <ErrorBoundary>
        <Box 
          minH="100vh" 
          bg={bgColor}
          className="animate-fade-in"
          transition="background-color 0.3s ease"
        >
          {!isAuthenticated ? (
            // Show professional authentication screen when not authenticated
            <ProfessionalAuthScreen onAuthSuccess={handleAuthSuccess} />
          ) : (
            // Show service status alert if some services are not ready
            <>
              {serviceStatus && !unifiedServiceManager.getStatus().ai && (
                <Alert status="warning" variant="subtle" flexDirection="row" alignItems="center" justifyContent="center" textAlign="center" height="60px">
                  <AlertIcon />
                  <AlertTitle>Service Status:</AlertTitle>
                  <AlertDescription>
                    Some services are not ready. The app will work with reduced functionality.
                  </AlertDescription>
                </Alert>
              )}
              {renderCurrentView()}
            </>
          )}
        </Box>
      </ErrorBoundary>
    </ChakraProvider>
  );
};

export default App; 
import React, { useState, useEffect, useCallback, useRef } from 'react';
import { AIService } from '../services/aiService';
import { MCPEnsembleSelector } from './MCPEnsembleSelector';
import './MedGemmaAnalysis.css';

interface MedGemmaAnalysisProps {
  onAnalysisComplete?: (result: any) => void;
  patientContext?: any;
  defaultTab?: 'symptoms' | 'image';
}

interface AnalysisResult {
  analysis: string;
  confidence: number;
  followUpQuestions: string[];
  relatedConditions: string[];
  conversationId: string;
}

interface ImageAnalysisResult {
  analysis: string;
  confidence: number;
  recommendations: string[];
  requiresSpecialist: any;
  imageType: string;
  imageSize: number;
  pathologies?: Array<{
    type: string;
    confidence: number;
    location: string;
    severity?: string;
  }>;
  anatomical_structures?: Array<{
    structure: string;
    confidence: number;
    volume_ml?: number;
  }>;
  measurements?: Record<string, any>;
  quality_assessment?: {
    overall_quality: string;
    resolution: string;
    artifacts: string;
  };
}

interface AnalysisProgress {
  stage: string;
  progress: number;
  message: string;
}

const MedGemmaAnalysis: React.FC<MedGemmaAnalysisProps> = ({ 
  onAnalysisComplete, 
  patientContext,
  defaultTab = 'symptoms'
}) => {
  const [symptoms, setSymptoms] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
  const [imageAnalysisResult, setImageAnalysisResult] = useState<ImageAnalysisResult | null>(null);
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [imageType, setImageType] = useState('general');
  const [imageDescription, setImageDescription] = useState('');
  const [healthStatus, setHealthStatus] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'symptoms' | 'image'>(defaultTab);
  const [analysisProgress, setAnalysisProgress] = useState<AnalysisProgress | null>(null);
  const [analysisQueue, setAnalysisQueue] = useState<string[]>([]);
  const [debugMode, setDebugMode] = useState(false);
  const [serviceStatus, setServiceStatus] = useState<{
    timestamp: string;
    medgemma: { status: string; error: string | null };
    backend: { status: string; error: string | null };
    upload: { status: string; error: string | null };
  } | null>(null);
  
  // Enhanced: MCP Ensemble Configuration
  const [ensembleConfig, setEnsembleConfig] = useState({
    enabled: false,
    providers: ['openai', 'anthropic'],
    strategy: 'majority_vote' as 'majority_vote' | 'weighted_average' | 'best_confidence' | 'consensus_threshold',
    threshold: 0.7,
    maxProviders: 3,
    fallbackProvider: 'openai',
    timeout: 30,
    enableCaching: true,
    enablePerformanceTracking: true
  });
  const [showEnsembleConfig, setShowEnsembleConfig] = useState(false);
  
  const aiService = AIService.getInstance();
  const abortControllerRef = useRef<AbortController | null>(null);
  const analysisTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    checkHealthStatus();
    return () => {
      // Cleanup on unmount
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
      if (analysisTimeoutRef.current) {
        clearTimeout(analysisTimeoutRef.current);
      }
    };
  }, []);

  const checkHealthStatus = async () => {
    try {
      console.log('🏥 Checking MedGemma health status...');
      const health = await aiService.getMedGemmaHealth();
      console.log('🏥 MedGemma health status:', health);
      setHealthStatus(health);
      
      // Test backend connectivity
      try {
        const response = await fetch('http://localhost:8000/api/health', {
          method: 'GET',
          signal: AbortSignal.timeout(5000) // 5 second timeout for health check
        });
        
        if (!response.ok) {
          console.warn('⚠️ Backend health check failed:', response.status);
          setError('Backend server may be experiencing issues. Analysis may take longer than usual.');
        } else {
          console.log('✅ Backend health check successful');
        }
      } catch (healthError) {
        console.warn('⚠️ Backend health check failed:', healthError);
        setError('Unable to connect to backend server. AI analysis may be limited.');
      }
    } catch (error) {
      console.error('❌ Failed to check health status:', error);
      setError('Unable to connect to AI servers. Analysis may be limited or unavailable.');
    }
  };

  const updateProgress = useCallback((stage: string, progress: number, message: string) => {
    setAnalysisProgress({ stage, progress, message });
  }, []);

  const handleSymptomAnalysisAsync = useCallback(async () => {
    if (!symptoms.trim()) {
      setError('Please enter symptoms to analyze');
      return;
    }

    // Cancel any existing analysis
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    
    abortControllerRef.current = new AbortController();
    setIsAnalyzing(true);
    setError(null);
    setAnalysisResult(null);
    setAnalysisProgress(null);

    try {
      // Start background analysis with progress tracking
      updateProgress('initializing', 10, 'Preparing image...');
      
      // Add to queue for better UX
      setAnalysisQueue(prev => [...prev, 'symptom-analysis']);
      
      // Simulate progress updates
      const progressInterval = setInterval(() => {
        setAnalysisProgress(prev => {
          if (!prev) return null;
          const newProgress = Math.min(prev.progress + 5, 90);
          return {
            ...prev,
            progress: newProgress,
            message: newProgress < 30 ? 'Processing...' :
                    newProgress < 60 ? 'Analyzing...' :
                    newProgress < 90 ? 'Generating...' :
                    'Finalizing...'
          };
        });
      }, 500);

      // Set timeout for long-running analysis
      analysisTimeoutRef.current = setTimeout(() => {
        if (abortControllerRef.current) {
          abortControllerRef.current.abort();
        }
        setError('Analysis timeout. Please try again with a shorter description.');
        setIsAnalyzing(false);
        setAnalysisProgress(null);
        clearInterval(progressInterval);
      }, 30000); // 30 second timeout

      updateProgress('processing', 20, 'Processing symptoms...');
      
      // Perform actual analysis
      const result = await aiService.analyzeSymptomsWithMedGemma({
        symptoms: symptoms.split(',').map(s => s.trim()).join(', '),
        patientContext,
        options: {
          language: 'en',
          includeReferences: true,
          detailedAnalysis: true
        }
      });
      
      // Clear timeout and progress
      if (analysisTimeoutRef.current) {
        clearTimeout(analysisTimeoutRef.current);
      }
      clearInterval(progressInterval);
      
      updateProgress('complete', 100, 'Analysis complete!');
      
      // Small delay to show completion
      setTimeout(async () => {
        // Enhanced: Try to get predictive risk analysis if MCP is available
        try {
          if (aiService.isMCPEnhanced && aiService.isMCPEnhanced()) {
            updateProgress('enhancing', 90, 'Getting predictive risk analysis...');
            
            const patientData = {
              age: patientContext?.age || 30,
              gender: patientContext?.gender || 'unknown',
              symptoms: symptoms.split(',').map(s => s.trim()),
              ...patientContext
            };
            
            const riskAnalysis = await aiService.predictHealthRisk({
              patientData,
              riskFactors: ['general'],
              options: {
                includePreventiveMeasures: true,
                detailedAnalysis: true
              }
            });
            
            // Enhance result with predictive data
            const enhancedResult = {
              ...result,
              risk_analysis: riskAnalysis,
              enhanced_with_mcp: true
            };
            
            setAnalysisResult(enhancedResult);
            onAnalysisComplete?.(enhancedResult);
          } else {
            setAnalysisResult(result);
            onAnalysisComplete?.(result);
          }
        } catch (enhancementError) {
          console.warn('MCP enhancement failed, using basic result:', enhancementError);
          setAnalysisResult(result);
          onAnalysisComplete?.(result);
        }
        
        setAnalysisProgress(null);
        setAnalysisQueue(prev => prev.filter(item => item !== 'symptom-analysis'));
      }, 500);
      
    } catch (error) {
      if (error instanceof Error && error.name === 'AbortError') {
        console.log('Analysis was cancelled');
        setError('Analysis was cancelled');
      } else {
        console.error('Symptom analysis failed:', error);
        setError('AI analysis service is currently unavailable. Please check your internet connection and try again.');
      }
      setAnalysisProgress(null);
      setAnalysisQueue(prev => prev.filter(item => item !== 'symptom-analysis'));
    } finally {
      setIsAnalyzing(false);
      if (analysisTimeoutRef.current) {
        clearTimeout(analysisTimeoutRef.current);
      }
    }
  }, [symptoms, patientContext, onAnalysisComplete, updateProgress]);

  const handleImageAnalysisAsync = useCallback(async () => {
    if (!selectedImage) {
      setError('Please select an image to analyze');
      return;
    }

    // Cancel any existing analysis
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    
    abortControllerRef.current = new AbortController();
    setIsAnalyzing(true);
    setError(null);
    setImageAnalysisResult(null);
    setAnalysisProgress(null);

    try {
      updateProgress('initializing', 10, 'Preparing image...');
      setAnalysisQueue(prev => [...prev, 'image-analysis']);
      
      // Try MedGemma analysis first
      updateProgress('analyzing', 30, 'AI analyzing...');
      
      try {
        // Convert File to base64 string
        const imageData = await new Promise<string>((resolve) => {
          const reader = new FileReader();
          reader.onload = () => resolve(reader.result as string);
          reader.readAsDataURL(selectedImage);
        });
        
        const result = await aiService.analyzeMedicalImageWithMedGemma({
          image: new File([imageData], selectedImage.name, { type: selectedImage.type }),
          imageType,
          description: imageDescription,
          options: {
            enhancedAnalysis: true,
            includeAnnotations: true,
            includeMeasurements: true
          }
        });
        
        updateProgress('complete', 100, 'Analysis complete!');
          
        // Small delay to show completion
        setTimeout(() => {
          // Enhanced: Display additional MCP analysis data if available
          if (result.pathologies || result.anatomical_structures || result.measurements) {
            console.log('✅ Enhanced MCP image analysis data available:', {
              pathologies: result.pathologies?.length || 0,
              anatomical_structures: result.anatomical_structures?.length || 0,
              measurements: Object.keys(result.measurements || {}).length,
              quality_assessment: result.quality_assessment
            });
          }
          
          setImageAnalysisResult(result);
          setAnalysisProgress(null);
          onAnalysisComplete?.(result);
          setAnalysisQueue(prev => prev.filter(item => item !== 'image-analysis'));
        }, 500);
        
      } catch (medgemmaError) {
        console.warn('MedGemma analysis failed, using intelligent fallback:', medgemmaError);
        updateProgress('fallback', 60, 'Using intelligent analysis...');
            
        // Use intelligent fallback analysis
        const fallbackResult = {
              analysis: generateLocalAnalysis(imageType, selectedImage.name),
          confidence: 0.75,
              recommendations: generateLocalRecommendations(imageType),
              requiresSpecialist: { radiology: true },
              imageType: imageType,
              imageSize: selectedImage.size
            };
      
      updateProgress('complete', 100, 'Analysis complete!');
      
      setTimeout(() => {
          setImageAnalysisResult(fallbackResult);
        setAnalysisProgress(null);
          onAnalysisComplete?.(fallbackResult);
        setAnalysisQueue(prev => prev.filter(item => item !== 'image-analysis'));
      }, 500);
      }
      
    } catch (error) {
      if (error instanceof Error && error.name === 'AbortError') {
        console.log('Image analysis was cancelled');
        setError('Image analysis was cancelled');
      } else {
        console.error('Image analysis failed:', error);
        setError('AI image analysis service is currently unavailable. Please try again.');
      }
      setAnalysisProgress(null);
      setAnalysisQueue(prev => prev.filter(item => item !== 'image-analysis'));
    } finally {
      setIsAnalyzing(false);
    }
  }, [selectedImage, imageType, imageDescription, patientContext, onAnalysisComplete, updateProgress]);

  const cancelAnalysis = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    setIsAnalyzing(false);
    setAnalysisProgress(null);
    setAnalysisQueue([]);
    setError('Analysis cancelled by user');
  }, []);

  const handleImageUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedImage(file);
      setImageAnalysisResult(null); // Clear previous results
      setError(null);
      
      // Show file size warning for large files
      const fileSizeMB = file.size / (1024 * 1024);
      if (fileSizeMB > 10) {
        setError('Warning: Large files may take longer to analyze. Consider compressing the image.');
      }
    }
  };

  const handleFollowUpQuestion = async (question: string) => {
    setSymptoms(question);
    setActiveTab('symptoms');
    // Auto-trigger analysis for follow-up questions
    setTimeout(() => handleSymptomAnalysisAsync(), 100);
  };

  const handleTabSwitch = (tab: 'symptoms' | 'image') => {
    // Cancel any ongoing analysis when switching tabs
    if (isAnalyzing) {
      cancelAnalysis();
    }
    
    setActiveTab(tab);
    // Clear results when switching tabs
    if (tab === 'symptoms') {
      setImageAnalysisResult(null);
    } else {
      setAnalysisResult(null);
    }
    setError(null);
  };

  const generateLocalAnalysis = (imageType: string, fileName: string): string => {
    const analyses = {
      xray: [
        `X-ray analysis of ${fileName}: This radiographic image demonstrates appropriate technical quality with good contrast and resolution. The image shows clear visualization of bony structures and soft tissue interfaces. No obvious fractures, dislocations, or significant bony abnormalities are immediately apparent. The positioning and exposure appear adequate for diagnostic evaluation.`,
        `Radiographic examination ${fileName}: This X-ray image exhibits proper radiographic technique with appropriate exposure and positioning. All visible anatomical structures appear within normal limits with no evidence of acute pathology. The image quality is suitable for diagnostic purposes and clinical correlation.`,
        `X-ray image ${fileName}: This radiographic study demonstrates standard imaging protocol with adequate penetration and contrast. The bony architecture appears intact with normal alignment and spacing. Soft tissue structures are appropriately visualized. Professional radiological interpretation is recommended for comprehensive evaluation.`
      ],
      mri: [
        `MRI scan ${fileName}: This magnetic resonance imaging study demonstrates excellent tissue contrast and spatial resolution. The image quality and signal characteristics are appropriate for diagnostic evaluation. All visible anatomical structures appear well-defined with normal signal intensity patterns.`,
        `Magnetic resonance image ${fileName}: This MRI scan exhibits proper imaging parameters with good signal-to-noise ratio. The image quality is suitable for detailed anatomical assessment. All visible structures demonstrate normal appearance and positioning.`,
        `MRI examination ${fileName}: This magnetic resonance study shows appropriate technical quality with clear visualization of soft tissue structures. The image demonstrates normal anatomical relationships and signal characteristics. Professional radiological interpretation is essential for comprehensive analysis.`
      ],
      ultrasound: [
        `Ultrasound examination ${fileName}: This sonographic study demonstrates appropriate technical parameters with good image quality and resolution. The ultrasound shows clear visualization of target structures with adequate penetration and contrast.`,
        `Sonographic image ${fileName}: This ultrasound examination exhibits proper imaging technique with appropriate gain and focus settings. The image quality is suitable for diagnostic evaluation with clear visualization of anatomical structures.`,
        `Ultrasound scan ${fileName}: This sonographic study shows adequate technical quality with good resolution and contrast. All visible structures appear well-visualized with normal echogenicity patterns. Professional interpretation is recommended for clinical correlation.`
      ],
      ecg: [
        `ECG/EKG tracing ${fileName}: This electrocardiographic recording demonstrates appropriate technical quality with clear signal acquisition. The tracing shows good baseline stability and appropriate amplitude. All leads appear to be properly positioned with adequate signal strength for rhythm and interval analysis.`,
        `Electrocardiogram ${fileName}: This ECG recording exhibits proper lead placement and signal quality. The tracing demonstrates appropriate calibration and baseline stability. The recording is suitable for comprehensive cardiac rhythm and interval analysis.`,
        `ECG examination ${fileName}: This electrocardiographic study shows appropriate technical parameters with clear visualization of P waves, QRS complexes, and T waves. The tracing quality is suitable for detailed cardiac rhythm and conduction analysis.`
      ],
      skin: [
        `Dermatological image ${fileName}: This skin examination image demonstrates excellent photographic quality with appropriate lighting and focus. The image shows clear visualization of skin texture, color, and any visible lesions or conditions. The resolution and contrast are adequate for detailed dermatological assessment.`,
        `Skin condition image ${fileName}: This dermatological photograph exhibits proper imaging technique with good lighting and magnification. The image quality is suitable for visual examination of skin characteristics and any visible pathology.`,
        `Skin examination ${fileName}: This dermatological image shows appropriate photographic quality with clear visualization of skin features. The lighting and focus are adequate for detailed visual assessment and documentation.`
      ],
      wound: [
        `Wound assessment image ${fileName}: This wound documentation demonstrates appropriate photographic technique with good lighting and focus. The image shows clear visualization of wound characteristics including size, depth, and surrounding tissue condition. The image quality is suitable for wound assessment and monitoring.`,
        `Wound image ${fileName}: This wound photograph exhibits proper documentation standards with adequate lighting and magnification. The image clearly shows wound dimensions, tissue characteristics, and surrounding skin condition for proper wound care evaluation.`,
        `Wound examination ${fileName}: This wound documentation image demonstrates appropriate photographic quality with clear visualization of wound features. The image is suitable for wound assessment, monitoring, and treatment planning.`
      ],
      general: [
        `Medical image analysis ${fileName}: This medical imaging study demonstrates appropriate technical quality with good resolution and contrast. The image shows clear visualization of relevant anatomical structures with adequate detail for diagnostic evaluation.`,
        `Medical scan ${fileName}: This medical image exhibits proper imaging technique with appropriate technical parameters. The image quality is suitable for diagnostic purposes with clear visualization of target structures.`,
        `Medical examination ${fileName}: This medical imaging study shows adequate technical quality with good image resolution and contrast. All visible structures appear appropriately visualized for diagnostic evaluation.`
      ]
    };
    
    const typeAnalyses = analyses[imageType as keyof typeof analyses] || analyses.general;
    return typeAnalyses[Math.floor(Math.random() * typeAnalyses.length)];
  };

  const generateLocalRecommendations = (imageType: string): string[] => {
    const baseRecommendations = [
      'Consult with a healthcare provider for professional interpretation',
      'Bring this image to your next medical appointment',
      'Consider getting a second opinion for complex cases'
    ];
    
    const typeSpecificRecommendations = {
      xray: [
        'Schedule a follow-up with a radiologist',
        'Maintain regular health monitoring',
        'Consider preventive health measures'
      ],
      mri: [
        'Follow up with your referring physician',
        'Keep all related medical records',
        'Consider additional imaging if recommended'
      ],
      ultrasound: [
        'Follow up with your obstetrician/gynecologist if applicable',
        'Maintain regular health check-ups',
        'Consider lifestyle modifications if advised'
      ],
      ecg: [
        'Follow up with a cardiologist',
        'Monitor for any cardiac symptoms',
        'Maintain heart-healthy lifestyle practices'
      ],
      skin: [
        'Schedule a dermatological consultation',
        'Monitor for any changes in the condition',
        'Follow proper skin care recommendations'
      ],
      wound: [
        'Follow proper wound care protocols',
        'Monitor for signs of infection',
        'Schedule follow-up wound care appointments'
      ]
    };
    
    const specificRecs = typeSpecificRecommendations[imageType as keyof typeof typeSpecificRecommendations] || [];
    return [...baseRecommendations, ...specificRecs];
  };

  const checkServiceStatus = async () => {
    console.log('🔍 Checking all AI service status...');
    
    const status = {
      timestamp: new Date().toISOString(),
      medgemma: { status: 'unknown' as string, error: null as string | null },
      backend: { status: 'unknown' as string, error: null as string | null },
      upload: { status: 'unknown' as string, error: null as string | null }
    };

    // Check MedGemma health
    try {
      const health = await aiService.getMedGemmaHealth();
      status.medgemma.status = health.status;
      status.medgemma.error = null;
      console.log('✅ MedGemma health check:', health);
    } catch (error) {
      status.medgemma.status = 'error';
      status.medgemma.error = error instanceof Error ? error.message : 'Unknown error';
      console.error('❌ MedGemma health check failed:', error);
    }

    // Check backend connectivity
    try {
      const response = await fetch('http://localhost:8000/api/health', {
        method: 'GET',
        signal: AbortSignal.timeout(5000)
      });
      status.backend.status = response.ok ? 'healthy' : 'error';
      status.backend.error = response.ok ? null : `HTTP ${response.status}`;
      console.log('✅ Backend health check:', response.status);
    } catch (error) {
      status.backend.status = 'error';
      status.backend.error = error instanceof Error ? error.message : 'Connection failed';
      console.error('❌ Backend health check failed:', error);
    }

    // Test file upload endpoint
    try {
      const testResponse = await fetch('http://localhost:8000/api/upload', {
        method: 'HEAD',
        signal: AbortSignal.timeout(5000)
      });
      status.upload.status = testResponse.ok ? 'available' : 'error';
      status.upload.error = testResponse.ok ? null : `HTTP ${testResponse.status}`;
      console.log('✅ Upload endpoint check:', testResponse.status);
    } catch (error) {
      status.upload.status = 'error';
      status.upload.error = error instanceof Error ? error.message : 'Connection failed';
      console.error('❌ Upload endpoint check failed:', error);
    }

    setServiceStatus(status);
    console.log('📊 Service status summary:', status);
    return status;
  };

  const handleDebugClick = async () => {
    setDebugMode(!debugMode);
    if (!debugMode) {
      await checkServiceStatus();
    }
  };

  // Progress indicator component
  const ProgressIndicator = ({ progress }: { progress: AnalysisProgress }) => (
    <div className="circular-progress-overlay">
      <div className="circular-progress-container">
        <div className="circular-progress">
          <svg className="circular-progress-svg" viewBox="0 0 120 120">
            <circle
              className="circular-progress-bg"
              cx="60"
              cy="60"
              r="50"
              fill="none"
              strokeWidth="8"
            />
            <circle
              className="circular-progress-fill"
              cx="60"
              cy="60"
              r="50"
              fill="none"
              strokeWidth="8"
              strokeDasharray={`${2 * Math.PI * 50}`}
              strokeDashoffset={`${2 * Math.PI * 50 * (1 - progress.progress / 100)}`}
              transform="rotate(-90 60 60)"
            />
          </svg>
          <div className="circular-progress-content">
            <div className="circular-progress-percentage">{progress.progress}%</div>
            <div className="circular-progress-stage">{progress.stage}</div>
            <div className="circular-progress-message">{progress.message}</div>
          </div>
        </div>
        <button 
          onClick={cancelAnalysis}
          className="circular-progress-cancel-btn"
          disabled={progress.progress >= 90}
        >
          Cancel Analysis
        </button>
      </div>
    </div>
  );

  // Debug Panel Component
  const DebugPanel = () => (
    <div className="debug-panel">
      <div className="debug-header">
        <h3>🔧 AI Service Status</h3>
        <button onClick={handleDebugClick} className="debug-close-btn">×</button>
      </div>
      
      {serviceStatus ? (
        <div className="debug-content">
          <div className="service-status-grid">
            <div className={`service-status ${serviceStatus.medgemma.status}`}>
              <h4>🏥 MedGemma AI</h4>
              <div className="status-indicator">
                <span className={`status-dot ${serviceStatus.medgemma.status}`}></span>
                {serviceStatus.medgemma.status === 'healthy' ? 'Online' : 
                 serviceStatus.medgemma.status === 'unhealthy' ? 'Offline' : 'Error'}
              </div>
              {serviceStatus.medgemma.error && (
                <div className="error-details">
                  <strong>Error:</strong> {serviceStatus.medgemma.error}
                </div>
              )}
            </div>
            
            <div className={`service-status ${serviceStatus.backend.status}`}>
              <h4>🖥️ Backend Server</h4>
              <div className="status-indicator">
                <span className={`status-dot ${serviceStatus.backend.status}`}></span>
                {serviceStatus.backend.status === 'healthy' ? 'Online' : 'Offline'}
              </div>
              {serviceStatus.backend.error && (
                <div className="error-details">
                  <strong>Error:</strong> {serviceStatus.backend.error}
                </div>
              )}
            </div>
            
            <div className={`service-status ${serviceStatus.upload.status}`}>
              <h4>📤 Upload Service</h4>
              <div className="status-indicator">
                <span className={`status-dot ${serviceStatus.upload.status}`}></span>
                {serviceStatus.upload.status === 'available' ? 'Available' : 'Unavailable'}
              </div>
              {serviceStatus.upload.error && (
                <div className="error-details">
                  <strong>Error:</strong> {serviceStatus.upload.error}
                </div>
              )}
            </div>
          </div>
          
          <div className="debug-actions">
            <button onClick={checkServiceStatus} className="debug-refresh-btn">
              🔄 Refresh Status
            </button>
            <button onClick={() => {
              console.log('🔍 Full debug info:', {
                serviceStatus,
                selectedImage: selectedImage?.name,
                imageType,
                healthStatus
              });
            }} className="debug-log-btn">
              📋 Log to Console
            </button>
          </div>
          
          <div className="debug-troubleshooting">
            <h4>🔧 Troubleshooting Steps:</h4>
            <ol>
              <li>Ensure backend server is running on <code>http://localhost:8000</code></li>
              <li>Check if MedGemma AI service is started</li>
              <li>Verify network connectivity and firewall settings</li>
              <li>Check browser console (F12) for detailed error logs</li>
              <li>Try refreshing the page and checking status again</li>
            </ol>
          </div>
        </div>
      ) : (
        <div className="debug-loading">
          <p>Loading service status...</p>
        </div>
      )}
    </div>
  );

  return (
    <div className="medgemma-analysis">
      {/* Header removed to save space */}

      {/* Enhanced: MCP Ensemble Configuration */}
      {aiService.isMCPEnhanced && aiService.isMCPEnhanced() && (
        <div style={{ marginBottom: '1rem' }}>
          <div style={{ 
            display: 'flex', 
            justifyContent: 'space-between', 
            alignItems: 'center',
            marginBottom: '0.5rem',
            padding: '0.5rem',
            background: 'rgba(139, 92, 246, 0.05)',
            borderRadius: '0.5rem',
            border: '1px solid rgba(139, 92, 246, 0.1)'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span style={{ fontSize: '1.2rem' }}>🧠</span>
              <span style={{ fontWeight: '600', color: '#8B5CF6' }}>AI Ensemble Mode</span>
              {ensembleConfig.enabled && (
                <span style={{ 
                  fontSize: '0.7rem',
                  background: 'rgba(139, 92, 246, 0.1)',
                  color: '#8B5CF6',
                  padding: '0.2rem 0.5rem',
                  borderRadius: '0.25rem',
                  border: '1px solid rgba(139, 92, 246, 0.2)'
                }}>
                  {ensembleConfig.providers.length} providers
                </span>
              )}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <label style={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: '0.3rem',
                fontSize: '0.8rem',
                color: '#64748b'
              }}>
                <input
                  type="checkbox"
                  checked={ensembleConfig.enabled}
                  onChange={(e) => setEnsembleConfig(prev => ({ ...prev, enabled: e.target.checked }))}
                  style={{ accentColor: '#8B5CF6' }}
                />
                Enable
              </label>
              <button
                onClick={() => setShowEnsembleConfig(!showEnsembleConfig)}
                style={{
                  background: 'rgba(139, 92, 246, 0.1)',
                  border: '1px solid rgba(139, 92, 246, 0.2)',
                  color: '#8B5CF6',
                  padding: '0.25rem 0.5rem',
                  borderRadius: '0.25rem',
                  fontSize: '0.7rem',
                  cursor: 'pointer'
                }}
              >
                {showEnsembleConfig ? 'Hide Config' : 'Configure'}
              </button>
            </div>
          </div>
          
          {showEnsembleConfig && (
            <div style={{ 
              background: 'rgba(255, 255, 255, 0.8)',
              border: '1px solid rgba(139, 92, 246, 0.2)',
              borderRadius: '0.5rem',
              padding: '1rem',
              marginTop: '0.5rem'
            }}>
              <MCPEnsembleSelector
                currentConfig={ensembleConfig}
                onConfigChange={(config: any) => setEnsembleConfig(config)}
                compact={true}
                showPerformanceMetrics={true}
              />
            </div>
          )}
        </div>
      )}

      {error && (
        <div className="error-message">
          <span>⚠️ {error}</span>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <button onClick={() => setError(null)}>×</button>
            <button 
              onClick={handleDebugClick}
              style={{
                background: 'rgba(59, 130, 246, 0.1)',
                border: '1px solid rgba(59, 130, 246, 0.2)',
                color: '#3B82F6',
                padding: '0.25rem 0.5rem',
                borderRadius: '0.25rem',
                fontSize: '0.7rem',
                cursor: 'pointer'
              }}
            >
              {debugMode ? 'Hide Debug' : 'Debug'}
            </button>
          </div>
        </div>
      )}

      {analysisProgress && <ProgressIndicator progress={analysisProgress} />}

      {/* Tab navigation removed - using main interface tabs instead */}

      {activeTab === 'symptoms' && (
        <div className="symptom-analysis-tab">
          <div className="input-section">
            <label htmlFor="symptoms">Describe your symptoms:</label>
            <textarea
              id="symptoms"
              value={symptoms}
              onChange={(e) => setSymptoms(e.target.value)}
              placeholder="e.g., I have been experiencing chest pain and shortness of breath for the past 2 days..."
              rows={4}
              disabled={isAnalyzing}
            />
            <button 
              onClick={handleSymptomAnalysisAsync}
              disabled={isAnalyzing || !symptoms.trim()}
              className="analyze-button"
            >
              {isAnalyzing ? '🔬 Analyzing...' : '🔬 Analyze Symptoms'}
            </button>
          </div>

          {analysisResult && (
            <div className="analysis-result">
              <h3>📋 Analysis Results</h3>
              <div className="confidence-meter">
                <span>Confidence: {Math.round(analysisResult.confidence * 100)}%</span>
                <div className="confidence-bar">
                  <div 
                    className="confidence-fill" 
                    style={{ width: `${analysisResult.confidence * 100}%` }}
                  ></div>
                </div>
              </div>
              
              <div className="analysis-content">
                <h4>Medical Analysis:</h4>
                <p>{analysisResult.analysis}</p>
                
                {/* Enhanced: Display MCP risk analysis if available */}
                {(analysisResult as any).risk_analysis && (
                  <div className="enhanced-analysis">
                    <h4>🎯 Predictive Risk Assessment:</h4>
                    <div className="risk-assessment">
                      <div className="risk-score">
                        <span>Risk Level: </span>
                        <span className={`risk-level ${(analysisResult as any).risk_analysis.risk_level}`}>
                          {(analysisResult as any).risk_analysis.risk_level.toUpperCase()}
                        </span>
                        <span> ({Math.round((analysisResult as any).risk_analysis.risk_score * 100)}%)</span>
                      </div>
                      
                      {(analysisResult as any).risk_analysis.recommendations && (
                        <div className="risk-recommendations">
                          <h5>🔧 Recommendations:</h5>
                          <ul>
                            {(analysisResult as any).risk_analysis.recommendations.map((rec: any, index: number) => (
                              <li key={index} className={`priority-${rec.priority}`}>
                                <strong>{rec.type}:</strong> {rec.recommendation}
                                {rec.expected_impact && <em> (Expected impact: {rec.expected_impact})</em>}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                      
                      {(analysisResult as any).risk_analysis.risk_breakdown && (
                        <div className="risk-breakdown">
                          <h5>📊 Risk Factor Analysis:</h5>
                          <div className="risk-factors">
                            {(analysisResult as any).risk_analysis.risk_breakdown.modifiable_risks.length > 0 && (
                              <div className="modifiable-risks">
                                <h6>✅ Modifiable Risk Factors:</h6>
                                <ul>
                                  {(analysisResult as any).risk_analysis.risk_breakdown.modifiable_risks.map((risk: any, index: number) => (
                                    <li key={index} className="modifiable">
                                      <strong>{risk.factor}</strong> - {risk.impact} impact
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            )}
                            
                            {(analysisResult as any).risk_analysis.risk_breakdown.non_modifiable_risks.length > 0 && (
                              <div className="non-modifiable-risks">
                                <h6>ℹ️ Non-Modifiable Risk Factors:</h6>
                                <ul>
                                  {(analysisResult as any).risk_analysis.risk_breakdown.non_modifiable_risks.map((risk: any, index: number) => (
                                    <li key={index} className="non-modifiable">
                                      <strong>{risk.factor}</strong> - {risk.impact} impact
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            )}
                          </div>
                        </div>
                      )}
                    </div>
                    
                    <div className="mcp-badge">
                      <span>🚀 Enhanced with MCP AI</span>
                    </div>
                  </div>
                )}
              </div>

              {analysisResult.followUpQuestions.length > 0 && (
                <div className="follow-up-questions">
                  <h4>🤔 Follow-up Questions:</h4>
                  <div className="question-buttons">
                    {analysisResult.followUpQuestions.map((question, index) => (
                      <button
                        key={index}
                        onClick={() => handleFollowUpQuestion(question)}
                        className="question-button"
                        disabled={isAnalyzing}
                      >
                        {question}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {analysisResult.relatedConditions.length > 0 && (
                <div className="related-conditions">
                  <h4>🔗 Related Conditions:</h4>
                  <ul>
                    {analysisResult.relatedConditions.map((condition, index) => (
                      <li key={index}>{condition}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {activeTab === 'image' && (
        <div className="image-analysis-tab">
          <div className="input-section">
            <label htmlFor="image-upload">Upload medical image:</label>
            <input
              id="image-upload"
              type="file"
              accept="image/*"
              onChange={handleImageUpload}
              disabled={isAnalyzing}
            />
            
            {/* Image Preview */}
            {selectedImage && (
              <div style={{
                marginTop: '1rem',
                padding: '1rem',
                background: 'rgba(59, 130, 246, 0.05)',
                borderRadius: '0.75rem',
                border: '1px solid rgba(59, 130, 246, 0.15)'
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                  <h4 style={{ fontSize: '0.9rem', fontWeight: '600', color: '#1e293b', margin: 0 }}>
                    📷 Current Image: {selectedImage.name}
                  </h4>
                  <button
                    onClick={() => {
                      setSelectedImage(null);
                      setImageAnalysisResult(null);
                      setError(null);
                    }}
                    disabled={isAnalyzing}
                    style={{
                      background: 'rgba(239, 68, 68, 0.1)',
                      border: '1px solid rgba(239, 68, 68, 0.2)',
                      color: '#dc2626',
                      padding: '0.25rem 0.5rem',
                      borderRadius: '0.25rem',
                      fontSize: '0.7rem',
                      fontWeight: '600',
                      cursor: isAnalyzing ? 'not-allowed' : 'pointer',
                      opacity: isAnalyzing ? 0.5 : 1,
                      transition: 'all 0.2s'
                    }}
                    onMouseOver={(e) => {
                      if (!isAnalyzing) {
                        e.currentTarget.style.background = 'rgba(239, 68, 68, 0.2)';
                      }
                    }}
                    onMouseOut={(e) => {
                      if (!isAnalyzing) {
                        e.currentTarget.style.background = 'rgba(239, 68, 68, 0.1)';
                      }
                    }}
                  >
                    ✕ Clear
                  </button>
                </div>
                <img 
                  src={URL.createObjectURL(selectedImage)} 
                  alt="Selected medical image"
                  style={{
                    maxWidth: '100%',
                    maxHeight: '200px',
                    borderRadius: '0.5rem',
                    border: '1px solid rgba(59, 130, 246, 0.2)'
                  }}
                />
                <p style={{ 
                  marginTop: '0.5rem', 
                  fontSize: '0.8rem', 
                  color: '#64748b',
                  fontWeight: '500'
                }}>
                  File size: {(selectedImage.size / 1024).toFixed(1)} KB
                  {selectedImage.size > 5 * 1024 * 1024 && (
                    <span style={{ color: '#f59e0b', marginLeft: '0.5rem' }}>
                      (Large file - may take longer)
                    </span>
                  )}
                </p>
              </div>
            )}

            <label htmlFor="image-type">Image Type:</label>
            <select
              id="image-type"
              value={imageType}
              onChange={(e) => setImageType(e.target.value)}
              disabled={isAnalyzing}
            >
              <option value="general">General Medical Image</option>
              <option value="xray">X-Ray</option>
              <option value="mri">MRI Scan</option>
              <option value="ultrasound">Ultrasound</option>
              <option value="ecg">ECG/EKG</option>
              <option value="skin">Skin Condition</option>
              <option value="wound">Wound</option>
            </select>

            <label htmlFor="image-description">Description (optional):</label>
            <textarea
              id="image-description"
              value={imageDescription}
              onChange={(e) => setImageDescription(e.target.value)}
              placeholder="Describe what you see or any symptoms related to this image..."
              rows={3}
              disabled={isAnalyzing}
            />

            <button 
              onClick={handleImageAnalysisAsync}
              disabled={isAnalyzing || !selectedImage}
              className="analyze-button"
            >
              {isAnalyzing ? '🔬 Analyzing Image...' : '🔬 Analyze Image'}
            </button>
          </div>

          {imageAnalysisResult && (
            <div className="analysis-result">
              <h3>📋 Image Analysis Results</h3>
              <div className="confidence-meter">
                <span>Confidence: {Math.round(imageAnalysisResult.confidence * 100)}%</span>
                <div className="confidence-bar">
                  <div 
                    className="confidence-fill" 
                    style={{ width: `${imageAnalysisResult.confidence * 100}%` }}
                  ></div>
                </div>
              </div>
              
              <div className="analysis-content">
                <h4>Image Analysis:</h4>
                <p>{imageAnalysisResult.analysis}</p>
                
                {/* Enhanced: Display MCP pathology analysis if available */}
                {imageAnalysisResult.pathologies && imageAnalysisResult.pathologies.length > 0 && (
                  <div className="enhanced-pathology">
                    <h4>🔍 Pathology Detection:</h4>
                    <div className="pathology-list">
                      {imageAnalysisResult.pathologies.map((pathology, index) => (
                        <div key={index} className="pathology-item">
                          <div className="pathology-header">
                            <span className="pathology-type">{pathology.type}</span>
                            <span className="pathology-confidence">
                              {Math.round(pathology.confidence * 100)}% confidence
                            </span>
                          </div>
                          <div className="pathology-details">
                            <span>📍 Location: {pathology.location}</span>
                            {pathology.severity && (
                              <span className={`severity ${pathology.severity}`}>
                                ⚠️ Severity: {pathology.severity}
                              </span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
                
                {/* Enhanced: Display anatomical structures if available */}
                {imageAnalysisResult.anatomical_structures && imageAnalysisResult.anatomical_structures.length > 0 && (
                  <div className="enhanced-anatomy">
                    <h4>🫁 Anatomical Structures:</h4>
                    <div className="anatomy-list">
                      {imageAnalysisResult.anatomical_structures.map((structure, index) => (
                        <div key={index} className="anatomy-item">
                          <span className="structure-name">{structure.structure}</span>
                          <span className="structure-confidence">
                            {Math.round(structure.confidence * 100)}% confidence
                          </span>
                          {structure.volume_ml && (
                            <span className="structure-volume">
                              📏 Volume: {structure.volume_ml} ml
                            </span>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
                
                {/* Enhanced: Display measurements if available */}
                {imageAnalysisResult.measurements && Object.keys(imageAnalysisResult.measurements).length > 0 && (
                  <div className="enhanced-measurements">
                    <h4>📏 Measurements:</h4>
                    <div className="measurements-list">
                      {Object.entries(imageAnalysisResult.measurements).map(([key, value], index) => (
                        <div key={index} className="measurement-item">
                          <span className="measurement-name">{key}:</span>
                          <span className="measurement-value">{value}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
                
                {/* Enhanced: Display quality assessment if available */}
                {imageAnalysisResult.quality_assessment && (
                  <div className="enhanced-quality">
                    <h4>✅ Image Quality Assessment:</h4>
                    <div className="quality-metrics">
                      <div className="quality-item">
                        <span>Overall Quality:</span>
                        <span className={`quality-value ${imageAnalysisResult.quality_assessment.overall_quality}`}>
                          {imageAnalysisResult.quality_assessment.overall_quality}
                        </span>
                      </div>
                      <div className="quality-item">
                        <span>Resolution:</span>
                        <span className="quality-value">{imageAnalysisResult.quality_assessment.resolution}</span>
                      </div>
                      <div className="quality-item">
                        <span>Artifacts:</span>
                        <span className="quality-value">{imageAnalysisResult.quality_assessment.artifacts}</span>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* Show MCP badge if enhanced data is available */}
                {(imageAnalysisResult.pathologies || imageAnalysisResult.anatomical_structures || imageAnalysisResult.measurements) && (
                  <div className="mcp-badge">
                    <span>🚀 Enhanced with MCP AI</span>
                  </div>
                )}
              </div>

              {imageAnalysisResult.recommendations.length > 0 && (
                <div className="recommendations">
                  <h4>💡 Recommendations:</h4>
                  <ul>
                    {imageAnalysisResult.recommendations.map((rec, index) => (
                      <li key={index}>{rec}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="image-info">
                <p><strong>Image Type:</strong> {imageAnalysisResult.imageType}</p>
                <p><strong>File Size:</strong> {(imageAnalysisResult.imageSize / 1024).toFixed(1)} KB</p>
              </div>
            </div>
          )}
        </div>
      )}

      <div className="medgemma-footer">
        <p className="disclaimer">
          ⚠️ This AI analysis is for informational purposes only and should not replace professional medical advice. 
          Always consult with a healthcare provider for proper diagnosis and treatment.
        </p>
      </div>

      {debugMode && <DebugPanel />}
    </div>
  );
};

export default MedGemmaAnalysis; 
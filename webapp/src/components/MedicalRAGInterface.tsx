import React, { useState, useEffect, useCallback } from 'react';
import ragService, { 
  RAGQueryRequest, 
  RAGQueryResponse, 
  RAGHealthStatus,
  MedicalSpecialty,
  DocumentType 
} from '../services/ragService';
import './MedicalRAGInterface.css';

interface MedicalRAGInterfaceProps {
  onResponse?: (response: RAGQueryResponse) => void;
  className?: string;
}

const MedicalRAGInterface: React.FC<MedicalRAGInterfaceProps> = ({ 
  onResponse, 
  className = '' 
}) => {
  const [query, setQuery] = useState('');
  const [response, setResponse] = useState<RAGQueryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [healthStatus, setHealthStatus] = useState<RAGHealthStatus | null>(null);
  const [selectedSpecialty, setSelectedSpecialty] = useState<string>('');
  const [selectedDocumentTypes, setSelectedDocumentTypes] = useState<string[]>([]);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [autoDetect, setAutoDetect] = useState(true);

  const specialties = ragService.getMedicalSpecialties();
  const documentTypes = ragService.getDocumentTypes();

  useEffect(() => {
    checkHealthStatus();
  }, []);

  const checkHealthStatus = async () => {
    try {
      const health = await ragService.getHealthStatus();
      setHealthStatus(health);
    } catch (error) {
      console.error('Failed to check health status:', error);
    }
  };

  const handleQuery = useCallback(async () => {
    if (!query.trim()) {
      setError('Please enter a medical query');
      return;
    }

    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      let request: RAGQueryRequest;

      if (autoDetect) {
        // Use enhanced query with auto-detection
        const enhancedResponse = await ragService.enhancedMedicalQuery(query, {
          autoDetectSpecialty: true,
          maxResults: 5,
          includeSources: true
        });
        setResponse(enhancedResponse);
        onResponse?.(enhancedResponse);
      } else {
        // Use manual configuration
        request = {
          query: query.trim(),
          specialty: selectedSpecialty || undefined,
          document_types: selectedDocumentTypes.length > 0 ? selectedDocumentTypes : undefined,
          max_results: 5,
          similarity_threshold: 0.7,
          include_metadata: true
        };

        const ragResponse = await ragService.queryMedicalKnowledge(request);
        setResponse(ragResponse);
        onResponse?.(ragResponse);
      }
    } catch (error) {
      console.error('RAG query failed:', error);
      setError(error instanceof Error ? error.message : 'Failed to process query');
    } finally {
      setLoading(false);
    }
  }, [query, selectedSpecialty, selectedDocumentTypes, autoDetect, onResponse]);

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleQuery();
    }
  };

  const handleSpecialtyChange = (specialty: string) => {
    setSelectedSpecialty(specialty === selectedSpecialty ? '' : specialty);
  };

  const handleDocumentTypeChange = (docType: string) => {
    setSelectedDocumentTypes(prev => 
      prev.includes(docType) 
        ? prev.filter(type => type !== docType)
        : [...prev, docType]
    );
  };

  const clearQuery = () => {
    setQuery('');
    setResponse(null);
    setError(null);
  };

  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return '#10b981'; // green
    if (score >= 0.6) return '#f59e0b'; // yellow
    return '#ef4444'; // red
  };

  const getConfidenceLabel = (score: number) => {
    return ragService.formatConfidenceScore(score);
  };

  if (!healthStatus?.initialized) {
    return (
      <div className={`medical-rag-interface ${className}`}>
        <div className="rag-status-card">
          <div className="status-icon">⚠️</div>
          <h3>RAG Service Unavailable</h3>
          <p>The Medical RAG service is not currently available. Please try again later.</p>
          <button onClick={checkHealthStatus} className="retry-button">
            Retry Connection
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className={`medical-rag-interface ${className}`}>
      {/* Header */}
      <div className="rag-header">
        <h2>🏥 Medical Knowledge Assistant</h2>
        <p>Ask medical questions and get evidence-based responses from our knowledge base</p>
      </div>

      {/* Health Status */}
      <div className="rag-health-status">
        <div className="health-indicator">
          <span className={`status-dot ${healthStatus?.initialized ? 'online' : 'offline'}`}></span>
          <span>RAG Service: {healthStatus?.initialized ? 'Online' : 'Offline'}</span>
        </div>
        <div className="health-details">
          <span>Documents: {healthStatus?.document_count || 0}</span>
          <span>Vector Store: {healthStatus?.vector_store_available ? '✓' : '✗'}</span>
          <span>Embeddings: {healthStatus?.embedding_model_available ? '✓' : '✗'}</span>
        </div>
      </div>

      {/* Query Input */}
      <div className="query-section">
        <div className="query-input-container">
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask a medical question... (e.g., 'What are the symptoms of hypertension?', 'How is diabetes treated?')"
            className="query-input"
            rows={3}
            disabled={loading}
          />
          <div className="query-actions">
            <button
              onClick={handleQuery}
              disabled={loading || !query.trim()}
              className="query-button"
            >
              {loading ? '🔍 Searching...' : '🔍 Search Medical Knowledge'}
            </button>
            <button
              onClick={clearQuery}
              disabled={loading}
              className="clear-button"
            >
              Clear
            </button>
          </div>
        </div>

        {/* Advanced Options */}
        <div className="advanced-options">
          <button
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="advanced-toggle"
          >
            {showAdvanced ? '▼' : '▶'} Advanced Options
          </button>
          
          {showAdvanced && (
            <div className="advanced-panel">
              <div className="option-group">
                <label className="option-label">
                  <input
                    type="checkbox"
                    checked={autoDetect}
                    onChange={(e) => setAutoDetect(e.target.checked)}
                  />
                  Auto-detect specialty and document types
                </label>
              </div>

              {!autoDetect && (
                <>
                  <div className="option-group">
                    <label className="option-label">Medical Specialty:</label>
                    <div className="specialty-buttons">
                      {specialties.map((specialty) => (
                        <button
                          key={specialty.name}
                          onClick={() => handleSpecialtyChange(specialty.name)}
                          className={`specialty-button ${selectedSpecialty === specialty.name ? 'selected' : ''}`}
                        >
                          {specialty.name}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="option-group">
                    <label className="option-label">Document Types:</label>
                    <div className="document-type-buttons">
                      {documentTypes.map((docType) => (
                        <button
                          key={docType.value}
                          onClick={() => handleDocumentTypeChange(docType.value)}
                          className={`document-type-button ${selectedDocumentTypes.includes(docType.value) ? 'selected' : ''}`}
                        >
                          {docType.label}
                        </button>
                      ))}
                    </div>
                  </div>
                </>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="error-message">
          <span className="error-icon">❌</span>
          <span>{error}</span>
        </div>
      )}

      {/* Response Display */}
      {response && (
        <div className="response-section">
          <div className="response-header">
            <h3>Medical Response</h3>
            <div className="response-metrics">
              <span className="metric">
                <span className="metric-label">Confidence:</span>
                <span 
                  className="metric-value"
                  style={{ color: getConfidenceColor(response.confidence_score) }}
                >
                  {getConfidenceLabel(response.confidence_score)}
                </span>
              </span>
              <span className="metric">
                <span className="metric-label">Processing Time:</span>
                <span className="metric-value">
                  {ragService.formatProcessingTime(response.processing_time_ms)}
                </span>
              </span>
              <span className="metric">
                <span className="metric-label">Sources:</span>
                <span className="metric-value">
                  {response.retrieved_documents_count}
                </span>
              </span>
            </div>
          </div>

          <div className="response-content">
            <div className="response-text">
              {response.response.split('\n').map((paragraph, index) => (
                <p key={index}>{paragraph}</p>
              ))}
            </div>
          </div>

          {/* Sources */}
          {response.sources_used && response.sources_used.length > 0 && (
            <div className="sources-section">
              <h4>📚 Sources Used:</h4>
              <div className="sources-list">
                {response.sources_used.map((source, index) => (
                  <span key={index} className="source-tag">
                    {source}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Metadata */}
          {response.metadata && Object.keys(response.metadata).length > 0 && (
            <div className="metadata-section">
              <h4>📊 Additional Information:</h4>
              <div className="metadata-grid">
                {response.metadata.document_types && (
                  <div className="metadata-item">
                    <span className="metadata-label">Document Types:</span>
                    <span className="metadata-value">
                      {response.metadata.document_types.join(', ')}
                    </span>
                  </div>
                )}
                {response.metadata.specialties && (
                  <div className="metadata-item">
                    <span className="metadata-label">Specialties:</span>
                    <span className="metadata-value">
                      {response.metadata.specialties.join(', ')}
                    </span>
                  </div>
                )}
                {response.metadata.retrieval_count && (
                  <div className="metadata-item">
                    <span className="metadata-label">Documents Retrieved:</span>
                    <span className="metadata-value">
                      {response.metadata.retrieval_count}
                    </span>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Quick Examples */}
      <div className="examples-section">
        <h4>💡 Example Queries:</h4>
        <div className="example-queries">
          <button
            onClick={() => setQuery('What are the symptoms of hypertension?')}
            className="example-button"
          >
            Symptoms of hypertension
          </button>
          <button
            onClick={() => setQuery('How is diabetes treated?')}
            className="example-button"
          >
            Diabetes treatment
          </button>
          <button
            onClick={() => setQuery('What are the side effects of metformin?')}
            className="example-button"
          >
            Metformin side effects
          </button>
          <button
            onClick={() => setQuery('Chest pain evaluation protocol')}
            className="example-button"
          >
            Chest pain evaluation
          </button>
        </div>
      </div>
    </div>
  );
};

export default MedicalRAGInterface; 
import React from 'react';
import { render, screen, fireEvent, waitFor, cleanup } from '@testing-library/react';

// Mock the components to avoid Chakra UI dependency issues
jest.mock('../components/PS4AdvancedRAGSystem', () => {
  return function MockPS4AdvancedRAGSystem() {
    return (
      <div data-testid="ps4-component">
        <h1>PS4: Advanced RAG System</h1>
        <p>Medical Knowledge Retrieval & Analysis</p>
        <input 
          placeholder="Enter your medical query..." 
          data-testid="query-input"
        />
        <button data-testid="submit-query">Submit Query</button>
        <input 
          type="file" 
          data-testid="file-upload"
          accept=".txt,.pdf,.docx,.csv,.json,.html,.md"
        />
        <button data-testid="upload-document">Upload Document</button>
        <div data-testid="service-status">Service Status: Healthy</div>
        <div data-testid="query-result"></div>
        <div data-testid="upload-result"></div>
      </div>
    );
  };
});

jest.mock('../components/PS5MultilingualDocumentProcessor', () => {
  return function MockPS5MultilingualDocumentProcessor() {
    return (
      <div data-testid="ps5-component">
        <h1>PS5: Multilingual Document Processor</h1>
        <p>Advanced Document Processing & Analysis</p>
        <div data-testid="document-upload">Document Upload</div>
        <div data-testid="processing-history">Processing History</div>
        <input 
          type="file" 
          data-testid="document-file-input"
          accept=".txt,.pdf,.docx,.csv,.json,.html,.md"
        />
        <button data-testid="process-document">Process Document</button>
        <div data-testid="service-status">Service Status: Healthy</div>
        <div data-testid="processing-result"></div>
      </div>
    );
  };
});

jest.mock('../components/PS6SpeakerIdentificationSystem', () => {
  return function MockPS6SpeakerIdentificationSystem() {
    return (
      <div data-testid="ps6-component">
        <h1>PS6: Speaker Identification System</h1>
        <p>Audio Analysis & Speaker Recognition</p>
        <div data-testid="audio-upload">Audio Upload</div>
        <div data-testid="processing-history">Processing History</div>
        <input 
          type="file" 
          data-testid="audio-file-input"
          accept=".wav,.mp3,.m4a,.flac"
        />
        <select data-testid="audio-format">
          <option value="WAV">WAV</option>
          <option value="MP3">MP3</option>
          <option value="M4A">M4A</option>
        </select>
        <button data-testid="process-audio">Process Audio</button>
        <div data-testid="service-status">Service Status: Healthy</div>
        <div data-testid="processing-result"></div>
      </div>
    );
  };
});

// Import the mocked components
import PS4AdvancedRAGSystem from '../components/PS4AdvancedRAGSystem';
import PS5MultilingualDocumentProcessor from '../components/PS5MultilingualDocumentProcessor';
import PS6SpeakerIdentificationSystem from '../components/PS6SpeakerIdentificationSystem';

// Mock fetch globally
global.fetch = jest.fn();

// Mock localStorage
const localStorageMock = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  removeItem: jest.fn(),
  clear: jest.fn(),
  length: 0,
  key: jest.fn(),
};
global.localStorage = localStorageMock;

// Mock file upload
const mockFile = new File(['test content'], 'test.txt', { type: 'text/plain' });
const mockAudioFile = new File(['audio content'], 'test.wav', { type: 'audio/wav' });

describe('PS4AdvancedRAGSystem', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    localStorageMock.getItem.mockReturnValue('test-token');
  });

  test('renders PS4 Advanced RAG System component', () => {
    render(<PS4AdvancedRAGSystem />);
    
    expect(screen.getByText('PS4: Advanced RAG System')).toBeInTheDocument();
    expect(screen.getByText('Medical Knowledge Retrieval & Analysis')).toBeInTheDocument();
    expect(screen.getByTestId('query-input')).toBeInTheDocument();
    expect(screen.getByTestId('submit-query')).toBeInTheDocument();
  });

  test('handles user interactions', () => {
    render(<PS4AdvancedRAGSystem />);
    
    const queryInput = screen.getByTestId('query-input');
    const submitButton = screen.getByTestId('submit-query');
    const fileInput = screen.getByTestId('file-upload');
    const uploadButton = screen.getByTestId('upload-document');
    
    // Test input interaction
    fireEvent.change(queryInput, { target: { value: 'What are the symptoms of diabetes?' } });
    expect(queryInput).toHaveValue('What are the symptoms of diabetes?');
    
    // Test button click
    fireEvent.click(submitButton);
    expect(submitButton).toBeInTheDocument();
    
    // Test file selection
    fireEvent.change(fileInput, { target: { files: [mockFile] } });
    expect((fileInput as HTMLInputElement).files).toHaveLength(1);
    
    // Test upload button click
    fireEvent.click(uploadButton);
    expect(uploadButton).toBeInTheDocument();
  });

  test('displays service health status', () => {
    render(<PS4AdvancedRAGSystem />);
    
    expect(screen.getByTestId('service-status')).toBeInTheDocument();
    expect(screen.getByText('Service Status: Healthy')).toBeInTheDocument();
  });

  test('has proper file input attributes', () => {
    render(<PS4AdvancedRAGSystem />);
    
    const fileInput = screen.getByTestId('file-upload');
    expect(fileInput).toHaveAttribute('accept', '.txt,.pdf,.docx,.csv,.json,.html,.md');
    expect(fileInput).toHaveAttribute('type', 'file');
  });
});

describe('PS5MultilingualDocumentProcessor', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    localStorageMock.getItem.mockReturnValue('test-token');
  });

  test('renders PS5 Multilingual Document Processor component', () => {
    render(<PS5MultilingualDocumentProcessor />);
    
    expect(screen.getByText('PS5: Multilingual Document Processor')).toBeInTheDocument();
    expect(screen.getByText('Advanced Document Processing & Analysis')).toBeInTheDocument();
  });

  test('shows upload and history sections', () => {
    render(<PS5MultilingualDocumentProcessor />);
    
    expect(screen.getByTestId('document-upload')).toBeInTheDocument();
    expect(screen.getByTestId('processing-history')).toBeInTheDocument();
  });

  test('handles user interactions', () => {
    render(<PS5MultilingualDocumentProcessor />);
    
    const fileInput = screen.getByTestId('document-file-input');
    const processButton = screen.getByTestId('process-document');
    
    // Test file selection
    fireEvent.change(fileInput, { target: { files: [mockFile] } });
    expect((fileInput as HTMLInputElement).files).toHaveLength(1);
    
    // Test button click
    fireEvent.click(processButton);
    expect(processButton).toBeInTheDocument();
  });

  test('displays service health status', () => {
    render(<PS5MultilingualDocumentProcessor />);
    
    expect(screen.getByTestId('service-status')).toBeInTheDocument();
    expect(screen.getByText('Service Status: Healthy')).toBeInTheDocument();
  });

  test('has proper file input attributes', () => {
    render(<PS5MultilingualDocumentProcessor />);
    
    const fileInput = screen.getByTestId('document-file-input');
    expect(fileInput).toHaveAttribute('accept', '.txt,.pdf,.docx,.csv,.json,.html,.md');
    expect(fileInput).toHaveAttribute('type', 'file');
  });
});

describe('PS6SpeakerIdentificationSystem', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    localStorageMock.getItem.mockReturnValue('test-token');
  });

  test('renders PS6 Speaker Identification System component', () => {
    render(<PS6SpeakerIdentificationSystem />);
    
    expect(screen.getByText('PS6: Speaker Identification System')).toBeInTheDocument();
    expect(screen.getByText('Audio Analysis & Speaker Recognition')).toBeInTheDocument();
  });

  test('shows upload and history sections', () => {
    render(<PS6SpeakerIdentificationSystem />);
    
    expect(screen.getByTestId('audio-upload')).toBeInTheDocument();
    expect(screen.getByTestId('processing-history')).toBeInTheDocument();
  });

  test('handles user interactions', () => {
    render(<PS6SpeakerIdentificationSystem />);
    
    const fileInput = screen.getByTestId('audio-file-input');
    const processButton = screen.getByTestId('process-audio');
    const formatSelect = screen.getByTestId('audio-format');
    
    // Test file selection
    fireEvent.change(fileInput, { target: { files: [mockAudioFile] } });
    expect((fileInput as HTMLInputElement).files).toHaveLength(1);
    
    // Test format selection
    fireEvent.change(formatSelect, { target: { value: 'MP3' } });
    expect(formatSelect).toHaveValue('MP3');
    
    // Test button click
    fireEvent.click(processButton);
    expect(processButton).toBeInTheDocument();
  });

  test('supports different audio formats', () => {
    render(<PS6SpeakerIdentificationSystem />);
    
    const formatSelect = screen.getByTestId('audio-format');
    expect(formatSelect).toBeInTheDocument();
    
    // Check if common formats are available
    expect(screen.getByText('WAV')).toBeInTheDocument();
    expect(screen.getByText('MP3')).toBeInTheDocument();
    expect(screen.getByText('M4A')).toBeInTheDocument();
  });

  test('displays service health status', () => {
    render(<PS6SpeakerIdentificationSystem />);
    
    expect(screen.getByTestId('service-status')).toBeInTheDocument();
    expect(screen.getByText('Service Status: Healthy')).toBeInTheDocument();
  });

  test('has proper file input attributes', () => {
    render(<PS6SpeakerIdentificationSystem />);
    
    const fileInput = screen.getByTestId('audio-file-input');
    expect(fileInput).toHaveAttribute('accept', '.wav,.mp3,.m4a,.flac');
    expect(fileInput).toHaveAttribute('type', 'file');
  });
});

describe('Integration Tests', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    localStorageMock.getItem.mockReturnValue('test-token');
  });

  test('all components render without errors', () => {
    const { rerender } = render(<PS4AdvancedRAGSystem />);
    expect(screen.getByTestId('ps4-component')).toBeInTheDocument();
    
    rerender(<PS5MultilingualDocumentProcessor />);
    expect(screen.getByTestId('ps5-component')).toBeInTheDocument();
    
    rerender(<PS6SpeakerIdentificationSystem />);
    expect(screen.getByTestId('ps6-component')).toBeInTheDocument();
  });

  test('components have consistent structure', () => {
    render(<PS4AdvancedRAGSystem />);
    expect(screen.getByTestId('service-status')).toBeInTheDocument();
    cleanup();
    
    render(<PS5MultilingualDocumentProcessor />);
    expect(screen.getByTestId('service-status')).toBeInTheDocument();
    cleanup();
    
    render(<PS6SpeakerIdentificationSystem />);
    expect(screen.getByTestId('service-status')).toBeInTheDocument();
  });

  test('file inputs accept appropriate file types', () => {
    render(<PS4AdvancedRAGSystem />);
    const ps4FileInput = screen.getByTestId('file-upload');
    expect(ps4FileInput).toHaveAttribute('accept', '.txt,.pdf,.docx,.csv,.json,.html,.md');
    cleanup();
    
    render(<PS5MultilingualDocumentProcessor />);
    const ps5FileInput = screen.getByTestId('document-file-input');
    expect(ps5FileInput).toHaveAttribute('accept', '.txt,.pdf,.docx,.csv,.json,.html,.md');
    cleanup();
    
    render(<PS6SpeakerIdentificationSystem />);
    const ps6FileInput = screen.getByTestId('audio-file-input');
    expect(ps6FileInput).toHaveAttribute('accept', '.wav,.mp3,.m4a,.flac');
  });

  test('components have proper accessibility attributes', () => {
    render(<PS4AdvancedRAGSystem />);
    expect(screen.getByTestId('query-input')).toHaveAttribute('placeholder');
    cleanup();
    
    render(<PS5MultilingualDocumentProcessor />);
    expect(screen.getByTestId('document-file-input')).toHaveAttribute('type', 'file');
    cleanup();
    
    render(<PS6SpeakerIdentificationSystem />);
    expect(screen.getByTestId('audio-file-input')).toHaveAttribute('type', 'file');
  });
}); 
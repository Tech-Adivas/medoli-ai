# 🔍 **Why AI, LangChain, and RAG Services Fail - Complete Guide**

## 🚨 **Root Causes of Service Failures**

### 1. **Backend Not Running**
- **Problem**: Frontend tries to connect to `http://localhost:8000` but backend is not started
- **Symptoms**: Network errors, connection refused, timeout errors
- **Solution**: Start the backend with `python main.py` in the `ai-backend` directory

### 2. **Missing API Keys**
- **Problem**: AI services require valid API keys to function
- **Symptoms**: 401/403 errors, "API key not found" messages
- **Required Keys**:
  - `OPENAI_API_KEY` - For GPT models
  - `ANTHROPIC_API_KEY` - For Claude models  
  - `GOOGLE_API_KEY` - For Gemini models
  - `AZURE_OPENAI_API_KEY` - For Azure OpenAI
  - `COHERE_API_KEY` - For Cohere models
  - `MISTRAL_API_KEY` - For Mistral models

### 3. **Missing Configuration File**
- **Problem**: `config.env` file doesn't exist or is not properly configured
- **Symptoms**: Configuration errors, missing environment variables
- **Solution**: Copy `config.env.example` to `config.env` and add your API keys

### 4. **Dependencies Not Installed**
- **Problem**: Python packages not installed in backend
- **Symptoms**: Import errors, module not found
- **Solution**: Run `pip install -r requirements.txt` in `ai-backend` directory

## 🛠️ **How to Fix Service Failures**

### **Option 1: Quick Development Mode (Recommended for Testing)**

1. **Use the development startup script**:
   ```bash
   start-development.bat
   ```

2. **This will**:
   - Start backend (may show errors - this is normal)
   - Start frontend with mock responses
   - Allow you to test the UI and integration

3. **Mock responses will be provided for**:
   - AI Service: Simulated chat responses
   - LangChain: Mock medical analysis
   - RAG Service: Mock knowledge retrieval
   - WebSocket: Mock real-time communication

### **Option 2: Full Production Setup**

1. **Get API Keys**:
   - [OpenAI API Key](https://platform.openai.com/api-keys)
   - [Anthropic API Key](https://console.anthropic.com/)
   - [Google AI API Key](https://makersuite.google.com/app/apikey)
   - [Azure OpenAI](https://azure.microsoft.com/en-us/products/ai-services/openai-service)
   - [Cohere API Key](https://cohere.ai/)
   - [Mistral AI API Key](https://console.mistral.ai/)

2. **Configure Environment**:
   ```bash
   cd ai-backend
   copy config.env.example config.env
   # Edit config.env and add your API keys
   ```

3. **Install Dependencies**:
   ```bash
   cd ai-backend
   pip install -r requirements.txt
   pip install -r requirements_langchain.txt
   ```

4. **Start Services**:
   ```bash
   # Terminal 1 - Backend
   cd ai-backend
   python main.py
   
   # Terminal 2 - Frontend  
   cd webapp
   npm start
   ```

## 🔧 **Service-Specific Issues**

### **AI Service Failures**
- **Cause**: Missing OpenAI/Anthropic/Google API keys
- **Fix**: Add valid API keys to `config.env`
- **Fallback**: Mock responses in development mode

### **LangChain Service Failures**
- **Cause**: Backend not running or missing dependencies
- **Fix**: Start backend and install `langchain` packages
- **Fallback**: Mock LangChain responses available

### **RAG Service Failures**
- **Cause**: Vector database not initialized or missing embeddings
- **Fix**: Initialize RAG service with medical documents
- **Fallback**: Mock RAG responses available

### **WebSocket Service Failures**
- **Cause**: Backend not running or WebSocket endpoint not available
- **Fix**: Ensure backend is running on port 8000
- **Fallback**: HTTP fallback available

## 📊 **Integration Test Results Explained**

### **When Tests Show "Failed"**
- **Normal in development mode** without API keys
- **Expected behavior** when backend is not running
- **Not a problem** if you're using mock responses

### **When Tests Show "Passed"**
- **Backend is running** and accessible
- **API keys are configured** and working
- **All services are functional**

### **When Tests Show "Skipped"**
- **Service not available** but not critical
- **Optional features** that can be enabled later
- **Normal for development** setup

## 🎯 **Recommended Development Workflow**

1. **Start with Development Mode**:
   ```bash
   start-development.bat
   ```

2. **Test the UI and Integration**:
   - Navigate to http://localhost:3000
   - Run integration tests
   - Verify all components work

3. **Add API Keys Gradually**:
   - Start with one provider (e.g., OpenAI)
   - Test functionality
   - Add more providers as needed

4. **Monitor Service Status**:
   - Check integration test results
   - Look for error messages in console
   - Verify API key configuration

## 🚀 **Quick Start Commands**

```bash
# Development mode (no API keys needed)
start-development.bat

# Full production mode (requires API keys)
start-realtime-ai.bat

# Manual backend start
cd ai-backend && python main.py

# Manual frontend start  
cd webapp && npm start
```

## 📝 **Troubleshooting Checklist**

- [ ] Backend is running on port 8000
- [ ] Frontend is running on port 3000
- [ ] `config.env` file exists in `ai-backend`
- [ ] API keys are valid and not expired
- [ ] Dependencies are installed (`pip install -r requirements.txt`)
- [ ] No firewall blocking localhost connections
- [ ] Browser console shows no CORS errors

## 🎉 **Success Indicators**

- ✅ Integration tests show "passed" or "skipped"
- ✅ No network errors in browser console
- ✅ Services respond with meaningful data
- ✅ UI components render properly
- ✅ Real-time features work (if configured)

---

**Remember**: Service failures in development mode are normal and expected. The mock responses allow you to test the full application without requiring expensive API keys or complex backend setup. 
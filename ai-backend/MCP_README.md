# MCP (Model Context Protocol) Integration for Medoli AI

This document explains how to use MCP in your Medoli AI application for standardized AI model interactions and medical tool integration.

## What is MCP?

MCP (Model Context Protocol) is a standardized protocol for connecting AI models with external tools and data sources. It provides:

- **Standardized AI Interactions**: Unified interface for multiple AI providers
- **Tool Integration**: Connect external tools and data sources
- **Compliance**: Built-in support for medical compliance (HIPAA, GDPR)
- **Scalability**: Easy to add new providers and tools

## Why Use MCP in Medoli AI?

Your application already uses multiple AI providers (OpenAI, Anthropic, Google, Cohere, Mistral). MCP provides:

1. **Unified Interface**: Single API for all AI providers
2. **Ensemble Mode**: Combine multiple providers for better results
3. **Medical Tools**: Specialized tools for medical knowledge, patient data, diagnostics
4. **Compliance**: Built-in HIPAA and GDPR compliance checks
5. **Extensibility**: Easy to add new tools and providers

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI App   │───▶│   MCP Client    │───▶│   MCP Server    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   AI Providers  │    │  Medical Tools  │
                       │                 │    │                 │
                       │ • OpenAI        │    │ • Knowledge     │
                       │ • Anthropic     │    │ • Patient Data  │
                       │ • Google        │    │ • Diagnostics   │
                       │ • Cohere        │    │ • Compliance    │
                       │ • Mistral       │    └─────────────────┘
                       └─────────────────┘
```

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   Your existing `config.env` already contains the necessary API keys and settings.

3. **Start MCP Server**:
   ```bash
   python mcp_server.py
   ```

## Usage

### 1. Basic Text Generation

```python
from mcp_client import get_mcp_client

async def generate_text():
    client = await get_mcp_client()
    
    # Single provider
    result = await client.generate_text(
        prompt="Explain diabetes symptoms",
        model="openai",
        temperature=0.7
    )
    
    # Ensemble mode (multiple providers)
    result = await client.generate_text(
        prompt="Explain diabetes symptoms",
        use_ensemble=True,
        temperature=0.7
    )
    
    print(result)
```

### 2. Medical Queries with Compliance

```python
async def medical_query():
    client = await get_mcp_client()
    
    result = await client.medical_query(
        query="What are the symptoms of diabetes?",
        patient_context={
            "age": 45,
            "existing_conditions": ["hypertension"]
        }
    )
    
    print(result)
```

### 3. Using Medical Tools

```python
async def use_medical_tools():
    client = await get_mcp_client()
    
    # Get medical knowledge
    knowledge = await client.get_medical_knowledge("diabetes symptoms")
    
    # Get patient data (with compliance checks)
    patient_data = await client.get_patient_data("P001")
    
    # Run diagnostic analysis
    diagnosis = await client.run_diagnostic(
        symptoms=["fever", "cough"],
        patient_data={"age": 30, "conditions": []}
    )
    
    # Check compliance
    compliance = await client.check_compliance(
        action="access_patient_data",
        context={"user_role": "doctor", "patient_consent": True}
    )
```

### 4. REST API Endpoints

The MCP integration provides REST API endpoints:

```bash
# List available tools
GET /mcp/tools

# Generate text
POST /mcp/generate
{
    "prompt": "Explain diabetes",
    "use_ensemble": true
}

# Medical query
POST /mcp/medical/query
{
    "query": "What are diabetes symptoms?",
    "patient_context": {"age": 45}
}

# Execute specific tool
POST /mcp/tools/execute
{
    "tool_name": "diagnostic",
    "parameters": {
        "symptoms": ["fever", "cough"]
    }
}
```

## Configuration

### MCP Settings

Configure MCP behavior in `mcp_config.py`:

```python
# Enable/disable features
enable_ensemble_mode = True
enable_medical_tools = True
enable_compliance = True

# Performance settings
timeout_seconds = 30
max_retries = 3
concurrent_requests = 10
```

### Provider Priorities

Set provider priorities for ensemble mode:

```python
provider_priorities = {
    "openai": 1,      # Highest priority
    "anthropic": 2,
    "google": 3,
    "cohere": 4,
    "mistral": 5      # Lowest priority
}
```

## Medical Tools

### 1. Medical Knowledge Tool

- **Purpose**: Retrieve medical knowledge and context
- **Sources**: PubMed, medical ontologies, clinical guidelines
- **Usage**: Search for medical information and get structured results

### 2. Patient Data Tool

- **Purpose**: Access patient data with compliance checks
- **Features**: HIPAA compliance, audit logging, encryption
- **Usage**: Retrieve patient records with proper authorization

### 3. Diagnostic Tool

- **Purpose**: Run diagnostic analysis based on symptoms
- **Features**: Symptom pattern matching, severity assessment
- **Usage**: Analyze symptoms and suggest possible conditions

### 4. Compliance Tool

- **Purpose**: Check compliance with medical regulations
- **Standards**: HIPAA, GDPR, local regulations
- **Usage**: Validate actions before execution

## Security and Compliance

### HIPAA Compliance

- Patient data encryption
- Access control and audit logging
- Data retention policies
- Secure transmission

### GDPR Compliance

- Data minimization
- Explicit consent handling
- Right to erasure
- Lawful basis verification

### Audit Logging

All MCP operations are logged for compliance:

```python
# Example audit log entry
{
    "timestamp": "2024-01-15T10:30:00Z",
    "user_id": "doctor_123",
    "action": "access_patient_data",
    "patient_id": "P001",
    "compliance_check": "passed",
    "encryption": "enabled"
}
```

## Monitoring and Health Checks

### Health Check Endpoint

```bash
GET /mcp/health
```

Response:
```json
{
    "status": "healthy",
    "mcp_server": "connected",
    "available_tools": 4,
    "providers": ["openai", "anthropic", "google"]
}
```

### Monitoring Metrics

- MCP server status
- Tool availability
- Provider response times
- Compliance check results
- Error rates

## Troubleshooting

### Common Issues

1. **MCP Server Not Starting**:
   - Check Python dependencies
   - Verify API keys in config.env
   - Check port availability

2. **Tool Execution Failures**:
   - Verify tool configuration
   - Check parameter schemas
   - Review error logs

3. **Compliance Check Failures**:
   - Verify user permissions
   - Check patient consent
   - Review audit logs

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Best Practices

1. **Always Use Compliance Checks**: For medical data access
2. **Implement Proper Error Handling**: Graceful degradation
3. **Monitor Performance**: Track response times and success rates
4. **Regular Security Audits**: Review access logs and compliance
5. **Backup and Recovery**: Regular backups of MCP configuration

## Future Enhancements

1. **Additional Medical Tools**:
   - Radiology analysis
   - Lab result interpretation
   - Drug interaction checking

2. **Advanced AI Features**:
   - Multi-modal AI (text + images)
   - Real-time streaming
   - Custom model fine-tuning

3. **Enhanced Compliance**:
   - Additional regulatory standards
   - Automated compliance reporting
   - Risk assessment tools

## Support

For issues and questions:

1. Check the logs in `logs/mcp.log`
2. Review the configuration in `mcp_config.py`
3. Test individual components using the health check endpoint
4. Contact the development team for complex issues

---

This MCP integration provides a robust, compliant, and scalable foundation for your medical AI application while maintaining the flexibility to work with multiple AI providers and specialized medical tools. 
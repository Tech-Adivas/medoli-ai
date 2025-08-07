# Autonomous Agents Integration Guide

This guide provides comprehensive instructions for integrating the autonomous agents with your existing Medoli AI system.

## 🚀 Quick Start Integration

### 1. **Automatic Integration (Recommended)**

The autonomous agents are designed to integrate seamlessly with your existing system. Simply start your application and the integration will be automatic:

```bash
# Start your existing Medoli AI application
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The autonomous agents will be automatically available through the new API endpoints.

### 2. **Verify Integration**

Check that the integration is working:

```bash
# Check system status
curl http://localhost:8000/autonomous-status

# Check health
curl http://localhost:8000/health
```

## 📋 Integration Components

### **New Files Added:**

1. **`app/services/autonomous_integration_service.py`** - Main integration service
2. **`app/api/autonomous_endpoints.py`** - New API endpoints for autonomous agents
3. **`app/services/autonomous_agents/`** - Complete autonomous agents system
4. **Updated `app/main.py`** - Enhanced main application
5. **Updated `app/services/enhanced_rbac_service.py`** - Added autonomous permissions

### **Integration Points:**

- ✅ **Clinical Documentation Service** - Enhanced with autonomous capabilities
- ✅ **Voice Processing** - Integrated autonomous voice processing
- ✅ **Quality Assurance** - Autonomous quality validation
- ✅ **Workflow Management** - Autonomous workflow orchestration
- ✅ **RBAC System** - Added autonomous agent permissions
- ✅ **API Endpoints** - New autonomous endpoints
- ✅ **Authentication** - Autonomous agent authentication

## 🔧 Configuration

### **Environment Variables**

Add these to your `.env` file:

```bash
# Autonomous Agents Configuration
AUTONOMOUS_AGENTS_ENABLED=true
AUTONOMOUS_CONFIDENCE_THRESHOLD=0.8
AUTONOMOUS_APPROVAL_ENABLED=true
AUTONOMOUS_ESCALATION_ENABLED=true
AUTONOMOUS_TIMEOUT=300
AUTONOMOUS_MAX_RETRIES=3

# Integration Settings
INTEGRATION_MODE=autonomous
FALLBACK_TO_EXISTING=true
AUTONOMOUS_MONITORING=true
```

### **Application Configuration**

Update your `app/config.py`:

```python
# Add autonomous agents configuration
AUTONOMOUS_AGENTS_ENABLED = os.getenv("AUTONOMOUS_AGENTS_ENABLED", "true").lower() == "true"
AUTONOMOUS_CONFIDENCE_THRESHOLD = float(os.getenv("AUTONOMOUS_CONFIDENCE_THRESHOLD", "0.8"))
AUTONOMOUS_APPROVAL_ENABLED = os.getenv("AUTONOMOUS_APPROVAL_ENABLED", "true").lower() == "true"
AUTONOMOUS_ESCALATION_ENABLED = os.getenv("AUTONOMOUS_ESCALATION_ENABLED", "true").lower() == "true"
AUTONOMOUS_TIMEOUT = int(os.getenv("AUTONOMOUS_TIMEOUT", "300"))
AUTONOMOUS_MAX_RETRIES = int(os.getenv("AUTONOMOUS_MAX_RETRIES", "3"))
```

## 🔌 API Integration

### **New Autonomous Endpoints**

The integration adds these new endpoints to your existing API:

#### **1. Autonomous Documentation Generation**
```http
POST /api/v2/autonomous/generate-document
```

**Request:**
```json
{
  "request": {
    "document_type": "progress_note",
    "template": "cardiology",
    "priority": "routine",
    "patient_context": {
      "patient_id": "12345",
      "mrn": "MRN12345",
      "name": "John Doe",
      "age": 45,
      "gender": "M"
    },
    "clinical_findings": {
      "subjective": "Patient reports chest pain",
      "objective": "EKG shows ST elevation",
      "assessment": "Acute STEMI",
      "plan": "Immediate cardiac catheterization"
    },
    "voice_input": "Patient reports chest pain for 2 hours..."
  },
  "provider_id": "DR_SMITH",
  "enable_autonomous": true
}
```

**Response:**
```json
{
  "success": true,
  "result": {
    "document": "PROGRESS NOTE - CARDIOLOGY\n\nDate: 2024-01-15...",
    "autonomous_generated": true,
    "quality_score": 0.95,
    "compliance_status": true,
    "autonomous_approved": true
  },
  "autonomous_used": true
}
```

#### **2. Autonomous Voice Processing**
```http
POST /api/v2/autonomous/process-voice
```

**Request:**
```json
{
  "voice_input": "Patient reports chest pain for 2 hours, EKG shows ST elevation",
  "document_type": "emergency_note",
  "patient_context": {
    "patient_id": "12345",
    "mrn": "MRN12345",
    "name": "John Doe"
  },
  "provider_id": "DR_SMITH"
}
```

#### **3. Complete Autonomous Workflow**
```http
POST /api/v2/autonomous/complete-workflow
```

**Request:**
```json
{
  "patient_id": "12345",
  "provider_id": "DR_SMITH",
  "encounter_type": "emergency",
  "specialty": "cardiology",
  "urgency": "critical",
  "voice_input": "Patient reports chest pain...",
  "triggers": ["emergency_admission", "cardiac_symptoms"]
}
```

#### **4. System Status and Monitoring**
```http
GET /api/v2/autonomous/system-status
GET /api/v2/autonomous/performance-metrics
GET /api/v2/autonomous/agents/status
```

## 🔄 Integration with Existing Services

### **1. Enhanced Clinical Documentation Service**

Your existing `ClinicalDocumentationService` now has autonomous capabilities:

```python
from app.services.autonomous_integration_service import AutonomousIntegrationService

# Initialize integration service
autonomous_service = AutonomousIntegrationService()

# Use autonomous documentation (with fallback to existing)
result = await autonomous_service.integrate_autonomous_documentation(
    request=document_request,
    provider_id=provider_id,
    provider_role=user.role,
    enable_autonomous=True  # Set to False to use existing service only
)
```

### **2. Enhanced Voice Processing**

```python
# Autonomous voice processing with fallback
result = await autonomous_service.integrate_autonomous_voice_processing(
    voice_input="Patient reports chest pain...",
    document_type=DocumentType.EMERGENCY_NOTE,
    patient_context=patient_context,
    provider_id=provider_id
)
```

### **3. Enhanced Quality Assurance**

```python
# Autonomous quality assurance
result = await autonomous_service.integrate_autonomous_quality_assurance(
    document=document_content,
    document_type=DocumentType.PROGRESS_NOTE,
    specialty="cardiology"
)
```

## 🔐 Authentication and Permissions

### **New User Roles**

The integration adds these new roles to your RBAC system:

- **`AUTONOMOUS_AGENT`** - For autonomous agent users
- **`AUTONOMOUS_SUPERVISOR`** - For supervising autonomous agents

### **New Permissions**

- **`AUTONOMOUS_AGENTS`** - Access to autonomous agents
- **`AUTONOMOUS_DOCUMENTATION`** - Autonomous documentation generation
- **`AUTONOMOUS_WORKFLOW`** - Autonomous workflow orchestration
- **`AUTONOMOUS_QUALITY_ASSURANCE`** - Autonomous quality assurance
- **`AUTONOMOUS_VOICE_PROCESSING`** - Autonomous voice processing
- **`AUTONOMOUS_COMPLIANCE`** - Autonomous compliance verification
- **`AUTONOMOUS_DECISION_SUPPORT`** - Autonomous clinical decision support
- **`AUTONOMOUS_PATIENT_CONTEXT`** - Autonomous patient context management
- **`AUTONOMOUS_ORCHESTRATION`** - Autonomous workflow orchestration
- **`AUTONOMOUS_CONFIGURATION`** - Autonomous system configuration
- **`AUTONOMOUS_MONITORING`** - Autonomous system monitoring
- **`AUTONOMOUS_ESCALATION`** - Autonomous escalation management
- **`AUTONOMOUS_APPROVAL`** - Autonomous approval processes
- **`AUTONOMOUS_TESTING`** - Autonomous agent testing
- **`AUTONOMOUS_BATCH_PROCESSING`** - Autonomous batch processing
- **`AUTONOMOUS_PERFORMANCE_ANALYTICS`** - Autonomous performance analytics
- **`AUTONOMOUS_SYSTEM_ADMIN`** - Autonomous system administration

### **Creating Autonomous Agent Users**

```python
from app.services.enhanced_rbac_service import rbac_service, AdvancedUserRole

# Create autonomous agent user
agent_user = rbac_service.create_user(
    username="autonomous_doc_agent",
    email="doc_agent@autonomous.medoli.ai",
    password="",  # Autonomous agents don't use passwords
    role=AdvancedUserRole.AUTONOMOUS_AGENT,
    autonomous_agent_id="doc_agent_001"
)

# Create autonomous supervisor
supervisor_user = rbac_service.create_user(
    username="autonomous_supervisor",
    email="supervisor@medoli.ai",
    password="secure_password",
    role=AdvancedUserRole.AUTONOMOUS_SUPERVISOR
)
```

## 🔄 Migration from Existing System

### **1. Gradual Migration**

The integration is designed for gradual migration:

```python
# Start with existing service
result = await clinical_doc_service.generate_document(request, provider_id, provider_role)

# Gradually enable autonomous features
result = await autonomous_service.integrate_autonomous_documentation(
    request=request,
    provider_id=provider_id,
    provider_role=provider_role,
    enable_autonomous=False  # Start with existing service
)

# Enable autonomous features when ready
result = await autonomous_service.integrate_autonomous_documentation(
    request=request,
    provider_id=provider_id,
    provider_role=provider_role,
    enable_autonomous=True  # Enable autonomous features
)
```

### **2. Fallback Mechanism**

The integration includes automatic fallback to your existing services:

- If autonomous agents fail, the system automatically uses your existing services
- If autonomous quality is below threshold, documents are escalated for human review
- If autonomous compliance fails, the system falls back to existing compliance checks

### **3. A/B Testing**

You can run A/B tests between existing and autonomous systems:

```python
# A/B test configuration
import random

def get_documentation_service():
    if random.random() < 0.5:  # 50% chance
        return "autonomous"
    else:
        return "existing"

# Use in your application
service_type = get_documentation_service()
if service_type == "autonomous":
    result = await autonomous_service.integrate_autonomous_documentation(...)
else:
    result = await clinical_doc_service.generate_document(...)
```

## 📊 Monitoring and Analytics

### **1. System Status Monitoring**

```python
# Get autonomous system status
status = await autonomous_service.get_autonomous_system_status()

print(f"Autonomous mode: {status['autonomous_mode_enabled']}")
print(f"Active sessions: {status['active_sessions']}")
print(f"System health: {status['orchestrator_status']['system_health']}")
```

### **2. Performance Metrics**

```python
# Get performance metrics
from app.services.autonomous_agents import MasterAgentOrchestrator
orchestrator = MasterAgentOrchestrator()

metrics = await orchestrator.get_performance_metrics()
print(f"Success rate: {metrics['success_rate']:.2%}")
print(f"Average processing time: {metrics['average_processing_time']:.2f}s")
```

### **3. Agent Status Monitoring**

```python
# Get individual agent status
agent_status = await orchestrator.get_agent_status()
for agent_id, status in agent_status['agent_status'].items():
    print(f"Agent {agent_id}: {status}")
```

## 🛠 Troubleshooting

### **Common Issues and Solutions**

#### **1. Autonomous Agents Not Starting**

**Problem:** Autonomous agents fail to initialize

**Solution:**
```bash
# Check logs
tail -f logs/autonomous_agents.log

# Verify configuration
curl http://localhost:8000/autonomous-status

# Restart with debug logging
AUTONOMOUS_DEBUG=true python -m uvicorn app.main:app --reload
```

#### **2. Permission Denied Errors**

**Problem:** Users get permission denied for autonomous features

**Solution:**
```python
# Add autonomous permissions to user
user.permissions.add(AdvancedPermission.AUTONOMOUS_AGENTS)
user.permissions.add(AdvancedPermission.AUTONOMOUS_DOCUMENTATION)

# Or create user with correct role
user = rbac_service.create_user(
    username="physician",
    email="physician@medoli.ai",
    password="password",
    role=AdvancedUserRole.PHYSICIAN  # Has autonomous permissions
)
```

#### **3. Fallback to Existing Services**

**Problem:** System always falls back to existing services

**Solution:**
```python
# Check autonomous configuration
config = await autonomous_service.configure_autonomous_integration({
    "enable_autonomous_mode": True,
    "autonomous_confidence_threshold": 0.7,  # Lower threshold
    "enable_autonomous_approval": True
})

# Check autonomous status
status = await autonomous_service.get_autonomous_system_status()
print(f"Integration active: {status['integration_active']}")
```

#### **4. Performance Issues**

**Problem:** Autonomous agents are slow

**Solution:**
```python
# Optimize configuration
config = await autonomous_service.configure_autonomous_integration({
    "autonomous_timeout": 600,  # Increase timeout
    "max_autonomous_retries": 2,  # Reduce retries
    "autonomous_confidence_threshold": 0.8  # Adjust threshold
})

# Monitor performance
metrics = await orchestrator.get_performance_metrics()
print(f"Processing time: {metrics['average_processing_time']:.2f}s")
```

## 🔧 Advanced Configuration

### **1. Custom Autonomous Agent Configuration**

```python
# Configure individual agents
from app.services.autonomous_agents import AutonomousClinicalDocumentationAgent

doc_agent = AutonomousClinicalDocumentationAgent()
doc_agent.quality_metrics["completeness_threshold"] = 0.9
doc_agent.quality_metrics["accuracy_threshold"] = 0.95
```

### **2. Autonomous Workflow Customization**

```python
# Custom workflow configuration
workflow_config = {
    "workflow_type": "custom_emergency",
    "steps": [
        {"step": "initial_assessment", "required": True},
        {"step": "critical_labs", "required": True},
        {"step": "emergency_imaging", "conditional": "imaging_needed"},
        {"step": "emergency_treatment", "required": True}
    ]
}
```

### **3. Quality Assurance Customization**

```python
# Custom quality metrics
quality_config = {
    "completeness": {"weight": 0.3, "threshold": 0.8},
    "accuracy": {"weight": 0.3, "threshold": 0.9},
    "compliance": {"weight": 0.2, "threshold": 1.0},
    "coherence": {"weight": 0.1, "threshold": 0.8},
    "terminology": {"weight": 0.1, "threshold": 0.8}
}
```

## 📈 Performance Optimization

### **1. Caching Strategy**

```python
# Enable autonomous agent caching
autonomous_service.generation_cache = {}
autonomous_service.context_cache = {}

# Configure cache settings
cache_config = {
    "max_size": 1000,
    "ttl": 3600,
    "enable_compression": True
}
```

### **2. Parallel Processing**

```python
import asyncio

# Process multiple patients in parallel
async def process_patients_parallel(patients):
    tasks = []
    for patient in patients:
        task = autonomous_service.integrate_autonomous_documentation(
            request=patient["request"],
            provider_id=patient["provider_id"],
            provider_role=patient["provider_role"]
        )
        tasks.append(task)
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results
```

### **3. Resource Management**

```python
# Configure resource limits
resource_config = {
    "max_concurrent_agents": 10,
    "max_memory_usage": "2GB",
    "max_cpu_usage": 80,
    "timeout_per_agent": 300
}
```

## 🔒 Security Considerations

### **1. Autonomous Agent Security**

- Autonomous agents run with limited permissions
- All autonomous actions are logged and audited
- Escalation mechanisms prevent unauthorized autonomous decisions
- Compliance verification ensures regulatory adherence

### **2. Data Protection**

- All patient data is encrypted in transit and at rest
- Autonomous agents follow HIPAA compliance requirements
- Audit trails track all autonomous actions
- Data access is controlled through RBAC

### **3. Access Control**

```python
# Verify autonomous agent permissions
if not user.has_permission(AdvancedPermission.AUTONOMOUS_AGENTS):
    raise HTTPException(status_code=403, detail="Insufficient permissions")

# Check autonomous agent status
if not autonomous_service.integration_active:
    raise HTTPException(status_code=503, detail="Autonomous service unavailable")
```

## 📚 Additional Resources

### **1. API Documentation**

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`
- **Autonomous Endpoints:** `http://localhost:8000/api/v2/autonomous/`

### **2. Monitoring Dashboards**

- **System Status:** `http://localhost:8000/autonomous-status`
- **Performance Metrics:** `http://localhost:8000/api/v2/autonomous/performance-metrics`
- **Agent Status:** `http://localhost:8000/api/v2/autonomous/agents/status`

### **3. Testing Tools**

```bash
# Test autonomous endpoints
curl -X POST "http://localhost:8000/api/v2/autonomous/complete-workflow" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "12345",
    "provider_id": "DR_SMITH",
    "encounter_type": "emergency",
    "voice_input": "Patient reports chest pain"
  }'

# Test health check
curl "http://localhost:8000/health"

# Test system status
curl "http://localhost:8000/autonomous-status"
```

## 🎯 Next Steps

1. **Start with basic integration** - Enable autonomous features gradually
2. **Monitor performance** - Use the provided monitoring tools
3. **Configure quality thresholds** - Adjust based on your requirements
4. **Train your team** - Ensure users understand autonomous capabilities
5. **Scale gradually** - Increase autonomous usage as confidence grows

The autonomous agents integration is designed to enhance your existing Medoli AI system while maintaining full backward compatibility. You can start using autonomous features immediately while keeping your existing workflows intact. 
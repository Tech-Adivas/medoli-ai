#!/usr/bin/env python3
"""
Setup Script: Role-Based MCP System
Initializes the role-based MCP system with demo users and configurations
"""

import asyncio
import json
import logging
import os
from pathlib import Path
from typing import Dict, Any

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RoleBasedMCPSetup:
    """Setup and initialization for role-based MCP system"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.config_dir = self.project_root / "ai-backend" / "config"
        
    async def setup_system(self):
        """Complete system setup"""
        print("🏥 MEDOLI AI - ROLE-BASED MCP SYSTEM SETUP")
        print("=" * 60)
        
        try:
            # Step 1: Create directory structure
            await self._create_directories()
            
            # Step 2: Initialize role configurations
            await self._initialize_role_configs()
            
            # Step 3: Create demo users
            await self._create_demo_users()
            
            # Step 4: Setup MCP client configurations
            await self._setup_mcp_configs()
            
            # Step 5: Create environment configuration
            await self._create_env_config()
            
            # Step 6: Verify setup
            await self._verify_setup()
            
            print("\n✅ SETUP COMPLETED SUCCESSFULLY!")
            print("=" * 60)
            print("🚀 Your role-based MCP system is ready!")
            print("\nNext steps:")
            print("1. Run: python demo_role_based_mcp.py")
            print("2. Start the server: python -m uvicorn ai-backend.main:app --reload")
            print("3. Access the API docs: http://localhost:8000/docs")
            print("=" * 60)
            
        except Exception as e:
            logger.error(f"Setup failed: {e}", exc_info=True)
            print(f"❌ Setup failed: {e}")
    
    async def _create_directories(self):
        """Create necessary directory structure"""
        print("📁 Creating directory structure...")
        
        directories = [
            "ai-backend/app/config",
            "ai-backend/app/services", 
            "ai-backend/app/middleware",
            "ai-backend/api",
            "ai-backend/logs",
            "ai-backend/data/demo_users"
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {dir_path}")
        
        print("✅ Directory structure created")
    
    async def _initialize_role_configs(self):
        """Initialize role configuration files"""
        print("⚙️  Initializing role configurations...")
        
        # Basic role configuration
        role_config = {
            "roles": {
                "doctor": {
                    "display_name": "Doctor",
                    "permissions": ["provide_consultation", "view_ai_analysis", "prescribe_medication"],
                    "rate_limit": 500,
                    "ai_models": ["comprehensive_diagnosis", "treatment_planning", "clinical_decision_support"],
                    "complexity_levels": ["advanced", "comprehensive"],
                    "priority_access": True
                },
                "nurse": {
                    "display_name": "Nurse", 
                    "permissions": ["assist_consultation", "view_patient_basic", "care_coordination"],
                    "rate_limit": 300,
                    "ai_models": ["nursing_assessment", "care_planning", "patient_education"],
                    "complexity_levels": ["standard", "advanced"],
                    "priority_access": False
                },
                "pharmacist": {
                    "display_name": "Pharmacist",
                    "permissions": ["medication_therapy_management", "drug_interaction_analysis"],
                    "rate_limit": 400,
                    "ai_models": ["drug_interaction_checker", "medication_optimization"],
                    "complexity_levels": ["standard", "advanced"],
                    "priority_access": True
                },
                "patient": {
                    "display_name": "Patient",
                    "permissions": ["symptom_analysis", "view_own_profile", "ai_consultation"],
                    "rate_limit": 100,
                    "ai_models": ["symptom_checker", "health_education", "wellness_advisor"],
                    "complexity_levels": ["basic", "standard"],
                    "priority_access": False
                },
                "emergency": {
                    "display_name": "Emergency Personnel",
                    "permissions": ["emergency_access", "break_glass_access", "all_tools"],
                    "rate_limit": 1000,
                    "ai_models": ["all_models"],
                    "complexity_levels": ["all_levels"],
                    "priority_access": True
                },
                "admin": {
                    "display_name": "System Administrator", 
                    "permissions": ["manage_users", "view_system_logs", "system_config"],
                    "rate_limit": 1000,
                    "ai_models": ["all_models", "admin_tools"],
                    "complexity_levels": ["all_levels"],
                    "priority_access": True
                }
            },
            "features": {
                "advanced_ai_analysis": {
                    "enabled_roles": ["doctor", "emergency", "admin"],
                    "description": "Advanced AI-powered medical analysis"
                },
                "clinical_decision_support": {
                    "enabled_roles": ["doctor", "nurse", "pharmacist"],
                    "description": "AI-assisted clinical decision support"
                },
                "real_time_monitoring": {
                    "enabled_roles": ["nurse", "emergency", "admin"],
                    "description": "Real-time patient monitoring"
                },
                "patient_education": {
                    "enabled_roles": ["patient", "nurse", "doctor"],
                    "description": "Personalized patient education"
                }
            }
        }
        
        config_file = self.config_dir / "role_config.json"
        with open(config_file, 'w') as f:
            json.dump(role_config, f, indent=2)
        
        print("✅ Role configurations initialized")
    
    async def _create_demo_users(self):
        """Create demonstration user accounts"""
        print("👥 Creating demo user accounts...")
        
        demo_users = {
            "doctor_sarah_johnson": {
                "id": "doctor_001",
                "name": "Dr. Sarah Johnson",
                "email": "sarah.johnson@medoli.ai",
                "role": "doctor",
                "specialty": "cardiology",
                "department": "internal_medicine",
                "license_number": "MD12345",
                "credentials": ["MD", "FACC"],
                "experience_years": 15,
                "active": True
            },
            "nurse_patricia_williams": {
                "id": "nurse_001", 
                "name": "Patricia Williams, RN",
                "email": "patricia.williams@medoli.ai",
                "role": "nurse",
                "specialty": "critical_care",
                "department": "icu",
                "license_number": "RN67890",
                "credentials": ["RN", "CCRN"],
                "experience_years": 8,
                "shift": "day",
                "active": True
            },
            "pharmacist_michael_chen": {
                "id": "pharmacist_001",
                "name": "Michael Chen, PharmD",
                "email": "michael.chen@medoli.ai", 
                "role": "pharmacist",
                "specialty": "clinical_pharmacy",
                "department": "pharmacy",
                "license_number": "PharmD13579",
                "credentials": ["PharmD", "BCPS"],
                "experience_years": 12,
                "active": True
            },
            "patient_john_anderson": {
                "id": "patient_001",
                "name": "John Anderson",
                "email": "john.anderson@email.com",
                "role": "patient", 
                "age": 65,
                "gender": "male",
                "medical_record_number": "MRN123456",
                "primary_physician": "doctor_001",
                "insurance": "medicare",
                "active": True
            },
            "emergency_lisa_rodriguez": {
                "id": "emergency_001",
                "name": "Lisa Rodriguez, EMT",
                "email": "lisa.rodriguez@medoli.ai",
                "role": "emergency",
                "department": "emergency_services",
                "license_number": "EMT24680",
                "credentials": ["EMT-P"],
                "experience_years": 6,
                "shift": "rotation",
                "active": True
            },
            "admin_system": {
                "id": "admin_001",
                "name": "System Administrator",
                "email": "admin@medoli.ai",
                "role": "admin",
                "department": "it",
                "clearance_level": "system",
                "active": True
            }
        }
        
        # Save demo users
        demo_users_file = self.project_root / "ai-backend" / "data" / "demo_users" / "users.json"
        with open(demo_users_file, 'w') as f:
            json.dump(demo_users, f, indent=2)
        
        # Create individual user files
        for user_key, user_data in demo_users.items():
            user_file = self.project_root / "ai-backend" / "data" / "demo_users" / f"{user_data['id']}.json"
            with open(user_file, 'w') as f:
                json.dump(user_data, f, indent=2)
        
        print(f"✅ Created {len(demo_users)} demo user accounts")
    
    async def _setup_mcp_configs(self):
        """Setup MCP client configurations"""
        print("🔧 Setting up MCP client configurations...")
        
        mcp_config = {
            "server_path": "python mcp_server.py",
            "timeout": 30,
            "max_retries": 3,
            "role_based_features": True,
            "emergency_timeout": 10,
            "batch_processing": True,
            "rate_limiting": {
                "enabled": True,
                "window_minutes": 15,
                "burst_allowance": 1.5
            },
            "security": {
                "encryption_enabled": True,
                "audit_logging": True,
                "session_validation": True
            },
            "ai_models": {
                "comprehensive_diagnosis": {
                    "provider": "openai",
                    "model": "gpt-4",
                    "max_tokens": 2000,
                    "temperature": 0.1
                },
                "symptom_checker": {
                    "provider": "local",
                    "model": "medical_llm",
                    "max_tokens": 1000,
                    "temperature": 0.3
                },
                "drug_interaction_checker": {
                    "provider": "specialized",
                    "model": "pharma_ai",
                    "database_version": "2024.1"
                }
            }
        }
        
        mcp_config_file = self.config_dir / "mcp_config.json"
        with open(mcp_config_file, 'w') as f:
            json.dump(mcp_config, f, indent=2)
        
        print("✅ MCP client configurations created")
    
    async def _create_env_config(self):
        """Create environment configuration"""
        print("🌍 Creating environment configuration...")
        
        env_content = """# Medoli AI Role-Based MCP Configuration

# System Configuration
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=INFO

# Role-Based Features
ROLE_BASED_FEATURES_ENABLED=true
EMERGENCY_OVERRIDE_ENABLED=true
ADVANCED_AI_FEATURES=true

# Security Settings
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=180
REFRESH_TOKEN_EXPIRE_DAYS=7

# Multi-Factor Authentication
MFA_REQUIRED_ROLES=doctor,pharmacist,admin,emergency
MFA_PROVIDER=totp

# Rate Limiting
RATE_LIMITING_ENABLED=true
DOCTOR_RATE_LIMIT=500
NURSE_RATE_LIMIT=300
PHARMACIST_RATE_LIMIT=400
PATIENT_RATE_LIMIT=100
EMERGENCY_RATE_LIMIT=1000
ADMIN_RATE_LIMIT=1000

# Session Management
SESSION_TIMEOUT_MINUTES=180
MAX_CONCURRENT_SESSIONS=50
SESSION_CLEANUP_INTERVAL=3600

# Audit and Compliance
AUDIT_LEVEL=comprehensive
AUDIT_LOG_RETENTION_DAYS=2555
HIPAA_COMPLIANCE=true
GDPR_COMPLIANCE=true

# Database Configuration
DATABASE_URL=postgresql://medoli:password@localhost/medoli_ai
REDIS_URL=redis://localhost:6379/0

# AI Model Configuration
OPENAI_API_KEY=your-openai-api-key
ANTHROPIC_API_KEY=your-anthropic-api-key
MEDICAL_AI_ENDPOINT=http://localhost:8001
PHARMA_AI_ENDPOINT=http://localhost:8002

# Emergency Settings
EMERGENCY_CONTACT_PHONE=+1-800-MEDOLI
EMERGENCY_EMAIL=emergency@medoli.ai
BREAK_GLASS_AUDIT=true

# Integration Settings
EHR_INTEGRATION_ENABLED=false
LAB_INTEGRATION_ENABLED=false
PHARMACY_INTEGRATION_ENABLED=false

# Performance Settings
MAX_WORKERS=4
ASYNC_POOL_SIZE=100
CACHE_TTL_SECONDS=3600
"""
        
        env_file = self.project_root / "ai-backend" / ".env.role_based"
        with open(env_file, 'w') as f:
            f.write(env_content)
        
        print("✅ Environment configuration created")
    
    async def _verify_setup(self):
        """Verify system setup"""
        print("🔍 Verifying system setup...")
        
        # Check required files
        required_files = [
            "ai-backend/app/config/role_based_config.py",
            "ai-backend/app/services/enhanced_rbac_service.py", 
            "ai-backend/app/services/role_based_mcp_client.py",
            "ai-backend/api/mcp_routes.py",
            "ai-backend/config/role_config.json",
            "ai-backend/data/demo_users/users.json",
            "ai-backend/.env.role_based"
        ]
        
        missing_files = []
        for file_path in required_files:
            full_path = self.project_root / file_path
            if not full_path.exists():
                missing_files.append(file_path)
        
        if missing_files:
            print("⚠️  Missing files:")
            for file in missing_files:
                print(f"  - {file}")
        else:
            print("✅ All required files present")
        
        # Check demo users
        demo_users_file = self.project_root / "ai-backend" / "data" / "demo_users" / "users.json"
        if demo_users_file.exists():
            with open(demo_users_file, 'r') as f:
                users = json.load(f)
                print(f"✅ {len(users)} demo users created")
        
        # Verify role configurations
        role_config_file = self.config_dir / "role_config.json"
        if role_config_file.exists():
            with open(role_config_file, 'r') as f:
                config = json.load(f)
                print(f"✅ {len(config.get('roles', {}))} roles configured")
        
        print("✅ System verification completed")
    
    def create_quick_start_guide(self):
        """Create a quick start guide"""
        guide_content = """# Quick Start Guide - Role-Based MCP System

## 🚀 Getting Started

### 1. Environment Setup
```bash
# Copy environment file
cp ai-backend/.env.role_based ai-backend/.env

# Install dependencies (if not already done)
pip install -r requirements.txt
```

### 2. Start the System
```bash
# Start the enhanced MCP server
cd ai-backend
python main.py

# Or use uvicorn for development
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Run the Demo
```bash
# Run the comprehensive demo
python demo_role_based_mcp.py
```

### 4. Access the API
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/mcp/health
- **Role Capabilities**: http://localhost:8000/mcp/role/capabilities

## 👥 Demo Users

### Doctor
- **Email**: sarah.johnson@medoli.ai
- **Role**: Doctor (Cardiology)
- **Features**: Full diagnostic capabilities, prescription management

### Nurse  
- **Email**: patricia.williams@medoli.ai
- **Role**: Nurse (Critical Care)
- **Features**: Care coordination, patient assessment

### Pharmacist
- **Email**: michael.chen@medoli.ai
- **Role**: Pharmacist
- **Features**: Medication optimization, drug interactions

### Patient
- **Email**: john.anderson@email.com
- **Role**: Patient
- **Features**: Personal health assistant, symptom tracking

### Emergency
- **Email**: lisa.rodriguez@medoli.ai
- **Role**: Emergency Personnel
- **Features**: Rapid response, emergency protocols

## 🔧 Testing Endpoints

### Doctor Comprehensive Analysis
```bash
curl -X POST "http://localhost:8000/mcp/doctor/comprehensive-analysis" \\
  -H "Authorization: Bearer doctor_token" \\
  -H "Content-Type: application/json" \\
  -d '{
    "patient_id": "patient_123",
    "symptoms": ["chest pain", "shortness of breath"],
    "patient_history": {"age": 65, "gender": "male"},
    "priority": "high"
  }'
```

### Patient Health Assistant
```bash
curl -X POST "http://localhost:8000/mcp/patient/health-assistant" \\
  -H "Authorization: Bearer patient_token" \\
  -H "Content-Type: application/json" \\
  -d '{
    "query": "I have been experiencing headaches",
    "symptoms": ["headache", "fatigue"],
    "personalized_advice": true
  }'
```

### Emergency Response
```bash
curl -X POST "http://localhost:8000/mcp/emergency/rapid-response" \\
  -H "Authorization: Bearer emergency_token" \\
  -H "Content-Type: application/json" \\
  -d '{
    "emergency_level": "critical",
    "patient_data": {"age": 72, "presenting_complaint": "cardiac_arrest"},
    "override_restrictions": true
  }'
```

## 📊 Monitoring

### System Analytics
```bash
curl "http://localhost:8000/mcp/admin/role-analytics" \\
  -H "Authorization: Bearer admin_token"
```

### Role Capabilities
```bash
curl "http://localhost:8000/mcp/role/capabilities" \\
  -H "Authorization: Bearer user_token"
```

## 🔐 Security Features

- **Role-based permissions** - Each role has specific capabilities
- **Rate limiting** - Different limits per role
- **Audit logging** - All operations logged for compliance
- **Emergency override** - Break-glass access for emergencies
- **Multi-factor authentication** - For privileged roles

## 📈 Advanced Features

- **Parallel processing** - Emergency responses in under 30 seconds
- **Background tasks** - Automated documentation and follow-up
- **Intelligent routing** - Requests routed to appropriate AI models
- **Context awareness** - Role-specific responses and recommendations

## 🆘 Support

If you encounter issues:
1. Check the logs: `tail -f ai-backend/logs/app.log`
2. Verify configuration: `python -c "from app.config.role_based_config import role_based_config; print('Config loaded')"` 
3. Test connectivity: `curl http://localhost:8000/mcp/health`
4. Contact support: tech-support@medoli.ai
"""
        
        guide_file = self.project_root / "QUICK_START_ROLE_BASED.md"
        with open(guide_file, 'w') as f:
            f.write(guide_content)
        
        print("✅ Quick start guide created: QUICK_START_ROLE_BASED.md")

async def main():
    """Main setup function"""
    setup = RoleBasedMCPSetup()
    await setup.setup_system()
    setup.create_quick_start_guide()

if __name__ == "__main__":
    asyncio.run(main()) 
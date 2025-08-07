# Installation Guide - Medoli AI Backend

## 🚀 Quick Start

### **1. Install Essential Dependencies**
```bash
# Install core dependencies (guaranteed to work)
pip install -r requirements_essential.txt
```

### **2. Set Up Environment**
```bash
# Copy environment template
cp config.env.example .env

# Edit .env with your configuration
# Set your API keys and database URLs
```

### **3. Initialize Database**
```bash
# Initialize database tables
python -c "from app.database import init_db; init_db()"
```

### **4. Verify Installation**
```bash
# Run startup check
python startup_check.py
```

### **5. Start Application**
```bash
# Start the FastAPI server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 📋 Detailed Installation

### **Prerequisites**
- Python 3.11+ (tested with 3.11.0)
- pip package manager
- Git (for cloning the repository)

### **Step 1: Clone Repository**
```bash
git clone <repository-url>
cd ai-backend
```

### **Step 2: Create Virtual Environment**
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### **Step 3: Install Dependencies**

#### **Option A: Essential Dependencies Only**
```bash
# Install only essential packages (recommended for first run)
pip install -r requirements_essential.txt
```

#### **Option B: Complete Dependencies**
```bash
# Install all dependencies (some may fail on certain systems)
pip install -r requirements_complete.txt
```

### **Step 4: Environment Configuration**
```bash
# Copy environment template
cp config.env.example .env
```

Edit `.env` file with your configuration:
```env
# Database
DATABASE_URL=sqlite:///./medoli.db
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI Providers (optional)
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
GOOGLE_API_KEY=your-google-key

# Application
DEBUG=true
ENVIRONMENT=development
```

### **Step 5: Database Setup**
```bash
# Initialize database tables
python -c "from app.database import init_db; init_db()"
```

### **Step 6: Verify Installation**
```bash
# Run comprehensive startup check
python startup_check.py
```

## 🔧 Troubleshooting

### **MCP Package Issues**
The MCP (Model Context Protocol) packages are not available in PyPI. This is expected and won't affect core functionality.

**Solution**: MCP functionality can be implemented using custom HTTP clients. See `MCP_README.md` for alternative implementation.

### **Database Connection Issues**
If you get database connection errors:

1. **SQLite (Default)**: No setup required, works out of the box
2. **PostgreSQL**: Install and configure PostgreSQL server
3. **Redis**: Install Redis server or use cloud Redis service

### **Missing Dependencies**
If some packages fail to install:

1. **Try essential requirements first**: `pip install -r requirements_essential.txt`
2. **Install optional packages individually**: `pip install package-name`
3. **Use conda for complex packages**: `conda install package-name`

### **Python Version Issues**
Ensure you're using Python 3.11+:
```bash
python --version
```

If using a different version, update Python or use pyenv.

## 🧪 Testing

### **Run Tests**
```bash
# Install test dependencies
pip install -r requirements-test.txt

# Run all tests
python run_clinical_documentation_tests.py

# Run specific test types
python run_clinical_documentation_tests.py --type unit
python run_clinical_documentation_tests.py --type integration
python run_clinical_documentation_tests.py --coverage

# Quick smoke test
python run_clinical_documentation_tests.py --smoke
```

### **Test Coverage**
```bash
# Generate coverage report
pytest tests/ --cov=app --cov-report=html
# Open htmlcov/index.html in browser
```

## 🚀 Production Deployment

### **1. Environment Setup**
```bash
# Set production environment
export ENVIRONMENT=production
export DEBUG=false
```

### **2. Database Setup**
```bash
# Use PostgreSQL for production
export DATABASE_URL=postgresql://user:password@host:port/database

# Run migrations
alembic upgrade head
```

### **3. Security Configuration**
```bash
# Generate secure secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Set secure environment variables
export SECRET_KEY=your-generated-secret-key
export ALLOWED_HOSTS=your-domain.com
```

### **4. Start Production Server**
```bash
# Start with production settings
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 📦 Optional Enhancements

### **Additional AI Providers**
```bash
# Install additional AI providers
pip install cohere mistralai
```

### **Medical Imaging Libraries**
```bash
# Install advanced medical imaging
pip install torch torchvision nibabel SimpleITK
```

### **Visualization Libraries**
```bash
# Install visualization tools
pip install plotly seaborn
```

### **Machine Learning Libraries**
```bash
# Install ML libraries
pip install tensorflow scikit-learn
```

## 🔍 Verification Checklist

- [ ] Python 3.11+ installed
- [ ] Virtual environment created and activated
- [ ] Essential dependencies installed
- [ ] Environment variables configured
- [ ] Database initialized
- [ ] Startup check passes
- [ ] Tests run successfully
- [ ] Application starts without errors
- [ ] API endpoints respond correctly

## 📞 Support

If you encounter issues:

1. **Check the startup check**: `python startup_check.py`
2. **Review error logs**: Check console output for specific errors
3. **Verify dependencies**: Ensure all required packages are installed
4. **Check environment**: Verify `.env` file configuration
5. **Run tests**: `python run_clinical_documentation_tests.py --smoke`

## 🎉 Success!

Once all checks pass, your Medoli AI Backend is ready for development and production use! 
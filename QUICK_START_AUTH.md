# Quick Start Guide - Authentication System

## 🚀 Getting Started

### 1. Setup the Authentication System

Run the setup script:
```bash
# Windows
scripts/setup-auth.bat

# Linux/Mac
chmod +x scripts/setup-auth.sh
./scripts/setup-auth.sh
```

### 2. Access the Application

- **Backend**: http://localhost:8000
- **Frontend**: http://localhost:3000

### 3. Demo Accounts

Use these accounts to test different roles:

| Role | Email | Password | Features |
|------|-------|----------|----------|
| **Patient** | `patient@medora.ai` | `patient123` | Personal health features |
| **Doctor** | `doctor@medora.ai` | `doctor123` | Patient management |
| **Nurse** | `nurse@medora.ai` | `nurse123` | Patient care |
| **Admin** | `admin@medora.ai` | `admin123` | System management |

## 🔐 Authentication Features

### Login Options
1. **Email/Password**: Traditional login
2. **Demo Accounts**: Quick access buttons
3. **Remember Me**: Extended sessions
4. **Forgot Password**: Password reset

### Registration
1. **Account Creation**: Full registration form
2. **Role Selection**: Choose your role
3. **Language Preference**: Multi-language support
4. **Password Strength**: Real-time validation

## 🛡️ Security Features

### Account Protection
- **Failed Attempt Lockout**: 5 attempts = 15-minute lockout
- **Session Timeout**: 30-minute inactivity timeout
- **Secure Tokens**: JWT with automatic refresh

### Password Requirements
- Minimum 8 characters
- Mixed case letters
- Numbers
- Real-time strength indicator

## 🏥 Role-Based Access

### Patient Features
- View personal profile
- Upload medical reports
- Symptom analysis
- AI consultation

### Doctor Features
- All patient features
- View patient profiles
- Manage appointments
- Access AI analysis

### Nurse Features
- Basic patient access
- Assist consultations
- Update patient info

### Admin Features
- User management
- System configuration
- Access logs
- Role management

## 🔧 API Usage

### Registration
```javascript
const response = await authService.register({
  email: 'user@example.com',
  username: 'username',
  full_name: 'Full Name',
  password: 'securepassword123',
  role: 'patient'
});
```

### Login
```javascript
const response = await authService.login({
  email: 'user@example.com',
  password: 'securepassword123'
});
```

### Check Permissions
```javascript
if (authService.hasPermission('view_patient_reports')) {
  // Access patient reports
}
```

## 🚨 Troubleshooting

### Common Issues

#### "Account Locked"
- Wait 15 minutes for automatic unlock
- Contact support if persistent

#### "Token Expired"
- Automatic refresh should handle this
- Log out and log back in if needed

#### "Permission Denied"
- Check your user role
- Contact admin for role changes

### Debug Mode
```javascript
// Enable debug logging
authService.setDebugMode(true);
```

## 📞 Support

### Getting Help
1. Check the full documentation: `AUTHENTICATION_SYSTEM.md`
2. Run tests: `python tests/test-authentication.py`
3. Contact support with error details

### Emergency Access
- Use emergency authentication for urgent situations
- Contact system administrator for immediate access

---

**Note**: This is a demo system. In production, use proper security practices and follow healthcare compliance requirements. 
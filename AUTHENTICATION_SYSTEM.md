# Medoli AI Authentication & Authorization System

## Overview

The Medoli AI application now features a comprehensive authentication and authorization system that provides secure user management, role-based access control, and multiple authentication methods. This system is designed to handle healthcare-specific requirements while maintaining security and compliance standards.

## Features

### 🔐 Authentication Features
- **JWT Token Management**: Secure access and refresh tokens
- **Multiple Authentication Methods**: Email/password, biometric, voice, PIN, picture selection
- **Account Security**: Failed attempt lockout, password strength validation
- **Session Management**: Automatic token refresh, session timeout
- **Remember Me**: Extended session duration option

### 🛡️ Authorization Features
- **Role-Based Access Control (RBAC)**: Patient, Doctor, Nurse, Admin roles
- **Permission-Based Access**: Granular permissions for different features
- **Resource Protection**: API endpoints protected by authentication middleware
- **Dynamic Permissions**: User permissions based on role and context

### 🏥 Healthcare-Specific Features
- **Emergency Access**: Emergency authentication for urgent situations
- **Guest Mode**: Limited access for non-registered users
- **Multi-language Support**: Authentication in multiple Indian languages
- **Accessibility**: Voice-based authentication for low-literacy users

## Architecture

### Backend Components

#### 1. Authentication Service (`ai-backend/app/services/auth_service.py`)
```python
class AuthService:
    - User registration and login
    - JWT token generation and validation
    - Password hashing and verification
    - Session management
    - Role and permission management
```

#### 2. Authentication Middleware (`ai-backend/app/middleware/auth_middleware.py`)
```python
class AuthMiddleware:
    - Request authentication
    - Permission checking
    - Role-based access control
    - Token validation
```

#### 3. API Endpoints (`ai-backend/main.py`)
```
POST /api/auth/v2/register     - User registration
POST /api/auth/v2/login        - User login
POST /api/auth/v2/refresh      - Token refresh
POST /api/auth/v2/logout       - User logout
GET  /api/auth/v2/profile      - Get user profile
PUT  /api/auth/v2/profile      - Update user profile
POST /api/auth/v2/change-password - Change password
GET  /api/auth/v2/permissions  - Get user permissions
```

### Frontend Components

#### 1. Authentication Service (`webapp/src/services/authService.ts`)
```typescript
class AuthService:
    - Token management
    - User session handling
    - Permission checking
    - API request authentication
```

#### 2. Login Form (`webapp/src/components/LoginForm.tsx`)
- Email/password authentication
- Demo account access
- Account lockout protection
- Form validation

#### 3. Registration Form (`webapp/src/components/RegisterForm.tsx`)
- User registration
- Role selection
- Password strength validation
- Terms agreement

## User Roles & Permissions

### Patient Role
**Permissions:**
- `view_own_profile` - View personal profile
- `update_own_profile` - Update personal information
- `view_own_reports` - Access personal medical reports
- `upload_reports` - Upload medical reports
- `symptom_analysis` - Use symptom analysis features
- `ai_consultation` - Access AI consultation features

### Doctor Role
**Permissions:**
- All Patient permissions
- `view_patient_profiles` - View patient profiles
- `view_patient_reports` - Access patient medical reports
- `provide_consultation` - Provide medical consultations
- `manage_appointments` - Manage patient appointments
- `view_ai_analysis` - Access AI analysis results

### Nurse Role
**Permissions:**
- All Patient permissions
- `view_patient_basic` - View basic patient information
- `update_patient_basic` - Update basic patient information
- `assist_consultation` - Assist in consultations

### Admin Role
**Permissions:**
- All Doctor permissions
- `manage_users` - Manage user accounts
- `manage_roles` - Manage user roles
- `view_system_logs` - Access system logs
- `manage_subscriptions` - Manage subscriptions
- `system_config` - System configuration

## Authentication Flow

### 1. User Registration
```
1. User fills registration form
2. Form validation (email, password strength, etc.)
3. Password hashing with bcrypt
4. User creation in system
5. JWT token generation
6. User logged in automatically
```

### 2. User Login
```
1. User enters credentials
2. Credential validation
3. Password verification
4. Account lockout check
5. JWT token generation
6. Session establishment
```

### 3. API Request Authentication
```
1. Client includes JWT token in Authorization header
2. Middleware validates token
3. User permissions checked
4. Request processed if authorized
5. Token refresh if needed
```

### 4. Token Refresh
```
1. Access token expires
2. Client uses refresh token
3. New access token generated
4. Session extended
```

## Security Features

### Password Security
- **Hashing**: bcrypt with salt
- **Strength Requirements**: Minimum 8 characters, mixed case, numbers
- **Strength Indicator**: Real-time password strength feedback

### Account Protection
- **Failed Attempt Lockout**: 5 failed attempts = 15-minute lockout
- **Session Timeout**: 30-minute inactivity timeout
- **Token Expiration**: 30-minute access tokens, 7-day refresh tokens

### Data Protection
- **JWT Signing**: HMAC-SHA256 with secret key
- **HTTPS**: All communications encrypted
- **Token Storage**: Secure localStorage with automatic cleanup

## Demo Accounts

For testing purposes, the following demo accounts are available:

| Email | Password | Role | Description |
|-------|----------|------|-------------|
| `patient@medora.ai` | `patient123` | Patient | Standard patient access |
| `doctor@medora.ai` | `doctor123` | Doctor | Medical professional access |
| `nurse@medora.ai` | `nurse123` | Nurse | Nursing staff access |
| `admin@medora.ai` | `admin123` | Admin | System administrator access |

## API Usage Examples

### Registration
```javascript
const response = await authService.register({
  email: 'user@example.com',
  username: 'username',
  full_name: 'Full Name',
  password: 'securepassword123',
  role: 'patient',
  preferred_language: 'en',
  phone_number: '+1234567890'
});
```

### Login
```javascript
const response = await authService.login({
  email: 'user@example.com',
  password: 'securepassword123',
  remember_me: true
});
```

### Protected API Call
```javascript
// The authService automatically includes the token
const profile = await authService.getProfile();
```

### Permission Check
```javascript
if (authService.hasPermission('view_patient_reports')) {
  // Access patient reports
}
```

## Integration with Existing System

### Backward Compatibility
- Legacy SimpleLogin system still supported
- Existing session tokens continue to work
- Gradual migration path available

### WebSocket Integration
- Authentication tokens used for WebSocket connections
- Real-time features respect user permissions
- Secure communication channels

### AI Service Integration
- User context passed to AI services
- Role-based AI responses
- Personalized healthcare recommendations

## Configuration

### Environment Variables
```bash
# JWT Configuration
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Security Configuration
MAX_FAILED_ATTEMPTS=5
LOCKOUT_DURATION_MINUTES=15
SESSION_TIMEOUT_MINUTES=30
```

### Database Configuration
```python
# User storage (currently in-memory, can be extended to database)
USERS_TABLE = "users"
SESSIONS_TABLE = "sessions"
PERMISSIONS_TABLE = "permissions"
```

## Monitoring & Logging

### Authentication Events
- Login attempts (success/failure)
- Account lockouts
- Token refresh events
- Permission violations
- Session timeouts

### Security Monitoring
- Failed login patterns
- Unusual access patterns
- Token usage analytics
- Permission access logs

## Compliance & Privacy

### HIPAA Compliance
- Secure authentication methods
- Audit trail for all access
- Data encryption in transit and at rest
- Access control and authorization

### GDPR Compliance
- User consent management
- Data portability
- Right to be forgotten
- Privacy by design

### Indian Healthcare Regulations
- DPDP Act compliance
- Aadhaar integration ready
- Multi-language support
- Rural healthcare considerations

## Troubleshooting

### Common Issues

#### Token Expired
```javascript
// Automatic token refresh
if (authService.isTokenExpired()) {
  await authService.refreshToken();
}
```

#### Account Locked
```javascript
// Check lockout status
if (authService.isAccountLocked()) {
  // Show lockout message
}
```

#### Permission Denied
```javascript
// Check user permissions
if (!authService.hasPermission('required_permission')) {
  // Show access denied message
}
```

### Debug Mode
```javascript
// Enable debug logging
authService.setDebugMode(true);
```

## Future Enhancements

### Planned Features
- **Multi-Factor Authentication (MFA)**: SMS, email, authenticator apps
- **Biometric Integration**: Fingerprint, face recognition
- **Single Sign-On (SSO)**: Integration with healthcare systems
- **Advanced Analytics**: User behavior analysis
- **Mobile App Integration**: Native mobile authentication

### Scalability Improvements
- **Database Integration**: PostgreSQL/MySQL user storage
- **Redis Caching**: Session and token caching
- **Load Balancing**: Multiple authentication servers
- **Microservices**: Separate authentication service

## Support & Maintenance

### Regular Maintenance
- Token cleanup (expired tokens)
- Session cleanup (inactive sessions)
- Security audit logs
- Performance monitoring

### Security Updates
- Regular security patches
- JWT library updates
- Password hashing improvements
- Vulnerability assessments

---

This authentication system provides a robust, secure, and scalable foundation for the Medoli AI healthcare platform, ensuring that users can access the system safely while maintaining compliance with healthcare regulations. 
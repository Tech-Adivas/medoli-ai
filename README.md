<<<<<<< HEAD
# medora-ai
=======
# Medora AI - Medical AI Platform

A comprehensive medical AI platform built with Kotlin Multiplatform, featuring a Spring Boot backend, React frontend, and Android mobile app.

## 🏥 Project Overview

Medora AI is a cutting-edge medical AI platform that provides:
- **AI-powered medical diagnostics**
- **Telemedicine capabilities**
- **Medical report generation**
- **Patient management system**
- **Real-time health monitoring**

## 🏗️ Architecture

### **Backend (Kotlin + Spring Boot)**
- **Port**: 8080
- **Database**: PostgreSQL
- **Authentication**: JWT-based
- **Features**: RESTful APIs, WebSocket support, file uploads

### **Frontend (React + TypeScript)**
- **Port**: 3000
- **Framework**: React with TypeScript
- **UI**: Modern, responsive design
- **Features**: Real-time chat, file uploads, medical reports

### **Mobile App (Kotlin Multiplatform)**
- **Platform**: Android & iOS
- **Framework**: Kotlin Multiplatform
- **Features**: Cross-platform compatibility

## 🚀 Quick Start

### Prerequisites
- Java 17+
- Kotlin 1.9+
- PostgreSQL 13+
- Node.js 18+
- Android Studio (for mobile development)

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/achappan-m/medora-ai.git
   cd medora-ai
   ```

2. **Set up PostgreSQL**
   ```bash
   # Create database
   createdb medora
   ```

3. **Configure environment**
   ```bash
   # Copy and edit application properties
   cp backend/src/main/resources/application.properties.example backend/src/main/resources/application.properties
   ```

4. **Start the backend**
   ```bash
   ./gradlew :backend:bootRun
   ```

### Frontend Setup

1. **Install dependencies**
   ```bash
   cd webapp
   npm install
   ```

2. **Start the frontend**
   ```bash
   npm start
   ```

### Mobile App Setup

1. **Open in Android Studio**
   ```bash
   # Open the project in Android Studio
   # Or use command line
   ./gradlew :androidApp:assembleDebug
   ```

## 🔐 Authentication

### Demo Credentials
- **Email**: `demo@medora.ai`
- **Password**: `demo123`

### API Endpoints
- **Login**: `POST /api/auth/login`
- **Register**: `POST /api/auth/register`

## 📁 Project Structure

```
medora-ai/
├── backend/                 # Spring Boot backend
│   ├── src/main/kotlin/
│   │   ├── controller/      # REST controllers
│   │   ├── model/          # JPA entities
│   │   ├── repository/     # Data repositories
│   │   ├── service/        # Business logic
│   │   └── security/       # JWT authentication
│   └── src/main/resources/
├── webapp/                  # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API services
│   │   └── types/          # TypeScript types
│   └── public/
├── androidApp/             # Android mobile app
├── iosApp/                 # iOS mobile app
├── shared/                 # Shared Kotlin code
└── common-dtos/           # Shared data transfer objects
```

## 🛠️ Development

### Backend Development
```bash
# Run with hot reload
./gradlew :backend:bootRun

# Run tests
./gradlew :backend:test

# Build JAR
./gradlew :backend:bootJar
```

### Frontend Development
```bash
cd webapp
npm start          # Development server
npm run build      # Production build
npm test           # Run tests
```

### Mobile Development
```bash
# Android
./gradlew :androidApp:assembleDebug

# iOS
./gradlew :iosApp:assembleXCFramework
```

## 🐳 Docker Support

### Backend Docker
```bash
# Build image
docker build -t medora-backend ./backend

# Run container
docker run -p 8080:8080 medora-backend
```

### Full Stack with Docker Compose
```bash
docker-compose up -d
```

## 📊 API Documentation

### Authentication
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "demo@medora.ai",
  "password": "demo123"
}
```

### Response
```json
{
  "token": "eyJhbGciOiJIUzI1NiJ9...",
  "email": "demo@medora.ai",
  "roles": ["USER"],
  "error": null
}
```

## 🔧 Configuration

### Environment Variables
- `DB_URL`: PostgreSQL connection string
- `JWT_SECRET`: JWT signing secret
- `JWT_EXPIRATION`: Token expiration time

### Application Properties
Key configuration in `backend/src/main/resources/application.properties`:
```properties
# Database
spring.datasource.url=jdbc:postgresql://localhost:5432/medora
spring.datasource.username=postgres
spring.datasource.password=password

# JWT
jwt.secret=ZGVtb19tZWRvcmFfYWlfand0X3NlY3JldF9rZXlfMjAyNF9zZWN1cmVfYW5kX3ZhbGlk
jwt.expiration.ms=86400000
```

## 🧪 Testing

### Backend Tests
```bash
./gradlew :backend:test
```

### Frontend Tests
```bash
cd webapp
npm test
```

### Integration Tests
```bash
./gradlew integrationTest
```

## 📈 Monitoring

### Health Check
```bash
curl http://localhost:8080/actuator/health
```

### Metrics
```bash
curl http://localhost:8080/actuator/metrics
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Team

- **Developer**: [achappan-m](https://github.com/achappan-m)

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Email: support@medora.ai

## 🔄 Version History

- **v1.0.0** - Initial release with authentication and basic medical AI features
- **v0.9.0** - Beta release with backend and frontend integration
- **v0.8.0** - Alpha release with core backend functionality

---

**Medora AI** - Transforming healthcare with artificial intelligence 🏥🤖 
>>>>>>> b8f31ff (Initial commit: Medora AI - Medical AI Platform)

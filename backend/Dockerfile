# Multi-stage build for Spring Boot application
FROM gradle:8.5-jdk17 AS build

# Set working directory to /app (project root)
WORKDIR /app

# Copy the entire project
COPY ../../ .

# Build only the backend module
RUN ./gradlew :backend:build -x test --no-daemon --stacktrace --info

# Runtime stage
FROM openjdk:21-slim

# Install necessary packages
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create app user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Set working directory
WORKDIR /app

# Copy the built JAR from build stage (adjust path for multi-module)
COPY --from=build /app/backend/build/libs/medora-backend.jar app.jar

# Create directories for uploads and models
RUN mkdir -p /app/uploads /app/models && \
    chown -R appuser:appuser /app

# Switch to app user
USER appuser

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8080/actuator/health || exit 1

# Run the application
ENTRYPOINT ["java", "-jar", "app.jar"] 
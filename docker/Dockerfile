# Multi-stage: build Angular, then Spring Boot JAR
# FROM node:20-alpine AS frontend-build
# WORKDIR /frontend
# COPY frontend/package*.json ./
# RUN npm ci
# COPY frontend/ ./
# RUN npm run build:monolith
#
# FROM maven:3.9-eclipse-temurin-21 AS backend-build
# WORKDIR /backend
# COPY backend/pom.xml ./
# COPY backend/src ./src
# RUN mvn -B package -DskipTests
#
# FROM eclipse-temurin:21-jre-alpine
# COPY --from=backend-build /backend/target/*.jar app.jar
# EXPOSE 8080
# ENTRYPOINT ["java", "-jar", "/app.jar"]

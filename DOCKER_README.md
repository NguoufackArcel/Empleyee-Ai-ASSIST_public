# CorpIntel Chat - Docker Deployment Guide

This guide will help you build, run, and deploy the CorpIntel Chat application using Docker.

## Prerequisites

- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)
- Docker Hub account (for pushing images)

## Quick Start with Docker Compose

The easiest way to run the entire stack:

```bash
# Clone the repository (or navigate to the project directory)
cd /app

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Stop and remove volumes (clean state)
docker-compose down -v
```

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8001

## Building Individual Images

### Backend Image

```bash
cd backend
docker build -t corpintel-backend:latest .

# Run backend container
docker run -d \
  --name corpintel-backend \
  -p 8001:8001
```

### Frontend Image

```bash
cd frontend
docker build -t corpintel-frontend:latest .

# Run frontend container
docker run -d \
  --name corpintel-frontend \
  -p 3000:80 \
  corpintel-frontend:latest
```

## Pushing to Docker Hub

### 1. Login to Docker Hub

```bash
docker login
# Enter your Docker Hub username and password
```

### 2. Tag Your Images

Replace `yourusername` with your Docker Hub username:

```bash
# Tag backend
docker tag corpintel-backend:latest yourusername/corpintel-backend:latest
docker tag corpintel-backend:latest yourusername/corpintel-backend:v1.0.0

# Tag frontend
docker tag corpintel-frontend:latest yourusername/corpintel-frontend:latest
docker tag corpintel-frontend:latest yourusername/corpintel-frontend:v1.0.0
```

### 3. Push Images to Docker Hub

```bash
# Push backend
docker push yourusername/corpintel-backend:latest
docker push yourusername/corpintel-backend:v1.0.0

# Push frontend
docker push yourusername/corpintel-frontend:latest
docker push yourusername/corpintel-frontend:v1.0.0
```

### 4. Create a Docker Compose File for Public Use


## Environment Variables

### Backend Variables

### Check Container Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Check Container Status

```bash
docker-compose ps
```

### Rebuild Containers

```bash
# Rebuild specific service
docker-compose build backend
docker-compose up -d backend

# Rebuild all services
docker-compose build --no-cache
docker-compose up -d
```

### Access Container Shell

```bash
# Backend
docker exec -it corpintel-backend /bin/bash

# Frontend
docker exec -it corpintel-frontend /bin/sh

```

### Reset Everything

```bash
# Stop and remove all containers, networks, and volumes
docker-compose down -v

# Remove all images
docker rmi corpintel-backend:latest corpintel-frontend:latest

# Rebuild from scratch
docker-compose build --no-cache
docker-compose up -d
```

## Health Checks

All services have built-in health checks:

```bash
# Check health status
docker inspect --format='{{.State.Health.Status}}' corpintel-backend
docker inspect --format='{{.State.Health.Status}}' corpintel-frontend
```

## Image Sizes

Optimized for production:

- **Backend**: ~300-400 MB (Python slim base)
- **Frontend**: ~25-30 MB (nginx alpine + built assets)

## Security Best Practices

1. **Never commit sensitive data**: Use environment variables for secrets
2. **Use specific versions**: Tag images with version numbers
3. **Scan images**: Use `docker scan` to check for vulnerabilities
4. **Minimal base images**: Use Alpine or slim variants
5. **Non-root user**: Run containers as non-root (already configured)
6. **Update regularly**: Keep base images and dependencies updated

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Build and Push Docker Images

on:
  push:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Login to Docker Hub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}
      
      - name: Build and push backend
        uses: docker/build-push-action@v4
        with:
          context: ./backend
          push: true
          tags: |
            yourusername/corpintel-backend:latest
            yourusername/corpintel-backend:${{ github.sha }}
      
      - name: Build and push frontend
        uses: docker/build-push-action@v4
        with:
          context: ./frontend
          push: true
          tags: |
            yourusername/corpintel-frontend:latest
            yourusername/corpintel-frontend:${{ github.sha }}
```

## Support

For issues or questions:
1. Check container logs: `docker-compose logs -f`
2. Verify environment variables are set correctly
3. Ensure ports 3000, 8001, and 27017 are not in use
4. Check Docker and Docker Compose versions

---

**Happy Dockerizing! 🐳**
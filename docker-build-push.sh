#!/bin/bash

# CorpIntel Chat - Docker Build and Push Script
# This script helps you build and push Docker images to Docker Hub

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
VERSION=${1:-"latest"}
DOCKER_USERNAME=${DOCKER_USERNAME:-""}

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}CorpIntel Chat - Docker Build & Push${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if Docker username is set
if [ -z "$DOCKER_USERNAME" ]; then
    echo -e "${RED}Error: DOCKER_USERNAME not set${NC}"
    echo "Usage: DOCKER_USERNAME=yourusername ./docker-build-push.sh [version]"
    echo "Example: DOCKER_USERNAME=johndoe ./docker-build-push.sh v1.0.0"
    exit 1
fi

echo -e "${GREEN}Building images with version: ${VERSION}${NC}"
echo ""

# Build Backend
echo -e "${BLUE}Building backend image...${NC}"
cd backend
docker build -t corpintel-backend:${VERSION} -t corpintel-backend:latest .
docker tag corpintel-backend:${VERSION} ${DOCKER_USERNAME}/corpintel-backend:${VERSION}
docker tag corpintel-backend:latest ${DOCKER_USERNAME}/corpintel-backend:latest
cd ..
echo -e "${GREEN}✓ Backend image built${NC}"
echo ""

# Build Frontend
echo -e "${BLUE}Building frontend image...${NC}"
cd frontend
docker build -t corpintel-frontend:${VERSION} -t corpintel-frontend:latest .
docker tag corpintel-frontend:${VERSION} ${DOCKER_USERNAME}/corpintel-frontend:${VERSION}
docker tag corpintel-frontend:latest ${DOCKER_USERNAME}/corpintel-frontend:latest
cd ..
echo -e "${GREEN}✓ Frontend image built${NC}"
echo ""

# Show built images
echo -e "${BLUE}Built images:${NC}"
docker images | grep corpintel
echo ""

# Ask for confirmation to push
read -p "Do you want to push images to Docker Hub? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]
then
    echo -e "${BLUE}Logging in to Docker Hub...${NC}"
    docker login
    
    echo -e "${BLUE}Pushing backend images...${NC}"
    docker push ${DOCKER_USERNAME}/corpintel-backend:${VERSION}
    docker push ${DOCKER_USERNAME}/corpintel-backend:latest
    echo -e "${GREEN}✓ Backend images pushed${NC}"
    
    echo -e "${BLUE}Pushing frontend images...${NC}"
    docker push ${DOCKER_USERNAME}/corpintel-frontend:${VERSION}
    docker push ${DOCKER_USERNAME}/corpintel-frontend:latest
    echo -e "${GREEN}✓ Frontend images pushed${NC}"
    
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}Successfully pushed all images!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "Your images are now available at:"
    echo "  - ${DOCKER_USERNAME}/corpintel-backend:${VERSION}"
    echo "  - ${DOCKER_USERNAME}/corpintel-backend:latest"
    echo "  - ${DOCKER_USERNAME}/corpintel-frontend:${VERSION}"
    echo "  - ${DOCKER_USERNAME}/corpintel-frontend:latest"
    echo ""
    echo "To use these images, update docker-compose.yml with:"
    echo "  backend:"
    echo "    image: ${DOCKER_USERNAME}/corpintel-backend:${VERSION}"
    echo "  frontend:"
    echo "    image: ${DOCKER_USERNAME}/corpintel-frontend:${VERSION}"
else
    echo -e "${BLUE}Images built but not pushed.${NC}"
fi

echo ""
echo -e "${GREEN}Done!${NC}"

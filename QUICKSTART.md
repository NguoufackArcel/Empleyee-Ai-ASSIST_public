# CorpIntel Chat - Quick Start Guide

## 🚀 Deploy with Docker (Fastest Way)

### 1. Start the Application

```bash
# Clone/navigate to project directory
cd /app

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### 2. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8001/api
- **API Docs**: http://localhost:8001/docs

### 3. Test the Application

Open http://localhost:3000 in your browser and:
1. Try the chat interface with sample questions
2. Navigate to "Dashboards" to see data visualizations
3. Check "Data" section to view and export department data

### 4. Stop the Application

```bash
docker-compose down

# To remove all data (fresh start)
docker-compose down -v
```

---

## 📦 Build & Push to Docker Hub

### 1. Set Your Docker Hub Username

```bash
export DOCKER_USERNAME=yourusername
```

### 2. Build Images

```bash
# Using the helper script
./docker-build-push.sh v1.0.0

# Or manually
cd backend && docker build -t $DOCKER_USERNAME/corpintel-backend:latest .
cd ../frontend && docker build -t $DOCKER_USERNAME/corpintel-frontend:latest .
```

### 3. Push to Docker Hub

```bash
# Login
docker login

# Push
docker push $DOCKER_USERNAME/corpintel-backend:latest
docker push $DOCKER_USERNAME/corpintel-frontend:latest
```

### 4. Use Your Images

Update `docker-compose.prod.yml` with your username:

```yaml
services:
  backend:
    image: yourusername/corpintel-backend:latest
  
  frontend:
    image: yourusername/corpintel-frontend:latest
```

Then deploy:

```bash
docker-compose -f docker-compose.prod.yml up -d
```

---

## 🛠️ Common Commands

```bash
# Rebuild specific service
docker-compose build backend
docker-compose up -d backend

# View specific service logs
docker-compose logs -f frontend

# Restart services
docker-compose restart

# Execute command in container
docker exec -it corpintel-backend bash
docker exec -it corpintel-mongodb mongosh

# Check health
docker inspect --format='{{.State.Health.Status}}' corpintel-backend
```

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
MONGO_PASSWORD=your_secure_password
OPENAI_API_KEY=your_openai_key
DOCKER_USERNAME=your_dockerhub_username
```

### Custom Backend URL

For frontend, update during build or in `.env`:

```env
REACT_APP_BACKEND_URL=http://your-backend-url
```

---

## 📖 Full Documentation

- **Docker Guide**: [DOCKER_README.md](DOCKER_README.md)
- **Application Guide**: [README.md](README.md)

---

## ❓ Troubleshooting

### Port Already in Use

```bash
# Find process using port
lsof -i :3000
lsof -i :8001

# Kill process
kill -9 <PID>
```

### Container Won't Start

```bash
# Check logs
docker-compose logs backend

# Rebuild
docker-compose build --no-cache backend
docker-compose up -d
```

### MongoDB Connection Issues

```bash
# Check MongoDB is running
docker-compose ps mongodb

# Check MongoDB logs
docker-compose logs mongodb

# Restart MongoDB
docker-compose restart mongodb
```

---

## 🎉 That's It!

Your CorpIntel Chat application is now running in Docker containers and ready to deploy anywhere!

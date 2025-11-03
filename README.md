# CorpIntel Chat - Corporate AI Assistant MVP

CorpIntel Chat is an AI-powered chatbot platform designed to help employees quickly access company information and data. The application features an intuitive chat interface and comprehensive data visualization dashboard.

## Features

### Chat Interface
- **AI-Powered Responses**: Intelligent responses using OpenAI GPT-4o-mini (or Emergent LLM key)
- **Demo Fallback**: Pre-configured demo responses when AI is unavailable
- **Chat History**: Persistent conversation history stored in MongoDB
- **Export Functionality**: Download chat conversations as text files
- **Sample Questions**: Quick-start buttons for common queries

### Data Dashboard
- **Departmental Data**: Organized data for HR, Finance, Projects, Knowledge Base, and Reports
- **Collapsible Sections**: Clean accordion-style display using Shadcn UI components
- **Data Tables**: Sortable, filterable tables with professional styling
- **CSV Export**: Export any department's data to CSV/Excel format
- **Mock Data**: Pre-loaded sample datasets for demo purposes

### Design Highlights
- Modern, minimalist UI with blue-gray color scheme
- Responsive design optimized for tablets and PCs
- Smooth transitions and micro-animations
- Space Grotesk font for headings, Inter for body text
- Glass-morphism effects and soft shadows

## Tech Stack

**Frontend:**
- React 19
- React Router for navigation
- TailwindCSS for styling
- Shadcn UI components (Accordion, Button, Card, Textarea)
- Axios for API calls
- Lucide React for icons

**Backend:**
- FastAPI (Python)
- Motor (async MongoDB driver)
- emergentintegrations library for LLM integration
- Pydantic for data validation

**Database:**
- MongoDB

## Installation & Setup

### Option 1: Docker (Recommended)

The fastest way to get started! See **[DOCKER_README.md](DOCKER_README.md)** for complete Docker deployment guide.

```bash
# Quick start with Docker Compose
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# Backend: http://localhost:8001
```

### Option 2: Manual Installation

#### Prerequisites
- Node.js (v16+)
- Python 3.11+
- MongoDB
- Yarn package manager

### Backend Setup

1. Navigate to the backend directory:
```bash
cd /app/backend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables in `/app/backend/.env`:
```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="corpintel_database"
CORS_ORIGINS="*"
EMERGENT_LLM_KEY=sk-emergent-a36Bd6055C969Ac746
OPENAI_API_KEY=your_openai_api_key_here
```

**Important**: 
- The `EMERGENT_LLM_KEY` is pre-configured and will work out of the box
- If you have your own OpenAI API key, add it to `OPENAI_API_KEY` (optional)
- The system will use `OPENAI_API_KEY` if provided, otherwise falls back to `EMERGENT_LLM_KEY`
- If no keys work, the system uses pre-configured demo responses

4. Start the backend server:
```bash
# The backend is managed by supervisor
sudo supervisorctl restart backend
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd /app/frontend
```

2. Install dependencies:
```bash
yarn install
```

3. The frontend environment is pre-configured in `/app/frontend/.env`:
```env
REACT_APP_BACKEND_URL=https://ai-employee-help.preview.emergentagent.com
```

4. Start the frontend:
```bash
# The frontend is managed by supervisor
sudo supervisorctl restart frontend
```

## Usage

### Chat Interface
1. Navigate to the home page (`/`)
2. Use the sample question buttons or type your own question
3. Click "Generate Response" or press Enter to send
4. Export chat history using the "Export Chat" button

**Sample Questions:**
- "What is the status of Project Orion?"
- "Tell me about the HR team"
- "Show me the current budget status"
- "What's the latest financial report?"

### Data Dashboard
1. Navigate to `/data` using the sidebar
2. Click on any department accordion to expand and view data
3. Use "Export CSV" button to download department data
4. Tables include:
   - **HR**: Employee information (5 employees)
   - **Finance**: Budget and spending data (5 projects)
   - **Projects**: Active projects with status (5 projects)
   - **Knowledge Base**: Company documentation (5 articles)
   - **Reports**: Generated reports (5 reports)

## API Endpoints

### Chat
- `POST /api/chat` - Send a message and get AI response
  ```json
  {
    "message": "What is the status of Project Orion?",
    "session_id": "session_123"
  }
  ```

- `GET /api/chat/history/{session_id}` - Get chat history for a session

### Data
- `GET /api/departments` - Get list of all departments
- `GET /api/data/{department}` - Get data for a specific department
  - Available departments: `hr`, `finance`, `projects`, `knowledge_base`, `reports`

## Demo Responses

The application includes pre-configured demo responses for common queries:

- **Project Orion**: "Project Orion is currently 75% complete and on track for Q4 delivery..."
- **HR Team**: "The HR department consists of 5 team members including Alice Johnson..."
- **Budget**: "Based on our Q4 2025 financial data, we have 5 major projects..."
- **Finance**: "Our current financial overview shows multiple active projects..."

These responses are used when:
1. No OpenAI API key is provided
2. API key is invalid or has quota issues
3. AI service is temporarily unavailable

## Mock Data Structure

The application comes with comprehensive mock data:

- **5 HR employees** with positions, salaries, and status
- **5 Finance projects** with budgets, spending, and status
- **5 Active projects** with completion %, team info, and deadlines
- **5 Knowledge Base articles** with categories and view counts
- **5 Reports** with types, departments, and file sizes

## Architecture

```
/app/
├── backend/
│   ├── server.py           # FastAPI application
│   ├── .env               # Environment variables
│   └── requirements.txt   # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── ChatPage.jsx      # Chat interface
│   │   │   └── DataPage.jsx      # Data dashboard
│   │   ├── components/
│   │   │   ├── Sidebar.jsx       # Navigation sidebar
│   │   │   └── ui/               # Shadcn UI components
│   │   ├── App.js
│   │   └── App.css
│   ├── package.json
│   └── .env
└── README.md
```

## Customization

### Adding New Departments
Edit `/app/backend/server.py` and add data to the `MOCK_DATA` dictionary:

```python
MOCK_DATA = {
    "your_department": [
        {"id": "1", "field": "value", ...},
        # Add more records
    ]
}
```

### Adding New Demo Responses
Edit the `DEMO_RESPONSES` dictionary in `server.py`:

```python
DEMO_RESPONSES = {
    "keyword": "Your custom response here",
}
```

### Changing AI Model
The application uses `gpt-4o-mini` by default. To change the model, edit `server.py`:

```python
chat_client = LlmChat(...).with_model("openai", "gpt-4o")  # or other model
```

## Troubleshooting

### Backend Issues
- Check logs: `tail -f /var/log/supervisor/backend.err.log`
- Verify MongoDB is running: `sudo systemctl status mongod`
- Restart backend: `sudo supervisorctl restart backend`

### Frontend Issues
- Check logs: `tail -f /var/log/supervisor/frontend.err.log`
- Clear cache: `rm -rf /app/frontend/node_modules/.cache`
- Restart frontend: `sudo supervisorctl restart frontend`

### AI Not Responding
- Verify API keys in `/app/backend/.env`
- Check backend logs for error messages
- The system will automatically fall back to demo responses if AI fails

## Production Deployment Notes

### Docker Deployment

This project includes full Docker support for easy deployment:

**Quick Deploy with Docker:**
```bash
# Start all services (frontend, backend, MongoDB)
docker-compose up -d

# Push to Docker Hub
docker tag corpintel-backend:latest yourusername/corpintel-backend:latest
docker tag corpintel-frontend:latest yourusername/corpintel-frontend:latest
docker push yourusername/corpintel-backend:latest
docker push yourusername/corpintel-frontend:latest
```

See **[DOCKER_README.md](DOCKER_README.md)** for complete Docker documentation including:
- Building individual images
- Pushing to Docker Hub
- Kubernetes deployment
- CI/CD integration
- Troubleshooting

### Manual Deployment

Before deploying to production:

1. **Security**: 
   - Update CORS_ORIGINS to specific domains
   - Use environment-specific API keys
   - Enable authentication/authorization

2. **Database**:
   - Use a production MongoDB instance
   - Implement proper indexing
   - Set up backups

3. **Performance**:
   - Enable caching for frequent queries
   - Implement rate limiting
   - Use CDN for static assets

4. **Monitoring**:
   - Set up logging and monitoring
   - Track API usage and costs
   - Monitor error rates

## License

This is an MVP demo application. For production use, ensure compliance with OpenAI's usage policies and your organization's data handling requirements.

## Support

For issues or questions, refer to the system logs or contact your development team.

---

**Version**: 1.0.0  
**Status**: MVP Demo Ready  
**Last Updated**: November 2025

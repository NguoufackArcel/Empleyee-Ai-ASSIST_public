# CorpIntel Chat - Corporate AI Assistant MVP

CorpIntel Chat is an AI-powered chatbot platform designed to help employees quickly access company information and data. The application features an intuitive chat interface and comprehensive data visualization dashboard.

## Features

### Chat Interface
- **AI-Powered Responses**: Intelligent responses using OpenAI GPT-4o-mini (or Emergent LLM key)
- **Demo Fallback**: Pre-configured demo responses when AI is unavailable
- **Chat History**: Persistent conversation history in browser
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
- Chromadb
- Langchain for LLM / Agent integration
- Pydantic for data validation

**Database:**
- Chromadb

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
- Chromadb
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
OPENAI_API_KEY=your_openai_api_key_here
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


## Troubleshooting

### AI Not Responding
- Verify API keys in `/app/backend/.env`
- Check backend logs for error messages
- The system will automatically fall back to demo responses if AI fails

## Production Deployment Notes

### Docker Deployment

This project includes full Docker support for easy deployment:

**Quick Deploy with Docker:**

See **[DOCKER_README.md](DOCKER_README.md)** for complete Docker documentation including:
- Building individual images
- Pushing to Docker Hub
- Kubernetes deployment
- CI/CD integration
- Troubleshooting

## License

This is an MVP demo application. For production use, ensure compliance with OpenAI's usage policies and your organization's data handling requirements.

## Support

For issues or questions, refer to the system logs or contact your development team.

---

**Version**: 1.0.0  
**Status**: MVP Demo Ready  
**Last Updated**: November 2025

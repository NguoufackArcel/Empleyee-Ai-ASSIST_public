from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Mock data for departments
MOCK_DATA = {
    "hr": [
        {"id": "1", "name": "Alice Johnson", "department": "HR", "position": "HR Manager", "salary": 85000, "status": "Active"},
        {"id": "2", "name": "Bob Smith", "department": "HR", "position": "Recruiter", "salary": 65000, "status": "Active"},
        {"id": "3", "name": "Carol White", "department": "HR", "position": "HR Coordinator", "salary": 55000, "status": "Active"},
        {"id": "4", "name": "David Brown", "department": "HR", "position": "Training Specialist", "salary": 60000, "status": "On Leave"},
        {"id": "5", "name": "Emma Davis", "department": "HR", "position": "Benefits Administrator", "salary": 58000, "status": "Active"}
    ],
    "finance": [
        {"id": "1", "project": "Cloud Migration", "budget": 250000, "spent": 180000, "status": "On Track", "quarter": "Q4 2025"},
        {"id": "2", "project": "Marketing Campaign", "budget": 120000, "spent": 115000, "status": "At Risk", "quarter": "Q4 2025"},
        {"id": "3", "project": "Office Renovation", "budget": 80000, "spent": 45000, "status": "On Track", "quarter": "Q1 2026"},
        {"id": "4", "project": "Software Licenses", "budget": 50000, "spent": 48000, "status": "On Track", "quarter": "Q4 2025"},
        {"id": "5", "project": "Employee Training", "budget": 30000, "spent": 22000, "status": "On Track", "quarter": "Q4 2025"}
    ],
    "projects": [
        {"id": "1", "name": "Project Orion", "status": "75% Complete", "lead": "Sarah Chen", "team_size": 8, "deadline": "2025-12-15", "priority": "High"},
        {"id": "2", "name": "Project Phoenix", "status": "40% Complete", "lead": "Michael Park", "team_size": 5, "deadline": "2026-02-28", "priority": "Medium"},
        {"id": "3", "name": "Project Atlas", "status": "90% Complete", "lead": "Jennifer Liu", "team_size": 6, "deadline": "2025-11-30", "priority": "High"},
        {"id": "4", "name": "Project Nova", "status": "20% Complete", "lead": "Robert Kim", "team_size": 4, "deadline": "2026-03-31", "priority": "Low"},
        {"id": "5", "name": "Project Zenith", "status": "60% Complete", "lead": "Amanda Taylor", "team_size": 7, "deadline": "2026-01-15", "priority": "Medium"}
    ],
    "knowledge_base": [
        {"id": "1", "title": "Employee Onboarding Guide", "category": "HR", "last_updated": "2025-10-15", "views": 245, "author": "HR Team"},
        {"id": "2", "title": "IT Security Best Practices", "category": "IT", "last_updated": "2025-10-20", "views": 389, "author": "IT Security"},
        {"id": "3", "title": "Expense Reporting Process", "category": "Finance", "last_updated": "2025-10-10", "views": 512, "author": "Finance Team"},
        {"id": "4", "title": "Remote Work Policy", "category": "HR", "last_updated": "2025-09-30", "views": 678, "author": "HR Management"},
        {"id": "5", "title": "Product Development Workflow", "category": "Engineering", "last_updated": "2025-10-18", "views": 423, "author": "Engineering Lead"}
    ],
    "reports": [
        {"id": "1", "name": "Q4 2025 Performance Review", "type": "Quarterly", "department": "All", "generated": "2025-10-25", "size": "2.4 MB"},
        {"id": "2", "name": "October Attendance Report", "type": "Monthly", "department": "HR", "generated": "2025-10-23", "size": "845 KB"},
        {"id": "3", "name": "Budget Utilization Analysis", "type": "Quarterly", "department": "Finance", "generated": "2025-10-20", "size": "1.8 MB"},
        {"id": "4", "name": "Project Status Dashboard", "type": "Weekly", "department": "Projects", "generated": "2025-10-25", "size": "623 KB"},
        {"id": "5", "name": "IT Infrastructure Health Check", "type": "Monthly", "department": "IT", "generated": "2025-10-22", "size": "1.2 MB"}
    ]
}

# Demo responses for when OpenAI is not available
DEMO_RESPONSES = {
    "project orion": "Project Orion is currently 75% complete and on track for Q4 delivery. The team lead is Sarah Chen with 8 team members. The deadline is December 15, 2025, and it's marked as high priority.",
    "hr": "The HR department consists of 5 team members including Alice Johnson (HR Manager), Bob Smith (Recruiter), Carol White (HR Coordinator), David Brown (Training Specialist - currently on leave), and Emma Davis (Benefits Administrator). Most team members are active.",
    "budget": "Based on our Q4 2025 financial data, we have 5 major projects: Cloud Migration ($250K budget, $180K spent), Marketing Campaign ($120K budget, $115K spent - at risk), Office Renovation ($80K budget, $45K spent), Software Licenses ($50K budget, $48K spent), and Employee Training ($30K budget, $22K spent). Most projects are on track.",
    "finance": "Our current financial overview shows multiple active projects. The Cloud Migration project has the largest budget at $250,000 with $180,000 spent. The Marketing Campaign is flagged as 'At Risk' with $115,000 spent out of $120,000 budget. Overall budget utilization is healthy across departments.",
    "default": "I'm the CorpIntel Chat assistant. I can help you with information about projects, HR, finance, knowledge base articles, and reports. Try asking me about specific projects like 'Project Orion' or department information!"
}

# Models
class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ChatRequest(BaseModel):
    message: str
    session_id: str

class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: datetime

class DepartmentData(BaseModel):
    department: str
    data: List[dict]

# API Routes
@api_router.get("/")
async def root():
    return {"message": "CorpIntel Chat API"}

@api_router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a message and get AI response with fallback to demo responses"""
    try:
        # Save user message
        user_msg = ChatMessage(
            session_id=request.session_id,
            role="user",
            content=request.message
        )
        user_doc = user_msg.model_dump()
        user_doc['timestamp'] = user_doc['timestamp'].isoformat()
        await db.chat_messages.insert_one(user_doc)
        
        # Try to get AI response
        ai_response = None
        openai_key = os.environ.get('OPENAI_API_KEY')
        emergent_key = os.environ.get('EMERGENT_LLM_KEY')
        
        # Use available key (prefer OPENAI_API_KEY if provided, otherwise EMERGENT_LLM_KEY)
        api_key = openai_key if openai_key else emergent_key
        
        if api_key:
            try:
                # Initialize chat with context about company data
                chat_client = LlmChat(
                    api_key=api_key,
                    session_id=request.session_id,
                    system_message="""You are CorpIntel Chat, an AI assistant for corporate employees. 
                    You help answer questions about company data including HR, Finance, Projects, Knowledge Base, and Reports.
                    Be concise, professional, and helpful. Use the context provided to answer questions accurately.
                    
                    Available company data includes:
                    - HR: Employee information (5 employees)
                    - Finance: Budget and spending across 5 projects
                    - Projects: 5 active projects (Orion, Phoenix, Atlas, Nova, Zenith)
                    - Knowledge Base: Company documentation and guides
                    - Reports: Various departmental reports
                    """
                ).with_model("openai", "gpt-4o-mini")
                
                user_message = UserMessage(text=request.message)
                ai_response = await chat_client.send_message(user_message)
                logger.info(f"AI response generated successfully for session {request.session_id}")
            except Exception as e:
                logger.warning(f"AI generation failed: {str(e)}. Falling back to demo response.")
                ai_response = None
        
        # Fallback to demo responses if AI fails or no key
        if not ai_response:
            message_lower = request.message.lower()
            ai_response = DEMO_RESPONSES.get("default")
            
            for key, response in DEMO_RESPONSES.items():
                if key != "default" and key in message_lower:
                    ai_response = response
                    break
        
        # Save AI response
        ai_msg = ChatMessage(
            session_id=request.session_id,
            role="assistant",
            content=ai_response
        )
        ai_doc = ai_msg.model_dump()
        ai_doc['timestamp'] = ai_doc['timestamp'].isoformat()
        await db.chat_messages.insert_one(ai_doc)
        
        return ChatResponse(
            response=ai_response,
            session_id=request.session_id,
            timestamp=datetime.now(timezone.utc)
        )
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/chat/history/{session_id}", response_model=List[ChatMessage])
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    messages = await db.chat_messages.find(
        {"session_id": session_id},
        {"_id": 0}
    ).sort("timestamp", 1).to_list(1000)
    
    for msg in messages:
        if isinstance(msg['timestamp'], str):
            msg['timestamp'] = datetime.fromisoformat(msg['timestamp'])
    
    return messages

@api_router.get("/departments")
async def get_departments():
    """Get list of all departments"""
    return {
        "departments": [
            {"id": "hr", "name": "Human Resources", "count": len(MOCK_DATA["hr"])},
            {"id": "finance", "name": "Finance", "count": len(MOCK_DATA["finance"])},
            {"id": "projects", "name": "Projects", "count": len(MOCK_DATA["projects"])},
            {"id": "knowledge_base", "name": "Knowledge Base", "count": len(MOCK_DATA["knowledge_base"])},
            {"id": "reports", "name": "Reports", "count": len(MOCK_DATA["reports"])}
        ]
    }

@api_router.get("/data/{department}")
async def get_department_data(department: str):
    """Get data for a specific department"""
    if department not in MOCK_DATA:
        raise HTTPException(status_code=404, detail="Department not found")
    
    return {
        "department": department,
        "data": MOCK_DATA[department]
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

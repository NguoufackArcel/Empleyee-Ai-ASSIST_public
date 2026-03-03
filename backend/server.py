from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from pydantic import BaseModel
from datetime import datetime, timezone
import json
from langchain.agents import AgentExecutor
from langchain.schema import AIMessage, HumanMessage
from langchain.memory import ConversationTokenBufferMemory
from langchain_openai import ChatOpenAI
from langChainTools import main_agent, helper, GetStoreNamesTool, RelevantDocumentsTool, load_sync_tool, code_agent_tool, document_agent_tool

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Create the main app without a prefix
# Mount BOOK_DIR as static files so frontend can access generated images/pdfs via HTTP
BOOK_DIR_ENV = os.getenv("BOOK_DIR")
BOOK_DIR_PATH = Path(BOOK_DIR_ENV) if BOOK_DIR_ENV else ROOT_DIR.parent / "Data"
app = FastAPI()
if BOOK_DIR_PATH.exists():
    app.mount("/files", StaticFiles(directory=str(BOOK_DIR_PATH)), name="files")
else:
    logging.getLogger(__name__).warning(f"BOOK_DIR path does not exist: {BOOK_DIR_PATH}; static files not mounted")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create ChatOpenAI model for memory
model = helper.model

# Initialize conversation memory with token limit
memory = ConversationTokenBufferMemory(
    llm=model,
    max_token_limit=1000,
)

# Create main executor for LangChain agent
main_executor = AgentExecutor(
    agent=main_agent,
    tools=[
        GetStoreNamesTool(),
        RelevantDocumentsTool(),
        load_sync_tool,
        code_agent_tool,
        document_agent_tool,
    ],
    verbose=True,
    handle_parsing_errors=True
)

# Function to load data from JSON files
def load_company_data_from_files():
    """Load CompanyData from JSON files in Data directory"""
    # Prefer `BOOK_DIR` environment variable but tolerate other common locations.
    books_dir_env = os.getenv("BOOK_DIR")
    candidates = []
    if books_dir_env:
        candidates.append(Path(books_dir_env))
    candidates.extend([
        ROOT_DIR.parent / "Data",
        ROOT_DIR / "Data",
        Path("/app/data"),
        Path("/Data"),
    ])

    data_dir = None
    for cand in candidates:
        try:
            if cand and cand.exists():
                data_dir = cand
                logger.info(f"Using data directory: {data_dir}")
                break
        except Exception:
            continue

    if data_dir is None:
        data_dir = Path(books_dir_env) if books_dir_env else ROOT_DIR.parent / "Data"
        logger.warning(f"No existing data directory found; falling back to: {data_dir}")

    company_data = {}
    department_folders = ["hr", "finance", "projects", "knowledge_base", "reports"]

    for folder in department_folders:
        folder_path = data_dir / folder
        json_file = folder_path / f"{folder}.json"

        if json_file.exists():
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    content = json.load(f)
                    company_data[folder] = content.get(folder, [])
                    logger.info(f"Loaded {len(company_data[folder])} items from {json_file}")
            except Exception as e:
                logger.error(f"Error loading {json_file}: {str(e)}")
                company_data[folder] = []
        else:
            logger.warning(f"File not found: {json_file}")
            company_data[folder] = []

    return company_data

# Load data from JSON files
CompanyData = load_company_data_from_files()

# Models
class ChatRequest(BaseModel):
    message: str
    session_id: str

class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: datetime

# API Routes
@api_router.get("/")
async def root():
    return {"message": "CorpIntel Chat API"}

@api_router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a message and get AI response using LangChain main agent"""
    try:
        # Add user message to memory
        memory.chat_memory.add_message(HumanMessage(content=request.message))
        
        # Get chat history from memory (excluding the current message)
        chat_history = memory.chat_memory.messages[:-1]
        
        # Invoke the main agent executor
        result = main_executor.invoke({
            "input": request.message,
            "chat_history": chat_history
        })
        ai_response = result.get("output", "")
        logger.info(f"AI response generated for session {request.session_id}")
        
        # Add AI response to memory
        memory.chat_memory.add_message(AIMessage(content=ai_response))
        
        return ChatResponse(
            response=ai_response,
            session_id=request.session_id,
            timestamp=datetime.now(timezone.utc)
        )
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/departments")
async def get_departments():
    """Get list of all departments"""
    return {
        "departments": [
            {"id": "hr", "name": "Human Resources", "count": len(CompanyData["hr"])},
            {"id": "finance", "name": "Finance", "count": len(CompanyData["finance"])},
            {"id": "projects", "name": "Projects", "count": len(CompanyData["projects"])},
            {"id": "knowledge_base", "name": "Knowledge Base", "count": len(CompanyData["knowledge_base"])},
            {"id": "reports", "name": "Reports", "count": len(CompanyData["reports"])}
        ]
    }

@api_router.get("/data/{department}")
async def get_department_data(department: str):
    """Get data for a specific department"""
    if department not in CompanyData:
        raise HTTPException(status_code=404, detail="Department not found")
    
    return {
        "department": department,
        "data": CompanyData[department]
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

@app.on_event("startup")
async def startup_load_vector_stores():
    """Load data into vector stores on startup"""
    logger.info("Loading data into vector stores...")
    
    # Get list of available stores using helper function
    store_names = helper.get_stores_in_db()
    
    if not store_names:
        logger.warning("No store folders found in BOOK_DIR")
        return
    
    logger.info(f"Found stores: {', '.join(store_names)}")
    
    # Load data for each store
    for store_name in store_names:
        try:
            logger.info(f"Loading documents from {store_name} into vector store...")
            helper.load_split_persist_books(store_name)
            logger.info(f"Successfully loaded {store_name} vector store")
        except Exception as e:
            logger.error(f"Error loading {store_name} vector store: {str(e)}")
    
    logger.info("Vector store loading complete")


@api_router.get("/generated")
async def get_generated_files():
    """Return URLs for generated images and PDFs found under BOOK_DIR."""
    books_dir_env = os.getenv("BOOK_DIR")
    base_dir = Path(books_dir_env) if books_dir_env else ROOT_DIR.parent / "Data"

    images = []
    pdfs = []

    images_dir = base_dir / "Images"
    if images_dir.exists() and images_dir.is_dir():
        for f in sorted(images_dir.iterdir()):
            if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"):
                images.append(f"/files/Images/{f.name}")

    # Find pdfs anywhere under base_dir (including subfolders)
    for p in sorted(base_dir.rglob("*.pdf")):
        if p.is_file():
            rel = p.relative_to(base_dir)
            pdfs.append(f"/files/{'/'.join(rel.parts)}")

    return {"images": images, "pdfs": pdfs}
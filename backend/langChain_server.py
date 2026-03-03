from langchain.memory import FirestoreChatMessageHistory
from langchain.memory import ConversationTokenBufferMemory
from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from pathlib import Path
import os
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

from langchain_openai import ChatOpenAI

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

llm = ChatOpenAI(model="gpt-4o", api_key=OPENAI_API_KEY)
#response = llm.invoke("Tell me a joke.")

chatHistory = FirestoreChatMessageHistory(
    collection_name="chat_histories",
    session_id="abc123",
    user_id="user42",
    firestore_client=None  # Uses default client
)

# Add messages
#chatHistory.add_user_message("Hello!")
#chatHistory.add_ai_message("Hi there! How can I help you?")

# Fetch messages
#messages = chatHistory.messages

####################################################
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.schema import AIMessage, HumanMessage, SystemMessage
from langchain.memory import ConversationTokenBufferMemory

# Load environment variables from .env
load_dotenv()

# Create a ChatOpenAI model
model = ChatOpenAI(model="gpt-4o", api_key=os.getenv("OPENAI_API_KEY"))

# Initialize conversation memory with token limit
memory = ConversationTokenBufferMemory(
    llm=model,
    max_token_limit=1000,  # <-- limit history
)

# Set an initial system message (optional)
system_message = SystemMessage(content="You are a helpful AI assistant. Use the conversation history to answer user queries.")
memory.chat_memory.add_message(system_message)

def knowledge_base(query: str, context: str) -> str:
    memory.chat_memory.add_message(SystemMessage(content="Here the context data: " + context))  # Add context as system message
    memory.chat_memory.add_message(HumanMessage(content=query))  # Add user message

    # Get AI response using history
    result = model.invoke(memory.chat_memory.messages)
    response = result.content
    memory.chat_memory.add_message(AIMessage(content=response))  # Add AI message


#####################################################



#####################################################
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.schema import AIMessage, HumanMessage, SystemMessage

# Load environment variables from .env
load_dotenv()

# Create a ChatOpenAI model
model = ChatOpenAI(model="gpt-4o", api_key=os.getenv("OPENAI_API_KEY"))

# Initialize chat history
chat_history = []

# Set an initial system message (optional)
system_message = SystemMessage(content="You are a helpful AI assistant. Use the conversation history to answer user queries.")
chat_history.append(system_message)  # Add system message to chat history

def knowledge_base(query: str, context: str) -> str:
    chat_history.append(SystemMessage(content="Here the context data: " + context))  # Add context as system message
    chat_history.append(HumanMessage(content=query))  # Add user message
    
    # Get AI response using history
    result = model.invoke(chat_history)
    response = result.content
    chat_history.append(AIMessage(content=response))  # Add AI message

########################################################
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
import os

# Initialize embeddings
embeddings = OpenAIEmbeddings(api_key=os.getenv("OPENAI_API_KEY"))

# Function to create and persist vector store
def create_vector_store(docs, store_name):
    db_dir = os.getenv("DB_DIR", "db")
    persistent_directory = os.path.join(db_dir, store_name)
    
    if not os.path.exists(persistent_directory):
        print(f"\n--- Creating vector store {store_name} ---")
        db = Chroma.from_documents(
            docs, embeddings, persist_directory=persistent_directory
        )
        print(f"--- Finished creating vector store {store_name} ---")
    else:
        print(f"Vector store {store_name} already exists. Loading and adding new documents...")
        db = Chroma(persist_directory=persistent_directory, embedding_function=embeddings)
        db.add_documents(docs)
        print(f"--- Added {len(docs)} new documents to {store_name} ---")
    
    return db

#############################################################


###########################################################
def load_and_split_books(books_dir: str): 
    from langchain_community.document_loaders import PyPDFLoader
    from langchain.text_splitter import RecursiveCharacterTextSplitter

    books_dir = os.getenv("BOOKS_DIR")
    # List all PDF files in the directory
    book_files = [f for f in os.listdir(books_dir) if f.endswith(".pdf")]

    # Read the PDF content from each file and store it with metadata
    documents = []
    for book_file in book_files:
        file_path = os.path.join(books_dir, book_file)
        loader = PyPDFLoader(file_path)
        book_docs = loader.load()
        for doc in book_docs:
            # Add metadata to each document indicating its source
            doc.metadata = {"source": book_file, "modified": str(datetime.now(timezone.utc).date())}
            documents.append(doc)

    # Split the documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=80,
        length_function=len
    )
    docs = text_splitter.split_documents(documents)
    return docs

############################################################

def get_files_recently_modified(books_dir: str, days: int = 1) -> Dict[str, Dict[str, Any]]:
    books_dir = books_dir or os.getenv("BOOK_DIR")
    db_dir = os.getenv("DB_DIR", "db")
    persistent_directory = os.path.join(db_dir, store_name)
    
    # Get all PDF files in directory with their modification times
    current_files = {}
    if os.path.exists(books_dir):
        for book_file in os.listdir(books_dir):
            if book_file.endswith(".pdf"):
                file_path = os.path.join(books_dir, book_file)
                mod_time = os.path.getmtime(file_path)
                current_files[book_file] = {
                    "path": file_path,
                    "modified": mod_time
                }
    return current_files

def get_vector_store_metadata(store_name: str) -> Dict[str, float]:
    db_dir = os.getenv("DB_DIR")
    persistent_directory = os.path.join(db_dir, store_name)
    
    existing_sources = {}
    if os.path.exists(persistent_directory):
        db = Chroma(persist_directory=persistent_directory, embedding_function=embeddings)
        existing_docs = db.get()
        
        # Build map of existing sources and their metadata
        if existing_docs['metadatas']:
            for metadata in existing_docs['metadatas']:
                source = metadata.get('source')
                if source:
                    stored_mod_time = metadata.get('modified', 0)
                    existing_sources[source] = float(stored_mod_time)
    return existing_sources

def delete_deprecated_files_from_vector_store(db, current_files: Dict[str, Dict[str, Any]], existing_sources: Dict[str, float]):
    # Get existing documents metadata from vector store
    existing_docs = db.get()
    # Identify files to process
    files_to_add = []
    files_to_update = []
        
    for file_name, file_info in current_files.items():
        if file_name not in existing_sources:
            # New file
            files_to_add.append(file_name)
        elif file_info['modified'] > existing_sources[file_name]:
            # Modified file
            files_to_update.append(file_name)
        
    # Delete chunks from modified files
    if files_to_update:
        for file_name in files_to_update:
            # Delete all documents with this source
            ids_to_delete = []
            for i, metadata in enumerate(existing_docs['metadatas']):
                if metadata.get('source') == file_name:
                    ids_to_delete.append(existing_docs['ids'][i])
                
            if ids_to_delete:
                db.delete(ids=ids_to_delete)
                print(f"Removed {len(ids_to_delete)} chunks from '{file_name}'")
############################################################


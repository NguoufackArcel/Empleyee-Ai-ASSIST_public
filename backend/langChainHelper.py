from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.schema import AIMessage, HumanMessage, SystemMessage, Document
from langchain.memory import ConversationTokenBufferMemory

from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
import os
from typing import List, Dict, Any

from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser
from langchain_community.document_loaders import JSONLoader
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter


class LangChainHelper:
    def __init__(self):
        # Load environment variables from .env
        load_dotenv()

        # Create a ChatOpenAI model
        self.model = ChatOpenAI(model="gpt-4o", api_key=os.getenv("OPENAI_API_KEY"))

        # Initialize conversation memory with token limit
        self.memory = ConversationTokenBufferMemory(
            llm=self.model,
            max_token_limit=1000,  # <-- limit history
        )

        # Initialize embeddings
        self.embeddings = OpenAIEmbeddings(api_key=os.getenv("OPENAI_API_KEY"))

        self.search_type =  "similarity_score_threshold"
        self.search_kwargs =  {"k": 3, "score_threshold": 0.1}

    def init_conversation(self):
        # Clear existing messages and re-add the system message
        self.memory.chat_memory.clear()
        system_message = SystemMessage(content="You are a helpful AI assistant. Use the conversation history to answer user queries.")
        self.memory.chat_memory.add_message(system_message)

    def get_vector_store(self, store_name: str):
        db_dir = os.getenv("DB_DIR")
        if not db_dir:
            return None
        persistent_directory = os.path.join(db_dir, store_name)
        
        if not os.path.exists(persistent_directory):
            return None  # Store doesn't exist
        
        db = Chroma(persist_directory=persistent_directory, embedding_function=self.embeddings)
        return db

    def knowledge_base(self, query: str, context: str) -> str:
        self.memory.chat_memory.add_message(SystemMessage(content="Here the context data: " + context))  # Add context as system message
        self.memory.chat_memory.add_message(HumanMessage(content=query))  # Add user message

        # Get AI response using history
        result = self.model.invoke(self.memory.chat_memory.messages)
        response = result.content
        self.memory.chat_memory.add_message(AIMessage(content=response))  # Add AI message

        return response

    def get_stores_in_db(self) -> List[str]:
        books_dir = os.getenv("BOOK_DIR")
        stores = []

        if not books_dir:
            return stores

        if not os.path.exists(books_dir):
            return stores  # Directory does not exist

        for store_name in os.listdir(books_dir):
            store_path = os.path.join(books_dir, store_name)
            if os.path.isdir(store_path):
                stores.append(store_name)

        return stores

    # Function to create and persist vector store
    def persist_to_vector_store(self,docs: List[Document], store_name: str):
        db_dir = os.getenv("DB_DIR")
        if not db_dir:
            raise ValueError("DB_DIR environment variable not set")
        persistent_directory = os.path.join(db_dir, store_name)
        
        if not os.path.exists(persistent_directory):
            print(f"\n--- Creating vector store {store_name} ---")
            db = Chroma.from_documents(
                docs, self.embeddings, persist_directory=persistent_directory
            )
            print(f"--- Finished creating vector store {store_name} ---")
        else:
            print(f"Vector store {store_name} already exists. Loading and adding new documents...")
            db = Chroma(persist_directory=persistent_directory, embedding_function=self.embeddings)
            db.add_documents(docs)
            print(f"--- Added {len(docs)} new documents to {store_name} ---")

    def load_split_persist_books(self, store_name: str):
        books_dir = os.getenv("BOOK_DIR")
        if not books_dir:
            raise ValueError("BOOK_DIR environment variable not set")
        
        # Get vector store instance if it exists
        db = self.get_vector_store(store_name)

        fileMetadata = self.get_files_metaData(store_name)
        existingSources = self.get_vector_store_metadata(db)
            

        book_files = self.delete_deprecated_files_from_vector_store(
            db, fileMetadata, existingSources)

        # Read the PDF content from each file and store it with metadata
        documents = []
        for book_file in book_files:
            file_path = os.path.join(books_dir, store_name, book_file)
            loader = None
            
            if file_path.endswith(".pdf"):
                loader = PyPDFLoader(file_path)
            elif file_path.endswith(".json"):
                # JSONLoader requires jq_schema to extract content
                # Use "." to get all content from the JSON file
                loader = JSONLoader(
                    file_path=file_path,
                    jq_schema=".",
                    text_content=False
                )

            if loader:
                book_docs = loader.load()
                for doc in book_docs:
                    # Add metadata to each document indicating its source
                    from datetime import datetime, timezone
                    doc.metadata = {"source": file_path, "modified": str(datetime.now(timezone.utc).date())}
                    documents.append(doc)

        # Split the documents into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, 
            chunk_overlap=80,
            length_function=len
        )
        docs = text_splitter.split_documents(documents)

        self.persist_to_vector_store(docs, store_name)
    

    def get_files_metaData(self, store_name: str) -> Dict[str, str]:
        books_dir = os.getenv("BOOK_DIR")
        if not books_dir:
            return {}
        books_dir = os.path.join(books_dir, store_name)
        
        # Get all PDF and JSON files in directory with their modification times
        current_files_metaData = {}
        if os.path.exists(books_dir):
            for book_file in os.listdir(books_dir):
                if book_file.endswith(".pdf") or book_file.endswith(".json"):
                    file_path = os.path.join(books_dir, book_file)
                    mod_time = os.path.getmtime(file_path)
                    current_files_metaData[book_file] = str(mod_time)
        return current_files_metaData

    def get_vector_store_metadata(self, db: Any) -> Dict[str, str]:
        
        if db is None:
            return {}  # No existing vector store
        existing_sources_metaData = {}
        existing_docs = db.get()
            
        # Build map of existing sources (filenames) and their modification times
        if existing_docs['metadatas']:
            for metadata in existing_docs['metadatas']:
                source = metadata.get('source')
                if source:
                    stored_mod_time = metadata.get('modified', 0)
                    existing_sources_metaData[source] = stored_mod_time
        return existing_sources_metaData

    def delete_deprecated_files_from_vector_store(self, db, current_files_metaData: Dict[str, str], 
                                                    existing_sources_metaData: Dict[str, str]) -> List[str]:
        if db is None:
            # No existing vector store, so all files need to be processed
            return list(current_files_metaData.keys())

        # Get existing documents metadata from vector store
        existing_docs = db.get()

        # Identify files to process
        files_to_add = []
        files_to_update = []
        
        for file_name, mod_time in current_files_metaData.items():
            if file_name not in existing_sources_metaData:
                # New file
                files_to_add.append(file_name)
            elif mod_time > existing_sources_metaData[file_name]:
                # Modified file
                files_to_update.append(file_name)
        
        files_to_chunk_and_store = files_to_add + files_to_update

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

        return files_to_chunk_and_store

    def retrieve_relevant_documents(self, query: str, store_name: str) -> List[Document]:
        db = self.get_vector_store(store_name)
        retriever = db.as_retriever(
            search_type=self.search_type,
            search_kwargs=self.search_kwargs,
        )

        relevant_docs = retriever.invoke(query)

        return relevant_docs

    def generate_code(self, optimizedQuery: str, Content: any, store_name: str, review_notice: str = "", file_name: str = "output.png") -> str:
        
        # Construct output path
        book_dir = os.getenv("BOOK_DIR")
        files_output_dir = os.path.join(book_dir, store_name)

        instruction = f"""You are a senior Python engineer. Write clean and safe Python code.
                If possible, use existing python libraries to accomplish the task.
                Make sure the code is free of syntax errors and can be executed without issues.
                Avoid large code blocks, keep it concise and efficient. 
                
                Output diretory for saving files: {files_output_dir}
                Output file name: {file_name}, this should be the name of the file to save the result to. It might not exist yet.
                """

        prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system", instruction + 
                    """
                    Functionality to implement: {query}
                    Available data: {content}
                    review notice from professional code reviewer: {review_notice}
                """)
            ]
        )

        # Create the combined chain using LangChain Expression Language (LCEL)
        chain = prompt_template | self.model | StrOutputParser()

        response = chain.invoke({
            "query": optimizedQuery,
            "content": Content,
            "review_notice": review_notice
        })

        return response

    def review_code(self, code: str, userQuery: str, content: any) -> str:
        result = self.model.invoke([HumanMessage(content=f"""
        You are a code reviewer who is not too strict.

        Review the following Python code:
        ```python
        {code}
        ```
        The code is intended to address this user query:
        "{userQuery}"

        Available data: {content}

        Check for:
        - syntax errors
        - missing imports
        - undefined variables
        - harmful operations
        - logical errors

        Respond in this format ONLY:
        VERDICT: APPROVED or REJECTED
        REASON: <why>
        """)])
        review = result.content.strip()
        return review

    def code_execution(self, code: str) -> str:
        exec_scope = {}
        try:
            exec(code, exec_scope)
            return str(exec_scope)
        except Exception as e:
            return "Error during code execution: " + str(e)

########################### DOCUMENT CREATION FUNCTIONS  ##############################
    
    def create_word_document(self, title: str) -> any:
        """
        Create a new Word document with a header.
        
        Args:
            title: Document title for the header
            
        Returns:
            Document object
        """
        from docx import Document
        from docx.shared import Pt, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        
        doc = Document()
        
        # Add header section
        section = doc.sections[0]
        header = section.header
        header_para = header.paragraphs[0]
        header_para.text = title
        header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Format header
        header_run = header_para.runs[0]
        header_run.font.size = Pt(14)
        header_run.font.bold = True
        header_run.font.color.rgb = RGBColor(0, 0, 139)
        
        # Add title to document body
        title_para = doc.add_heading(title, level=0)
        title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Add spacing
        doc.add_paragraph()
        
        return doc
    
    def add_paragraph_to_document(self, doc: any, text: str, style: str = "Normal") -> any:
        """
        Add a paragraph to the Word document.
        
        Args:
            doc: Document object
            text: Paragraph text
            style: Paragraph style (e.g., 'Normal', 'Heading 1', 'Heading 2')
            
        Returns:
            Updated document object
        """
        if style.startswith("Heading"):
            level = int(style.split()[-1]) if len(style.split()) > 1 else 1
            para = doc.add_heading(text, level=level)
        else:
            para = doc.add_paragraph(text)
  
        return doc
    
    def add_image_to_document(self, doc: any, image_path: str, width_inches: float = 6.0, caption: str = "") -> any:
        """
        Add an image to the Word document.
        
        Args:
            doc: Document object
            image_path: Path to the image file
            width_inches: Width of the image in inches
            caption: Optional image caption
            
        Returns:
            Updated document object
        """
        from docx.shared import Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        
        if not os.path.exists(image_path):
            return doc
        
        # Add image
        doc.add_picture(image_path, width=Inches(width_inches))
        
        # Add caption if provided
        if caption:
            caption_para = doc.add_paragraph(caption)
            caption_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            caption_para.runs[0].italic = True
            caption_para.runs[0].font.size = Pt(10)
        
        # Add spacing
        doc.add_paragraph()
        
        return doc
    
    def save_word_document(self, doc: any, file_name: str) -> str:
        """
        Save the Word document to a file.
        
        Args:
            doc: Document object
            file_name: Name of the file to save (including .docx extension)
            
        Returns:
            The file path where the document was saved
        """

        files_output_path = os.getenv("FILES_OUTPUT_PATH")
        if not files_output_path:
            # Fallback to BOOK_DIR if FILES_OUTPUT_PATH not set
            files_output_path = os.getenv("BOOK_DIR", ".")
        
        full_path = os.path.join(files_output_path, file_name)
        doc.save(full_path)
        return full_path
    
    import subprocess

    def docx_to_pdf(input_path, output_path):
        subprocess.run([
            "soffice",
            "--headless",
            "--convert-to", "pdf",
            "--outdir", output_path,
            input_path
        ])


########################### END DOCUMENT FUNCTIONS  ##############################
from langChainHelper import LangChainHelper

from langchain_core.tools import Tool
from langchain.agents import initialize_agent, AgentType

from typing import Type, Any
import os
import subprocess

from langchain.agents import AgentExecutor, create_tool_calling_agent
from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool

from langchain.prompts import ChatPromptTemplate

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Create a shared instance
helper = LangChainHelper()

##############################  SCHEMAS  #####################################
class GetStoreNamesArgs(BaseModel):
    """Schema for GetStoreNames tool arguments."""
    pass  # No arguments needed

class LoadSplitPersistBooksArgs(BaseModel):
    store_name: str = Field(description="Name of the vector store which corresponce to the folder where the files to be load and splitted are found. The available store names are gotten with the GetStoreNames tool.")

class RelevantDocsArgs(BaseModel):
    user_query: str = Field(description="The original user query for which relevant documents are to be retrieved")
    store_name: str = Field(description="The name of the vector store to search in. The available store names are gotten with the GetStoreNames tool.")

class QueryOptimizationArgs(BaseModel):
    user_query: str = Field(description="The original user query that needs optimization")

class CodeGenerationArgs(BaseModel):
    optimizedQuery: str = Field(description="Optimized user query with details for code generation")
    content: Any = Field(description="Content related to the query")
    store_name: str = Field(default="", description="Name of the store/department folder where output files should be saved")
    review_notice: str = Field(default="", description="Review notice for the generated code")
    file_name: str = Field(default="output.png", description="Name of the output file to generate (e.g., 'chart.png', 'report.pdf')")
    
class CodeReviewArgs(BaseModel):
    code: str = Field(description="Generated Python code to be reviewed")
    user_query: str = Field(description="Original user query for context")
    content: Any = Field(description="Content related to the query, which may contain important information required for answering the users query")

class CodeExecutionArgs(BaseModel):
    code: str = Field(description="Python code to be executed")

class CreateWordDocArgs(BaseModel):
    title: str = Field(description="The document title")
    file_name: str = Field(description="Name of the .docx file to create, e.g. 'report.docx'")
    store_name: str = Field(default="", description="Name of the store/department folder where output files should be saved")

class AddParagraphArgs(BaseModel):
    file_name: str = Field(description="The .docx file name inside BOOK_DIR which with name file name derived from the title.")
    text: str = Field(description="Text to insert")
    store_name: str = Field(default="", description="Name of the store/department folder where output files should be saved")
    style: str = Field(default="Normal", description="Normal, Heading 1, Heading 2...")

class AddImageArgs(BaseModel):
    file_name: str = Field(description="The .docx file name inside BOOK_DIR")
    store_name: str = Field(default="", description="Name of the store/department folder where output files should be saved")
    image_path: str = Field(description="Local path to the image file")
    width_inches: float = Field(default=6.0, description="Width of the image in inches")
    caption: str = Field(default="", description="Optional caption under the image")

class DocxToPdfArgs(BaseModel):
    file_name: str = Field(description="The .docx file name to convert to PDF")
    store_name: str = Field(default="", description="Name of the store/department folder where output files should be saved")

#class CreateWordDocumentArgs(BaseModel):
#    title: str = Field(description="Title of the Word document to be created")
#
#class AddParagraphArgs(BaseModel):
#    doc: any = Field(description="The Word document object to which the paragraph will be added")
#    text: str = Field(description="The text content of the paragraph")
#    style: str = Field(description="The style of the paragraph, e.g., 'Normal', 'Heading 1', 'Heading 2'")
#
#class AddImageArgs(BaseModel):
#    doc: any = Field(description="The Word document object to which the image will be added")
#    image_path: str = Field(description="Path to the image file to be added")
#    width_inches: float = Field(description="Width of the image in inches")
#    caption: str = Field(description="Caption for the image")
#
#class DocToPDFArgs(BaseModel):
#    doc_path: str = Field(description="Path to the Word document (.docx) to be converted to PDF")
#    pdf_path: str = Field(description="Path where the resulting PDF should be saved")

#class KnowledgeBaseArgs(BaseModel):
#    query: str = Field(description="The user query to be answered")
#    context: str = Field(description="The context data to assist in answering the query. This can be extracted with RelevantDocsTool.")

##############################  TOOLS  #####################################
class GetStoreNamesTool(BaseTool):
    name: str = "GetStoreNames"
    description: str = "Returns a list of available vector store names as a comma-separated string. This list is then used by other agents or tools to select the appropriate vector store for their operations."
    args_schema: Type[BaseModel] = GetStoreNamesArgs

    def _run(self):
        """Use the tool."""
        store_names = helper.get_stores_in_db()
        return ", ".join(store_names)

class LoadDocumentsTool(BaseTool):
    name: str = "LoadDocuments"
    description: str = """Loads and splits PDF documents from a specified directory into a vector store. Input is the name of the vector store which corresponds to the folder where the files to be loaded and split are found.
                    The available store names are gotten with the GetStoreNames tool.
                    The store name is used to identify the correct directory and vector store for loading the documents.
                    The store name is deduced from the user query."""
    args_schema: Type[BaseModel] = LoadSplitPersistBooksArgs

    def _run(self, store_name: str):
        """Use the tool."""
        helper.load_split_persist_books(store_name)
        return f"Documents loaded and split into vector store: {store_name}"

class RelevantDocumentsTool(BaseTool):
    name: str = "RelevantDocuments"
    description: str = """Retrieves relevant documents based on the user query. Input is the original user query as a string, and the store name where the vector store is located.
                    The store names are gotten with the GetStoreNames tool. The relevant store is deduced from the user query.
                    The tool returns the relevant documents as a string."""
    args_schema: Type[BaseModel] = RelevantDocsArgs

    def _run(self, user_query: str, store_name: str):
        """Use the tool."""
        return helper.retrieve_relevant_documents(user_query, store_name)

#class KnowledgeBaseTool(BaseTool):
#    name = "KnowledgeBase"
#    description = "Answers user queries based on provided context data. Input is the user query as a string and the context data as a string."
#    args_schema: Type[BaseModel] = KnowledgeBaseArgs
#
#    def _run(self, query: str, context: str):
#        """Use the tool."""
#        return helper.knowledge_base(query, context)

class QueryOptimizationTool(BaseTool):
    name: str = "QueryOptimization"
    description: str = "Optimizes user queries for better code generation. Input is the original user query as a string and relevant query context from the vectore store retrieved with the RelevantDocuments tool."
    args_schema: Type[BaseModel] = QueryOptimizationArgs

    def _run(self, user_query: str):
        """Use the tool."""
        prompt = f"Optimize the following user query for code generation: {user_query}"
        result = helper.model.invoke(prompt)
        return result.content

class CodeGenerationTool(BaseTool):
    name: str = "CodeGeneration"
    description: str = f"""Generates Python code based on user queries from QueryOptimizationTool, provided context from RelevantDocsTool, and review notices if review notices are available. 
                    Input should be: query, content, store name ,optional review_notice, optional file_name.
                    If a plot, table, chat or any visualizytion is to be generated, save the output as an image file in the older with name same as store name found in {os.getenv("BOOKS_DIR")} directory directory.
                    """
    args_schema: Type[BaseModel] = CodeGenerationArgs
    def _run(self, optimizedQuery: str, content: Any, review_notice: str = "", store_name: str = "", file_name: str = "output.png"):
        """Use the tool."""
        return helper.generate_code(optimizedQuery, content,  store_name, review_notice, file_name)
    
class CodeReviewTool(BaseTool):
    name: str = "CodeReview"
    description: str = """Reviews generated Python code from CodeGeneration tool. This is always called before code execution. Input should be a string containing: code, user_query, and content from RelevantDocsToolseparated by '||'. 
                    It returns either 'Approved' or a string with issues found in the code."""
    args_schema: Type[BaseModel] = CodeReviewArgs
    def _run( self, code: str, user_query: str, content: Any):
        """Use the tool."""
        return helper.review_code(code, user_query, content)

class CodeExecutionTool(BaseTool):
    name: str = "CodeExecution"
    description: str = "Executes Python code generated by the CodeGeneration tool. Input should be the Python code as a string. Execution is done only if the review_code tool has approved the code."
    args_schema: Type[BaseModel] = CodeExecutionArgs

    def _run( self, code: str):
        """Use the tool."""
        return helper.code_execution(code)

class CreateWordDocumentTool(BaseTool):
    name: str = "create_word_document"
    description: str = (
        "Create a new Word (.docx) file. "
        "Input should be the document title, the file name derived from the title, the store name which is the subfolder name in which to save the generated file."
        f"The file will be saved in the {os.getenv('BOOK_DIR')} in the subfolder with name equal to the store_name"
    )
    args_schema: Type[BaseModel] = CreateWordDocArgs

    def _run(self, title: str, file_name: str, store_name: str) -> str:
        BOOK_DIR = os.getenv("BOOK_DIR")
        if not BOOK_DIR:
            raise ValueError("BOOK_DIR environment variable not set")
        file_path = os.path.join(BOOK_DIR, store_name, file_name)

        doc = Document()

        # Header
        section = doc.sections[0]
        header = section.header
        header_para = header.paragraphs[0]
        header_para.text = title
        header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        hdr = header_para.runs[0]
        hdr.font.size = Pt(14)
        hdr.font.bold = True
        hdr.font.color.rgb = RGBColor(0, 0, 139)

        # Title in body
        title_para = doc.add_heading(title, level=0)
        title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        doc.add_paragraph()
        doc.save(file_path)

        return file_path

class AddParagraphToDocumentTool(BaseTool):
    name: str = "add_paragraph_to_document"
    description: str = (
        "Adds a paragraph to the Word document with specified text and style."
        "Input: {file_name, text, store_name, style}"
    )
    args_schema: Type[BaseModel] = AddParagraphArgs

    def _run(self, file_name: str, text: str, store_name: str, style: str = "Normal") -> str:
        BOOK_DIR = os.getenv("BOOK_DIR")
        if not BOOK_DIR:
            raise ValueError("BOOK_DIR environment variable not set")
        file_path = os.path.join(BOOK_DIR, store_name, file_name)

        doc = Document(file_path)

        if style.startswith("Heading"):
            parts = style.split()
            level = int(parts[1]) if len(parts) > 1 else 1
            doc.add_heading(text, level=level)
        else:
            doc.add_paragraph(text)

        doc.save(file_path)
        return file_path

class AddImageToDocumentTool(BaseTool):
    name: str = "add_image_to_document"
    description: str = (f"Insert an image related to the document context into a Word document inside {os.getenv('BOOK_DIR')}"
                   "Input: {file_name, store_name, image_path, width_inches, caption}")
    args_schema: Type[BaseModel] = AddImageArgs

    def _run(
        self,
        file_name: str,
        store_name: str,
        image_path: str,
        width_inches: float = 6.0,
        caption: str = ""
    ) -> str:

        BOOK_DIR = os.getenv("BOOK_DIR")
        if not BOOK_DIR:
            raise ValueError("BOOK_DIR environment variable not set")
        file_path = os.path.join(BOOK_DIR, store_name, file_name)

        doc = Document(file_path)

        if os.path.exists(image_path):
            doc.add_picture(image_path, width=Inches(width_inches))

            if caption:
                cap = doc.add_paragraph(caption)
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = cap.runs[0]
                run.italic = True
                run.font.size = Pt(10)

        doc.save(file_path)
        return file_path

class ConvertDocxToPDFTool(BaseTool):
    name: str = "convert_docx_to_pdf"
    description: str = (f"Convert a DOCX inside the subfolder with same name as store_name found in {os.getenv('BOOK_DIR')} to PDF and save it in the same sub folder.")
    args_schema: Type[BaseModel] = DocxToPdfArgs

    def _run(self, file_name: str, store_name: str) -> str:
        BOOK_DIR = os.getenv("BOOK_DIR")
        if not BOOK_DIR:
            raise ValueError("BOOK_DIR environment variable not set")
        input_path = os.path.join(BOOK_DIR, store_name, file_name)
        output_dir = os.path.join(BOOK_DIR, store_name)

        subprocess.run([
            "soffice",
            "--headless",
            "--convert-to", "pdf",
            "--outdir", output_dir,
            input_path
        ], check=True)

        pdf_name = file_name.replace(".docx", ".pdf")
        pdf_path = os.path.join(BOOK_DIR, store_name, pdf_name)

        return pdf_path


#class CreateWordDocumentTool(BaseTool):
#    name = "CreateWordDocument"
#    description = "Creates a new Word document with the given title."
#    args_schema: Type[BaseModel] = CreateWordDocumentArgs
#
#    def _run(self, title: str):
#        """Use the tool."""
#        return helper.create_word_document(title)
#
#class AddParagraphTool(BaseTool):
#    name = "AddParagraph"
#    description = "Adds a paragraph to the Word document with specified text and style."
#    args_schema: Type[BaseModel] = AddParagraphArgs
#
#    def _run(self, doc: any, text: str, style: str):
#        """Use the tool."""
#        return helper.add_paragraph_to_document(doc, text, style)
#
#class AddImageTool(BaseTool):
#    name = "AddImage"
#    description = "Adds an image to the Word document with specified path, width, and caption."
#    args_schema: Type[BaseModel] = AddImageArgs
#
#    def _run(self, doc: any, image_path: str, width_inches: float, caption: str):
#        """Use the tool."""
#        return helper.add_image_to_document(doc, image_path, width_inches, caption)
#
#class DocToPDFTool(BaseTool):
#    name = "DocToPDF"
#    description = "Converts a Word document (.docx) to a PDF file."
#    args_schema: Type[BaseModel] = DocToPDFArgs
#
#    def _run(self, doc_path: str, pdf_path: str):
#        """Use the tool."""
#        return helper.docx_to_pdf(doc_path, pdf_path)

tools_code_generation_ = [
    GetStoreNamesTool(),
    RelevantDocumentsTool(),
    QueryOptimizationTool(),
    CodeGenerationTool(),
    CodeReviewTool(),
    CodeExecutionTool()
]

#tools_document_creation_ = [
#    CreateWordDocumentTool(),
#    AddParagraphToDocumentTool(),
 #   AddImageToDocumentTool(),
#    ConvertDocxToPDFTool()
#]

tool_load_sync_content_ = [
    GetStoreNamesTool(),
    LoadDocumentsTool()
]

code_generation_prompt = ChatPromptTemplate.from_messages([
    ("system", """ You are an AI agent that assists in generating, reviewing, and executing Python code based on user queries. 
    You have access to the following tools: GetStoreNamesTool, RelevantDocuments, QueryOptimization, CodeGeneration, CodeReview, and CodeExecution.
    When a user query is received, follow these steps: Retrive relevant context based on user query, Optimize the user query using the QueryOptimization tool. Generate Python code using the CodeGeneration tool with the optimized query and any provided relevant context. 
    Review the generated code using the CodeReview tool. If the code is approved, execute it using the CodeExecution tool. If not approved, parse the review feedback to the code generator for improvements, the process should be repeated until the code is approved.
    If execution fails, provide the error details back to the code generator for corrections and repeat the review and execution steps.

    Once all steps are successfully completed, return a summary of the actions taken and where to find the results. Do not include the code itself in the final response."""),

    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}")
])


document_creation_prompt = ChatPromptTemplate.from_messages([
    ("system", f""" You are an AI agent that assists in creating Word documents and converting them to PDF. 
    You have access to the following tools:GetStoreNamesTool, RelevantDocumentsTool,CreateWordDocument, AddParagraph, AddImage,DocToPDF, and code generation tool which is an agent for generating the code which will generate an illustration
    which can be added as image to the documentation. The RelevantDocumentsTool can be used to retrieve any necessary information needed to generate the document content.
    When a user query is received, follow these steps: Create a new Word document using the CreateWordDocument tool with the provided title. 
    Add paragraphs to the document using the AddParagraph tool with the specified text and style. 
    If images need to be included, use the code_generation_agent tool to generate the necessary visualizations, save them to the folder with name same same as store name found in {os.getenv("BOOKS_DIR")} directory, 
    and then add them to the document using the AddImage tool with the appropriate image path, width, and caption.
    Once all content has been added, convert the Word document to PDF using the DocToPDF tool with the specified document and PDF paths.

    Once all steps are successfully completed, return a summary of the actions taken and where to find the resulting PDF. Do not include the document content itself in the final response."""),

    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}")
])

load_sync_content_prompt = ChatPromptTemplate.from_messages([
    ("system", """ You are an AI agent that assists in loading and splitting documents and saving them into a vector store.
    You have access to the following tools:GetStoreNamesTool and LoadDocumentsTool.
    When a user query is received, follow these steps: Use the GetStoreNamesTool to retrieve the list of available vector store names.
    Determine the appropriate vector store name based on the user query.
    Use the LoadDocumentsTool to load; split documents from the corresponding directory and save into the selected vector store.
    
    Run this step each time you receive a user query to ensure the vector store is always up to date with the latest documents."""),

    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}")
])

main_prompt = ChatPromptTemplate.from_messages([
    ("system", """ You are a versatile AI agent that can handle user queries by either retrieving relevant context from a vector base,
    by generating and executing Python code to fulfill the user's request and or creating Word documents and converting them to PDF. 
    You have access to the following tools: RelevantDocumentsTool, CodeGenerationAgent, and DocumentCreationAgent.
    When a user query is received, first determine if the query can be answered directly using the relevant context and chat history.
    If it can, use the RelevantDocumentsTool to retrieve the necessary context consider the chat history and provide a comprehensive answer.
    If the query requires code generation or document creation, delegate the task to the appropriate sub-agent  (CodeGenerationAgent or DocumentCreationAgent) to handle the request.
    Ensure that the user receives a clear and concise response, along with any relevant information about where to find the results of code execution or document creation."""),

    ("placeholder", "{chat_history}"),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}")
])

########################################## AGENTS ##########################################
# Create sub-agents
code_generation_agent = create_tool_calling_agent(
    llm=helper.model,
    tools=tools_code_generation_,
    prompt=code_generation_prompt,
)

load_sync_content_agent = create_tool_calling_agent(
    llm=helper.model,
    tools=tool_load_sync_content_,
    prompt=load_sync_content_prompt,
)

# Create agent executors for sub-agents
code_executor = AgentExecutor(
    agent=code_generation_agent,
    tools=tools_code_generation_,
    verbose=True,
    handle_parsing_errors=True
)

load_sync_executor = AgentExecutor(
    agent=load_sync_content_agent,
    tools=tool_load_sync_content_,
    verbose=True,
    handle_parsing_errors=True
)

# Wrap executors as tools
code_agent_tool = Tool(
    name="CodeGenerationAgent",
    description="""Handles code generation, review, and execution tasks. Use this when the users request can be solved with Python code.
                   Input should be the user's request as a string.""",
    func=lambda query: code_executor.invoke({"input": query})["output"]
)

load_sync_tool = Tool(
    name="LoadSyncAgent",
    description="""Handles loading and syncing documents into vector stores. Use this to actualize the vector store before retrieval, so as to provide up-to-date context.
                   Input should be the user's request as a string.""",
    func=lambda query: load_sync_executor.invoke({"input": query})["output"]
)

document_creation_agent = create_tool_calling_agent(
    llm=helper.model,
    tools=tools_document_creation_,
    prompt=document_creation_prompt,
)

tools_document_creation_ = [
    CreateWordDocumentTool(),
    AddParagraphToDocumentTool(),
    AddImageToDocumentTool(),
    ConvertDocxToPDFTool(),
    code_agent_tool
]

document_executor = AgentExecutor(
    agent=document_creation_agent,
    tools=tools_document_creation_,
    verbose=True,
    handle_parsing_errors=True
)

document_agent_tool = Tool(
    name="DocumentCreationAgent",
    description="""Handles Word document creation and PDF conversion tasks. Use this when the user needs a document created.
                   Input should be the user's request as a string.""",
    func=lambda query: document_executor.invoke({"input": query})["output"]
)

# Create main agent with wrapped sub-agents
main_agent = create_tool_calling_agent(
    llm=helper.model,
    tools=[
        GetStoreNamesTool(),
        RelevantDocumentsTool(),
        load_sync_tool,
        code_agent_tool,
        document_agent_tool,
    ],
    prompt=main_prompt
)

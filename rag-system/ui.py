"""
Streamlit UI for RAG System
Provides a web interface for PDF processing and question answering
"""

import streamlit as st
import os
import tempfile
from pathlib import Path
import logging
from typing import List, Dict
import time

# Import our RAG components
from ingest import PDFIngestionPipeline
from chunking import ChunkingAndEmbeddingPipeline
from rag import RAGPipeline, RAGSystem

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="RAG PDF Question Answering System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2c3e50;
        margin-bottom: 1rem;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        color: #333;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
        color: #000;
    }
    .assistant-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
        color: #000;
    }
    .source-info {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.25rem;
        padding: 0.5rem;
        margin: 0.5rem 0;
        color: #495057;
    }
</style>
""", unsafe_allow_html=True)

class RAGUI:
    """Streamlit UI for RAG system"""
    
    def __init__(self):
        """Initialize the UI"""
        self.vector_db_path = "rag_database"
        
        # Initialize session state
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'database_loaded' not in st.session_state:
            st.session_state.database_loaded = False
        if 'processing_status' not in st.session_state:
            st.session_state.processing_status = "idle"
        if 'rag_pipeline' not in st.session_state:
            st.session_state.rag_pipeline = None
        if 'last_question' not in st.session_state:
            st.session_state.last_question = ""
    
    def main(self):
        """Main UI function"""
        # Header
        st.markdown('<h1 class="main-header">📚 RAG PDF Question Answering System</h1>', unsafe_allow_html=True)
        
        # Sidebar for configuration
        self.sidebar()
        
        # Main content area
        col1, col2 = st.columns([1, 2])
        
        with col1:
            self.upload_section()
        
        with col2:
            self.chat_section()
    
    def sidebar(self):
        """Sidebar configuration"""
        st.sidebar.title("⚙️ Configuration")
        
        # Model settings
        st.sidebar.subheader("Model Settings")
        
        embedding_model = st.sidebar.selectbox(
            "Embedding Model",
            ["all-MiniLM-L6-v2", "all-mpnet-base-v2", "multi-qa-MiniLM-L6-cos-v1"],
            index=0
        )
        
        llm_model = st.sidebar.selectbox(
            "LLM Model",
            ["microsoft/DialoGPT-medium", "microsoft/DialoGPT-large", "gpt2", "microsoft/DialoGPT-small"],
            index=0
        )
        
        # LLM Options
        llm_option = st.sidebar.selectbox(
            "LLM Option",
            ["Template Generation", "Local LLM", "OpenAI GPT-3.5"],
            index=0,
            help="Choose the best option for your needs"
        )
        
        use_local_llm = False
        use_openai = False
        
        if llm_option == "Local LLM":
            use_local_llm = True
            st.sidebar.info("💡 Local LLM provides better answers but requires more memory and time.")
        elif llm_option == "OpenAI GPT-3.5":
            use_openai = True
            st.sidebar.info("💡 OpenAI provides the best answers but requires API key and internet.")
        else:
            st.sidebar.info("💡 Template generation is fastest and most reliable.")
        
        # OpenAI API Key input
        if use_openai:
            openai_api_key = st.sidebar.text_input(
                "OpenAI API Key",
                type="password",
                help="Enter your OpenAI API key (or set OPENAI_API_KEY environment variable)"
            )
        else:
            openai_api_key = None
        
        # Chunking settings
        st.sidebar.subheader("Chunking Settings")
        chunk_size = st.sidebar.slider("Chunk Size", 500, 2000, 1000, 100)
        chunk_overlap = st.sidebar.slider("Chunk Overlap", 0, 500, 200, 50)
        
        # Search settings
        st.sidebar.subheader("Search Settings")
        top_k = st.sidebar.slider("Top K Results", 1, 10, 2, help="Lower values give more focused answers")
        
        # Store settings in session state
        st.session_state.embedding_model = embedding_model
        st.session_state.llm_model = llm_model
        st.session_state.use_local_llm = use_local_llm
        st.session_state.use_openai = use_openai
        st.session_state.openai_api_key = openai_api_key
        st.session_state.chunk_size = chunk_size
        st.session_state.chunk_overlap = chunk_overlap
        st.session_state.top_k = top_k
        
        # Database management
        st.sidebar.subheader("Database Management")
        
        if st.sidebar.button("Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()
        
        if st.sidebar.button("Reset Database"):
            self.reset_database()
    
    def upload_section(self):
        """PDF upload and processing section"""
        st.subheader("📄 PDF Upload & Processing")
        
        # File upload
        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload one or more PDF files to process"
        )
        
        if uploaded_files:
            st.write(f"📁 **{len(uploaded_files)} file(s) selected**")
            
            # Show file details
            for file in uploaded_files:
                st.write(f"• {file.name} ({file.size} bytes)")
            
            # Processing button
            if st.button("🚀 Process PDFs", type="primary"):
                self.process_uploaded_files(uploaded_files)
        
        # Load existing database
        st.subheader("💾 Load Existing Database")
        
        if os.path.exists(f"{self.vector_db_path}.faiss") and os.path.exists(f"{self.vector_db_path}.pkl"):
            st.success("✅ Existing database found!")
            
            if st.button("📂 Load Database"):
                self.load_existing_database()
        else:
            st.info("ℹ️ No existing database found. Upload PDFs to create one.")
    
    def process_uploaded_files(self, uploaded_files):
        """Process uploaded PDF files"""
        try:
            st.session_state.processing_status = "processing"
            
            # Create progress bar
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Save uploaded files temporarily
            temp_dir = tempfile.mkdtemp()
            pdf_paths = []
            
            status_text.text("Saving uploaded files...")
            for i, file in enumerate(uploaded_files):
                temp_path = os.path.join(temp_dir, file.name)
                with open(temp_path, "wb") as f:
                    f.write(file.getbuffer())
                pdf_paths.append(temp_path)
                progress_bar.progress((i + 1) / len(uploaded_files) * 0.3)
            
            # Initialize RAG pipeline
            status_text.text("Initializing RAG pipeline...")
            st.session_state.rag_pipeline = RAGPipeline(
                chunk_size=st.session_state.chunk_size,
                chunk_overlap=st.session_state.chunk_overlap,
                embedding_model=st.session_state.embedding_model,
                llm_model=st.session_state.llm_model,
                use_local_llm=st.session_state.use_local_llm,
                use_openai=st.session_state.use_openai,
                openai_api_key=st.session_state.openai_api_key
            )
            progress_bar.progress(0.4)
            
            # Process PDFs
            status_text.text("Processing PDFs...")
            st.session_state.rag_pipeline.process_pdfs(pdf_paths, self.vector_db_path)
            progress_bar.progress(1.0)
            
            # Update status
            st.session_state.database_loaded = True
            st.session_state.processing_status = "completed"
            
            # Success message
            st.success("✅ PDFs processed successfully!")
            st.info(f"📊 Database created with {len(st.session_state.rag_pipeline.rag_system.vector_db.chunks)} chunks")
            
            # Clean up
            import shutil
            shutil.rmtree(temp_dir)
            
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Error processing PDFs: {str(e)}")
            st.session_state.processing_status = "error"
            logger.error(f"Processing error: {e}")
    
    def load_existing_database(self):
        """Load existing vector database"""
        try:
            # Initialize RAG pipeline
            st.session_state.rag_pipeline = RAGPipeline(
                chunk_size=st.session_state.chunk_size,
                chunk_overlap=st.session_state.chunk_overlap,
                embedding_model=st.session_state.embedding_model,
                llm_model=st.session_state.llm_model,
                use_local_llm=st.session_state.use_local_llm,
                use_openai=st.session_state.use_openai,
                openai_api_key=st.session_state.openai_api_key
            )
            
            # Load database
            st.session_state.rag_pipeline.load_existing_database(self.vector_db_path)
            
            st.session_state.database_loaded = True
            st.success("✅ Database loaded successfully!")
            
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Error loading database: {str(e)}")
            logger.error(f"Database loading error: {e}")
    
    def reset_database(self):
        """Reset the vector database"""
        try:
            # Remove database files
            for ext in ['.faiss', '.pkl']:
                file_path = f"{self.vector_db_path}{ext}"
                if os.path.exists(file_path):
                    os.remove(file_path)
            
            # Reset session state
            st.session_state.database_loaded = False
            st.session_state.rag_pipeline = None
            
            st.success("✅ Database reset successfully!")
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Error resetting database: {str(e)}")
    

    
    def chat_section(self):
        """Chat interface section"""
        st.subheader("💬 Ask Questions")
        
        # Check if database is loaded
        if not st.session_state.database_loaded:
            st.warning("⚠️ Please upload and process PDFs or load an existing database first.")
            return
        
        # Chat input with Enter key support
        user_question = st.text_input(
            "Ask a question about your documents:",
            placeholder="e.g., What is the main topic of the textbook?",
            key="user_input"
        )
        
        # Ask button
        col1, col2 = st.columns([1, 4])
        with col1:
            ask_button = st.button("🔍 Ask", type="primary")
        
        with col2:
            if st.button("🗑️ Clear Chat"):
                st.session_state.chat_history = []
                st.rerun()
        
        # Process question (both button click and Enter key)
        if (ask_button or (user_question and user_question != st.session_state.get('last_question', ''))) and user_question:
            st.session_state.last_question = user_question
            self.process_question(user_question)
        
        # Display chat history
        self.display_chat_history()
    
    def process_question(self, question: str):
        """Process a user question"""
        try:
            # Add user message to chat history
            st.session_state.chat_history.append({
                'role': 'user',
                'content': question,
                'timestamp': time.time()
            })
            
            # Get answer from RAG system
            with st.spinner("🤔 Thinking..."):
                result = st.session_state.rag_pipeline.query(question, st.session_state.top_k)
            
            # Add assistant response to chat history
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': result['answer'],
                'sources': result['sources'],
                'timestamp': time.time()
            })
            
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Error processing question: {str(e)}")
            logger.error(f"Question processing error: {e}")
    
    def display_chat_history(self):
        """Display chat history"""
        if not st.session_state.chat_history:
            st.info("💡 Start a conversation by asking a question!")
            return
        
        st.subheader("📝 Chat History")
        
        for message in st.session_state.chat_history:
            if message['role'] == 'user':
                st.markdown(f"""
                <div class="chat-message user-message">
                    <strong>👤 You:</strong><br>
                    {message['content']}
                </div>
                """, unsafe_allow_html=True)
            
            elif message['role'] == 'assistant':
                st.markdown(f"""
                <div class="chat-message assistant-message">
                    <strong>🤖 Assistant:</strong><br>
                    {message['content']}
                </div>
                """, unsafe_allow_html=True)
                
                # Display sources if available
                if 'sources' in message and message['sources']:
                    with st.expander("📚 Sources"):
                        for source in message['sources']:
                            st.markdown(f"""
                            <div class="source-info">
                                <strong>📄 File:</strong> {source['file']}<br>
                                <strong>📖 Page:</strong> {source['page']}<br>
                                <strong>📝 Snippet:</strong> {source['text_snippet']}
                            </div>
                            """, unsafe_allow_html=True)

def main():
    """Main function to run the Streamlit app"""
    ui = RAGUI()
    ui.main()

if __name__ == "__main__":
    main() 
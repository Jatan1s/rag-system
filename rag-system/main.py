"""
Main Script for RAG System
Demonstrates the complete workflow from PDF processing to question answering
"""

import os
import sys
from pathlib import Path
import logging
from typing import List, Dict

# Import our RAG components
from ingest import PDFIngestionPipeline
from chunking import ChunkingAndEmbeddingPipeline
from rag import RAGPipeline

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_directories():
    """Create necessary directories"""
    directories = ['data', 'models', 'output']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    logger.info("Directories created successfully")

def process_pdfs(pdf_paths: List[str], output_dir: str = "output") -> RAGPipeline:
    """
    Process PDFs and create RAG system
    
    Args:
        pdf_paths: List of paths to PDF files
        output_dir: Directory to save processed data
        
    Returns:
        Initialized RAG pipeline
    """
    logger.info(f"Processing {len(pdf_paths)} PDF files")
    
    # Initialize RAG pipeline
    pipeline = RAGPipeline(
        chunk_size=1000,
        chunk_overlap=200,
        embedding_model="all-MiniLM-L6-v2",
        llm_model="microsoft/DialoGPT-medium",
        use_local_llm=True
    )
    
    # Process PDFs
    database_path = os.path.join(output_dir, "rag_database")
    rag_system = pipeline.process_pdfs(pdf_paths, database_path)
    
    logger.info("PDF processing completed successfully")
    return pipeline

def interactive_qa(pipeline: RAGPipeline):
    """
    Interactive question-answering session
    
    Args:
        pipeline: Initialized RAG pipeline
    """
    print("\n" + "="*60)
    print("🤖 RAG System - Interactive Question Answering")
    print("="*60)
    print("Type 'quit' to exit, 'help' for commands")
    print("-"*60)
    
    while True:
        try:
            # Get user input
            question = input("\n❓ Your question: ").strip()
            
            if question.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            if question.lower() == 'help':
                print_help()
                continue
            
            if not question:
                continue
            
            # Process question
            print("🤔 Thinking...")
            result = pipeline.query(question, top_k=5)
            
            # Display answer
            print("\n💡 Answer:")
            print("-" * 40)
            print(result['answer'])
            
            # Display sources
            if result['sources']:
                print("\n📚 Sources:")
                print("-" * 40)
                for i, source in enumerate(result['sources'], 1):
                    print(f"{i}. File: {source['file']}")
                    print(f"   Page: {source['page']}")
                    print(f"   Snippet: {source['text_snippet'][:100]}...")
                    print()
            
            print("-" * 60)
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            print(f"❌ Error: {e}")

def print_help():
    """Print help information"""
    print("\n📖 Available Commands:")
    print("  help    - Show this help message")
    print("  quit    - Exit the program")
    print("  exit    - Exit the program")
    print("  q       - Exit the program")
    print("\n💡 Tips:")
    print("  - Ask specific questions for better answers")
    print("  - Questions about content, topics, or details work well")
    print("  - The system will provide source citations")

def demo_questions() -> List[str]:
    """Return a list of demo questions"""
    return [
        "What is the main topic of this document?",
        "What are the key concepts discussed?",
        "Can you summarize the main points?",
        "What examples are provided in the text?",
        "What are the important definitions mentioned?"
    ]

def run_demo(pipeline: RAGPipeline):
    """
    Run a demonstration with predefined questions
    
    Args:
        pipeline: Initialized RAG pipeline
    """
    print("\n" + "="*60)
    print("🎯 RAG System - Demo Mode")
    print("="*60)
    
    demo_questions_list = demo_questions()
    
    for i, question in enumerate(demo_questions_list, 1):
        print(f"\n{i}. Question: {question}")
        print("-" * 60)
        
        try:
            result = pipeline.query(question, top_k=3)
            
            print("Answer:")
            print(result['answer'])
            
            if result['sources']:
                print(f"\nSources: {len(result['sources'])} found")
                for source in result['sources']:
                    print(f"  - {source['file']} (page {source['page']})")
            
        except Exception as e:
            print(f"Error: {e}")
        
        print("-" * 60)
    
    print("\n✅ Demo completed!")

def main():
    """Main function"""
    print("🚀 RAG System - PDF Question Answering")
    print("="*50)
    
    # Setup
    setup_directories()
    
    # Check for PDF files
    pdf_files = []
    
    # Look for PDF files in current directory
    for file in Path(".").glob("*.pdf"):
        pdf_files.append(str(file))
    
    if not pdf_files:
        print("❌ No PDF files found in current directory")
        print("Please place PDF files in the current directory or specify paths")
        return
    
    print(f"📄 Found {len(pdf_files)} PDF file(s):")
    for file in pdf_files:
        print(f"  - {file}")
    
    # Ask user what to do
    print("\n" + "="*50)
    print("Choose an option:")
    print("1. Interactive Q&A session")
    print("2. Run demo with predefined questions")
    print("3. Launch Streamlit UI")
    print("4. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            # Interactive mode
            pipeline = process_pdfs(pdf_files)
            interactive_qa(pipeline)
            break
            
        elif choice == "2":
            # Demo mode
            pipeline = process_pdfs(pdf_files)
            run_demo(pipeline)
            break
            
        elif choice == "3":
            # Launch Streamlit UI
            print("🌐 Launching Streamlit UI...")
            print("The web interface will open in your browser")
            print("You can upload PDFs and ask questions through the web interface")
            os.system("streamlit run ui.py")
            break
            
        elif choice == "4":
            print("👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice. Please enter 1, 2, 3, or 4.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
 
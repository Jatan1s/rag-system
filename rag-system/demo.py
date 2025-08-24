"""
Demo Script for RAG System
Showcases the system capabilities with sample documents and questions
"""

import os
import tempfile
from pathlib import Path
import logging

# Import our RAG components
from ingest import PDFIngestionPipeline
from chunking import ChunkingAndEmbeddingPipeline
from rag import RAGPipeline

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_sample_documents():
    """Create sample documents for demonstration"""
    print("📝 Creating sample documents...")
    
    # Sample document 1: Machine Learning
    ml_content = """
    Machine Learning Fundamentals
    
    Machine learning is a subset of artificial intelligence that enables computers to learn and make decisions without being explicitly programmed. 
    It involves algorithms that can identify patterns in data and use those patterns to make predictions or decisions.
    
    There are three main types of machine learning:
    1. Supervised Learning: The algorithm learns from labeled training data
    2. Unsupervised Learning: The algorithm finds patterns in unlabeled data
    3. Reinforcement Learning: The algorithm learns through trial and error
    
    Common applications include:
    - Image recognition and computer vision
    - Natural language processing
    - Recommendation systems
    - Fraud detection
    - Autonomous vehicles
    
    Key algorithms include:
    - Linear Regression
    - Decision Trees
    - Random Forests
    - Support Vector Machines
    - Neural Networks
    """
    
    # Sample document 2: Data Science
    ds_content = """
    Data Science Overview
    
    Data science is an interdisciplinary field that uses scientific methods, processes, algorithms, and systems to extract knowledge and insights from structured and unstructured data.
    
    The data science process typically involves:
    1. Data Collection: Gathering relevant data from various sources
    2. Data Cleaning: Removing errors and inconsistencies
    3. Data Exploration: Understanding patterns and relationships
    4. Feature Engineering: Creating new features from existing data
    5. Model Building: Developing predictive or descriptive models
    6. Model Evaluation: Assessing model performance
    7. Deployment: Implementing models in production
    
    Essential skills for data scientists include:
    - Programming (Python, R, SQL)
    - Statistics and mathematics
    - Machine learning
    - Data visualization
    - Domain expertise
    
    Popular tools and technologies:
    - Python libraries: pandas, numpy, scikit-learn
    - Visualization: matplotlib, seaborn, plotly
    - Big data: Hadoop, Spark, Kafka
    - Cloud platforms: AWS, Azure, Google Cloud
    """
    
    # Create temporary files
    temp_dir = tempfile.mkdtemp()
    
    # Write sample documents
    ml_file = os.path.join(temp_dir, "machine_learning.txt")
    ds_file = os.path.join(temp_dir, "data_science.txt")
    
    with open(ml_file, 'w', encoding='utf-8') as f:
        f.write(ml_content)
    
    with open(ds_file, 'w', encoding='utf-8') as f:
        f.write(ds_content)
    
    print(f"✅ Created sample documents in {temp_dir}")
    return temp_dir, [ml_file, ds_file]

def convert_to_pdf_simulation(text_content, filename):
    """Simulate PDF creation (in real scenario, you'd use a PDF library)"""
    # This is a simulation - in practice, you'd use reportlab or similar
    return {
        'text': text_content,
        'pages': [{'page_number': 1, 'text': text_content, 'bbox': None}],
        'metadata': {'method': 'simulation'},
        'source_file': filename,
        'file_size': len(text_content)
    }

def run_demo():
    """Run the complete RAG system demo"""
    print("🚀 RAG System Demo")
    print("=" * 60)
    
    try:
        # Create sample documents
        temp_dir, doc_files = create_sample_documents()
        
        # Simulate PDF processing
        print("\n📄 Processing documents...")
        
        documents = []
        for doc_file in doc_files:
            with open(doc_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Simulate PDF extraction
            doc_data = convert_to_pdf_simulation(content, doc_file)
            documents.append(doc_data)
        
        print(f"✅ Processed {len(documents)} documents")
        
        # Initialize RAG pipeline
        print("\n🔧 Initializing RAG pipeline...")
        pipeline = RAGPipeline(
            chunk_size=800,
            chunk_overlap=150,
            embedding_model="all-MiniLM-L6-v2",
            llm_model="microsoft/DialoGPT-medium",
            use_local_llm=False  # Use template generation for demo
        )
        
        # Process documents through chunking and embedding
        print("📊 Creating embeddings and vector database...")
        vector_db = pipeline.chunking_pipeline.process_documents(documents)
        
        # Initialize RAG system
        from rag import RAGSystem
        pipeline.rag_system = RAGSystem(
            vector_db,
            pipeline.chunking_pipeline.embedding_generator.model_name,
            pipeline.llm_model,
            pipeline.use_local_llm
        )
        
        print(f"✅ Created vector database with {len(vector_db.chunks)} chunks")
        
        # Demo questions
        demo_questions = [
            "What is machine learning?",
            "What are the three types of machine learning?",
            "What is data science?",
            "What skills are needed for data science?",
            "What tools are used in data science?",
            "How does the data science process work?",
            "What are some applications of machine learning?",
            "What programming languages are used in data science?"
        ]
        
        # Run demo questions
        print("\n" + "=" * 60)
        print("🎯 Demo Questions and Answers")
        print("=" * 60)
        
        for i, question in enumerate(demo_questions, 1):
            print(f"\n{i}. Question: {question}")
            print("-" * 50)
            
            try:
                result = pipeline.query(question, top_k=3)
                
                print("Answer:")
                print(result['answer'])
                
                if result['sources']:
                    print(f"\nSources ({len(result['sources'])} found):")
                    for j, source in enumerate(result['sources'], 1):
                        print(f"  {j}. {source['file']} (page {source['page']})")
                        print(f"     Snippet: {source['text_snippet'][:100]}...")
                
            except Exception as e:
                print(f"Error: {e}")
            
            print("-" * 50)
        
        # Interactive mode
        print("\n" + "=" * 60)
        print("💬 Interactive Mode")
        print("=" * 60)
        print("Ask your own questions! (type 'quit' to exit)")
        print("-" * 60)
        
        while True:
            try:
                user_question = input("\n❓ Your question: ").strip()
                
                if user_question.lower() in ['quit', 'exit', 'q']:
                    break
                
                if not user_question:
                    continue
                
                print("🤔 Thinking...")
                result = pipeline.query(user_question, top_k=3)
                
                print("\n💡 Answer:")
                print(result['answer'])
                
                if result['sources']:
                    print(f"\n📚 Sources ({len(result['sources'])} found):")
                    for i, source in enumerate(result['sources'], 1):
                        print(f"  {i}. {source['file']} (page {source['page']})")
                
                print("-" * 60)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        # Cleanup
        import shutil
        shutil.rmtree(temp_dir)
        
        print("\n✅ Demo completed successfully!")
        print("🎉 The RAG system is working correctly!")
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        print(f"❌ Demo failed: {e}")

def main():
    """Main demo function"""
    print("Welcome to the RAG System Demo!")
    print("This demo will showcase the system's capabilities with sample documents.")
    
    try:
        run_demo()
    except KeyboardInterrupt:
        print("\n👋 Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo crashed: {e}")

if __name__ == "__main__":
    main() 
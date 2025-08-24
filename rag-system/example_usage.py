"""
Simple Example: How to Use the RAG System
"""

from rag import RAGPipeline

def main():
    print("🚀 RAG System - Simple Example")
    print("=" * 50)
    
    # 1. Initialize the RAG pipeline
    print("1. Initializing RAG pipeline...")
    pipeline = RAGPipeline(
        chunk_size=1000,
        chunk_overlap=200,
        embedding_model="all-MiniLM-L6-v2",
        llm_model="microsoft/DialoGPT-medium",
        use_local_llm=False  # Use template generation for faster results
    )
    
    # 2. Process your PDF files
    print("2. Processing PDF files...")
    pdf_files = ["English_Textbook.pdf"]  # Add your PDF files here
    
    try:
        # Process the PDFs
        pipeline.process_pdfs(pdf_files, "my_database")
        print("✅ PDFs processed successfully!")
        
        # 3. Ask questions
        print("\n3. Asking questions...")
        questions = [
            "What is the main topic of this textbook?",
            "What are the key concepts discussed?",
            "Can you summarize the content?"
        ]
        
        for question in questions:
            print(f"\n❓ Question: {question}")
            print("-" * 40)
            
            # Get answer
            result = pipeline.query(question, top_k=3)
            
            print(f"💡 Answer: {result['answer']}")
            
            if result['sources']:
                print(f"📚 Sources: {len(result['sources'])} found")
                for i, source in enumerate(result['sources'], 1):
                    print(f"   {i}. {source['file']} (page {source['page']})")
            
            print("-" * 40)
        
        # 4. Interactive mode
        print("\n4. Interactive mode - Ask your own questions!")
        print("Type 'quit' to exit")
        print("-" * 50)
        
        while True:
            user_question = input("\n❓ Your question: ").strip()
            
            if user_question.lower() in ['quit', 'exit', 'q']:
                break
            
            if not user_question:
                continue
            
            print("🤔 Thinking...")
            result = pipeline.query(user_question, top_k=3)
            
            print(f"\n💡 Answer: {result['answer']}")
            
            if result['sources']:
                print(f"\n📚 Sources ({len(result['sources'])} found):")
                for i, source in enumerate(result['sources'], 1):
                    print(f"   {i}. {source['file']} (page {source['page']})")
            
            print("-" * 50)
        
        print("👋 Goodbye!")
        
    except FileNotFoundError:
        print("❌ PDF file not found!")
        print("Please make sure 'English_Textbook.pdf' is in the current directory")
        print("Or change the pdf_files list to include your PDF files")
    
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 
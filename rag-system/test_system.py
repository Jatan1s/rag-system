"""
Test Script for RAG System
Verifies that all components work correctly
"""

import os
import sys
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_imports():
    """Test that all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        from ingest import PDFIngestionPipeline
        print("✅ PDFIngestionPipeline imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import PDFIngestionPipeline: {e}")
        return False
    
    try:
        from chunking import ChunkingAndEmbeddingPipeline, VectorDatabase
        print("✅ ChunkingAndEmbeddingPipeline imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import ChunkingAndEmbeddingPipeline: {e}")
        return False
    
    try:
        from rag import RAGPipeline, RAGSystem
        print("✅ RAGPipeline imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import RAGPipeline: {e}")
        return False
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import Streamlit: {e}")
        return False
    
    return True

def test_pdf_ingestion():
    """Test PDF ingestion functionality"""
    print("\n📄 Testing PDF ingestion...")
    
    try:
        from ingest import PDFIngestionPipeline
        
        # Check if we have a PDF file
        pdf_files = list(Path(".").glob("*.pdf"))
        if not pdf_files:
            print("⚠️ No PDF files found for testing")
            return True
        
        # Test with first PDF file
        pdf_file = str(pdf_files[0])
        print(f"Testing with: {pdf_file}")
        
        pipeline = PDFIngestionPipeline()
        result = pipeline.extract_text_from_pdf(pdf_file)
        
        if result['text']:
            print(f"✅ Successfully extracted {len(result['text'])} characters")
            print(f"✅ Found {len(result['pages'])} pages")
            print(f"✅ Extraction method: {result['metadata'].get('method', 'unknown')}")
            return True
        else:
            print("❌ No text extracted")
            return False
            
    except Exception as e:
        print(f"❌ PDF ingestion test failed: {e}")
        return False

def test_chunking():
    """Test text chunking functionality"""
    print("\n✂️ Testing text chunking...")
    
    try:
        from chunking import TextChunker
        
        # Sample text
        sample_text = """
        This is a sample document for testing the chunking functionality. 
        It contains multiple sentences that should be split into chunks. 
        The chunking algorithm should preserve sentence boundaries while 
        maintaining the specified chunk size. This helps ensure that 
        context is preserved when the text is later processed for 
        embeddings and retrieval.
        """
        
        chunker = TextChunker(chunk_size=100, chunk_overlap=20)
        chunks = chunker.split_text(sample_text, {'test': True})
        
        if chunks:
            print(f"✅ Successfully created {len(chunks)} chunks")
            for i, chunk in enumerate(chunks):
                print(f"   Chunk {i}: {len(chunk['text'])} characters")
            return True
        else:
            print("❌ No chunks created")
            return False
            
    except Exception as e:
        print(f"❌ Chunking test failed: {e}")
        return False

def test_embeddings():
    """Test embedding generation"""
    print("\n🧠 Testing embedding generation...")
    
    try:
        from chunking import EmbeddingGenerator
        
        generator = EmbeddingGenerator("all-MiniLM-L6-v2")
        
        # Test with sample texts
        sample_texts = [
            "This is a test sentence.",
            "Another test sentence for embedding generation.",
            "Testing the embedding functionality."
        ]
        
        embeddings = generator.generate_embeddings(sample_texts)
        
        if embeddings is not None and len(embeddings) == len(sample_texts):
            print(f"✅ Successfully generated {len(embeddings)} embeddings")
            print(f"✅ Embedding dimension: {embeddings.shape[1]}")
            return True
        else:
            print("❌ Embedding generation failed")
            return False
            
    except Exception as e:
        print(f"❌ Embedding test failed: {e}")
        return False

def test_vector_database():
    """Test vector database functionality"""
    print("\n🗄️ Testing vector database...")
    
    try:
        from chunking import VectorDatabase
        import numpy as np
        
        # Create sample embeddings
        dimension = 384
        num_vectors = 10
        embeddings = np.random.rand(num_vectors, dimension).astype('float32')
        
        # Create vector database
        vector_db = VectorDatabase(dimension)
        vector_db.create_index(embeddings)
        
        # Test search
        query_embedding = np.random.rand(dimension).astype('float32')
        distances, indices = vector_db.search(query_embedding, k=3)
        
        if len(distances) == 3 and len(indices) == 3:
            print(f"✅ Vector database created successfully")
            print(f"✅ Search returned {len(indices)} results")
            return True
        else:
            print("❌ Vector database search failed")
            return False
            
    except Exception as e:
        print(f"❌ Vector database test failed: {e}")
        return False

def test_rag_system():
    """Test RAG system functionality"""
    print("\n🤖 Testing RAG system...")
    
    try:
        from rag import RAGPipeline
        
        # Create a simple RAG pipeline
        pipeline = RAGPipeline(
            chunk_size=500,
            chunk_overlap=100,
            embedding_model="all-MiniLM-L6-v2",
            llm_model="microsoft/DialoGPT-medium",
            use_local_llm=False  # Skip LLM loading for quick test
        )
        
        print("✅ RAG pipeline created successfully")
        return True
        
    except Exception as e:
        print(f"❌ RAG system test failed: {e}")
        return False

def test_ui_components():
    """Test UI components"""
    print("\n🖥️ Testing UI components...")
    
    try:
        import streamlit as st
        print("✅ Streamlit is available")
        
        # Test basic Streamlit functionality
        if hasattr(st, 'write'):
            print("✅ Streamlit write function available")
            return True
        else:
            print("❌ Streamlit functions not available")
            return False
            
    except Exception as e:
        print(f"❌ UI test failed: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("🚀 Starting RAG System Tests")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("PDF Ingestion", test_pdf_ingestion),
        ("Text Chunking", test_chunking),
        ("Embedding Generation", test_embeddings),
        ("Vector Database", test_vector_database),
        ("RAG System", test_rag_system),
        ("UI Components", test_ui_components)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:20} {status}")
        if result:
            passed += 1
    
    print("-" * 50)
    print(f"Total: {total}, Passed: {passed}, Failed: {total - passed}")
    
    if passed == total:
        print("🎉 All tests passed! The RAG system is ready to use.")
        return True
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        return False

def main():
    """Main test function"""
    try:
        success = run_all_tests()
        
        if success:
            print("\n🚀 Ready to run the RAG system!")
            print("Try: python main.py")
            print("Or: streamlit run ui.py")
        else:
            print("\n🔧 Please fix the failing tests before using the system.")
            
    except KeyboardInterrupt:
        print("\n👋 Tests interrupted by user")
    except Exception as e:
        print(f"\n❌ Test suite crashed: {e}")

if __name__ == "__main__":
    main() 
"""
Text Chunking and Embedding Pipeline for RAG System
Handles text splitting, embedding generation, and vector storage
"""

import re
import json
import pickle
from typing import List, Dict, Tuple, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import logging
from pathlib import Path
from tqdm import tqdm

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TextChunker:
    """Handles text chunking with various strategies"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize the text chunker
        
        Args:
            chunk_size: Maximum number of characters per chunk
            chunk_overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def split_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        Split text into chunks with metadata
        
        Args:
            text: Text to split
            metadata: Additional metadata to include with each chunk
            
        Returns:
            List of chunk dictionaries
        """
        if not text or not text.strip():
            return []
        
        # Clean and normalize text
        text = self._clean_text(text)
        
        # Split by sentences first, then by size
        sentences = self._split_into_sentences(text)
        chunks = []
        
        current_chunk = ""
        chunk_start = 0
        
        for i, sentence in enumerate(sentences):
            # If adding this sentence would exceed chunk size
            if len(current_chunk) + len(sentence) > self.chunk_size and current_chunk:
                # Save current chunk
                chunk_data = {
                    'text': current_chunk.strip(),
                    'chunk_id': len(chunks),
                    'start_char': chunk_start,
                    'end_char': chunk_start + len(current_chunk),
                    'metadata': metadata or {}
                }
                chunks.append(chunk_data)
                
                # Start new chunk with overlap
                overlap_text = current_chunk[-self.chunk_overlap:] if self.chunk_overlap > 0 else ""
                current_chunk = overlap_text + sentence
                chunk_start = chunk_start + len(current_chunk) - len(overlap_text) - len(sentence)
            else:
                current_chunk += sentence
            
            # Add space between sentences
            if i < len(sentences) - 1:
                current_chunk += " "
        
        # Add the last chunk
        if current_chunk.strip():
            chunk_data = {
                'text': current_chunk.strip(),
                'chunk_id': len(chunks),
                'start_char': chunk_start,
                'end_char': chunk_start + len(current_chunk),
                'metadata': metadata or {}
            }
            chunks.append(chunk_data)
        
        logger.info(f"Split text into {len(chunks)} chunks")
        return chunks
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}]', '', text)
        return text.strip()
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences using regex"""
        # Split by sentence endings followed by space and capital letter
        sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
        return [s.strip() for s in sentences if s.strip()]

class EmbeddingGenerator:
    """Handles embedding generation using sentence transformers"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the embedding generator
        
        Args:
            model_name: Name of the sentence transformer model to use
        """
        self.model_name = model_name
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the sentence transformer model"""
        try:
            logger.info(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            logger.info("Model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for a list of texts
        
        Args:
            texts: List of text strings
            
        Returns:
            Numpy array of embeddings
        """
        if not self.model:
            raise RuntimeError("Model not loaded")
        
        logger.info(f"Generating embeddings for {len(texts)} texts")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings
    
    def generate_single_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for a single text"""
        return self.generate_embeddings([text])[0]

class VectorDatabase:
    """Handles vector storage and retrieval using FAISS"""
    
    def __init__(self, dimension: int = 384):
        """
        Initialize the vector database
        
        Args:
            dimension: Dimension of the embeddings
        """
        self.dimension = dimension
        self.index = None
        self.chunks = []
        self.metadata = []
    
    def create_index(self, embeddings: np.ndarray):
        """
        Create FAISS index from embeddings
        
        Args:
            embeddings: Numpy array of embeddings
        """
        logger.info(f"Creating FAISS index for {len(embeddings)} vectors")
        
        # Create a simple L2 distance index
        self.index = faiss.IndexFlatL2(self.dimension)
        self.index.add(embeddings.astype('float32'))
        
        logger.info(f"Index created with {self.index.ntotal} vectors")
    
    def add_chunks(self, chunks: List[Dict]):
        """Add chunk metadata"""
        self.chunks.extend(chunks)
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> Tuple[np.ndarray, np.ndarray]:
        """
        Search for similar vectors
        
        Args:
            query_embedding: Query embedding
            k: Number of results to return
            
        Returns:
            Tuple of (distances, indices)
        """
        if not self.index:
            raise RuntimeError("Index not created")
        
        # Reshape query embedding for FAISS
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        
        # Search
        distances, indices = self.index.search(query_embedding, k)
        return distances[0], indices[0]
    
    def get_chunk_by_index(self, index: int) -> Dict:
        """Get chunk data by index"""
        if 0 <= index < len(self.chunks):
            return self.chunks[index]
        return None
    
    def save(self, filepath: str):
        """Save the vector database to disk"""
        filepath = Path(filepath)
        
        # Save FAISS index
        faiss.write_index(self.index, str(filepath.with_suffix('.faiss')))
        
        # Save chunks and metadata
        data = {
            'chunks': self.chunks,
            'metadata': self.metadata,
            'dimension': self.dimension
        }
        
        with open(filepath.with_suffix('.pkl'), 'wb') as f:
            pickle.dump(data, f)
        
        logger.info(f"Vector database saved to {filepath}")
    
    def load(self, filepath: str):
        """Load the vector database from disk"""
        filepath = Path(filepath)
        
        # Load FAISS index
        self.index = faiss.read_index(str(filepath.with_suffix('.faiss')))
        
        # Load chunks and metadata
        with open(filepath.with_suffix('.pkl'), 'rb') as f:
            data = pickle.load(f)
        
        self.chunks = data['chunks']
        self.metadata = data.get('metadata', [])
        self.dimension = data['dimension']
        
        logger.info(f"Vector database loaded from {filepath}")

class ChunkingAndEmbeddingPipeline:
    """Complete pipeline for chunking and embedding"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200, 
                 model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the pipeline
        
        Args:
            chunk_size: Maximum chunk size in characters
            chunk_overlap: Overlap between chunks
            model_name: Sentence transformer model name
        """
        self.chunker = TextChunker(chunk_size, chunk_overlap)
        self.embedding_generator = EmbeddingGenerator(model_name)
        self.vector_db = None
    
    def process_documents(self, documents: List[Dict]) -> VectorDatabase:
        """
        Process a list of documents through the complete pipeline
        
        Args:
            documents: List of document dictionaries with 'text' and 'metadata' keys
            
        Returns:
            VectorDatabase instance
        """
        all_chunks = []
        all_texts = []
        
        logger.info(f"Processing {len(documents)} documents")
        
        for doc in tqdm(documents, desc="Processing documents"):
            # Extract text and metadata
            text = doc.get('text', '')
            metadata = doc.get('metadata', {})
            
            # Add document-level metadata
            metadata.update({
                'source_file': doc.get('source_file', ''),
                'file_size': doc.get('file_size', 0)
            })
            
            # Split into chunks
            chunks = self.chunker.split_text(text, metadata)
            all_chunks.extend(chunks)
            
            # Collect texts for embedding
            all_texts.extend([chunk['text'] for chunk in chunks])
        
        logger.info(f"Created {len(all_chunks)} chunks")
        
        # Generate embeddings
        embeddings = self.embedding_generator.generate_embeddings(all_texts)
        
        # Create vector database
        self.vector_db = VectorDatabase(embeddings.shape[1])
        self.vector_db.create_index(embeddings)
        self.vector_db.add_chunks(all_chunks)
        
        logger.info("Pipeline completed successfully")
        return self.vector_db
    
    def save_database(self, filepath: str):
        """Save the vector database"""
        if self.vector_db:
            self.vector_db.save(filepath)
    
    def load_database(self, filepath: str):
        """Load the vector database"""
        self.vector_db = VectorDatabase()
        self.vector_db.load(filepath)

# Example usage
if __name__ == "__main__":
    # Example documents
    sample_docs = [
        {
            'text': 'This is a sample document about machine learning. It contains information about various algorithms and techniques used in the field.',
            'metadata': {'title': 'ML Document 1'},
            'source_file': 'sample1.pdf',
            'file_size': 1024
        },
        {
            'text': 'Another document about natural language processing. This covers topics like transformers, BERT, and GPT models.',
            'metadata': {'title': 'NLP Document 1'},
            'source_file': 'sample2.pdf',
            'file_size': 2048
        }
    ]
    
    # Initialize pipeline
    pipeline = ChunkingAndEmbeddingPipeline()
    
    # Process documents
    vector_db = pipeline.process_documents(sample_docs)
    
    # Save database
    pipeline.save_database('vector_database')
    
    print(f"Created vector database with {len(vector_db.chunks)} chunks") 
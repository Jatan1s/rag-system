"""
Retrieval-Augmented Generation (RAG) System
Combines vector retrieval with LLM generation for question answering
"""

import os
import json
from typing import List, Dict, Tuple, Optional
import logging
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
from sentence_transformers import SentenceTransformer
from chunking import VectorDatabase

# OpenAI integration
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMGenerator:
    """Handles LLM-based answer generation"""
    
    def __init__(self, model_name: str = "microsoft/DialoGPT-medium", 
                 use_local: bool = True, max_length: int = 512,
                 use_openai: bool = False, openai_api_key: str = None):
        """
        Initialize the LLM generator
        
        Args:
            model_name: Name of the model to use
            use_local: Whether to use local model or API
            max_length: Maximum length of generated response
            use_openai: Whether to use OpenAI API
            openai_api_key: OpenAI API key
        """
        self.model_name = model_name
        self.use_local = use_local
        self.use_openai = use_openai
        self.openai_api_key = openai_api_key
        self.max_length = max_length
        self.tokenizer = None
        self.model = None
        self.generator = None
        
        if use_openai and OPENAI_AVAILABLE:
            self._setup_openai()
        elif use_local:
            self._load_local_model()
    
    def _load_local_model(self):
        """Load a local LLM model"""
        try:
            logger.info(f"Loading local model: {self.model_name}")
            
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None
            )
            
            # Create text generation pipeline
            self.generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if torch.cuda.is_available() else -1
            )
            
            logger.info("Local model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load local model: {e}")
            logger.info("Falling back to simple template-based generation")
            self.generator = None
    
    def _setup_openai(self):
        """Setup OpenAI client"""
        try:
            if not self.openai_api_key:
                # Try to get from environment variable
                self.openai_api_key = os.getenv('OPENAI_API_KEY')
            
            if self.openai_api_key:
                openai.api_key = self.openai_api_key
                logger.info("OpenAI client setup successfully")
            else:
                logger.warning("OpenAI API key not found. Please set OPENAI_API_KEY environment variable.")
                self.use_openai = False
        except Exception as e:
            logger.error(f"Failed to setup OpenAI: {e}")
            self.use_openai = False
    
    def generate_answer(self, question: str, context_chunks: List[Dict]) -> str:
        """
        Generate an answer based on question and retrieved context
        
        Args:
            question: User's question
            context_chunks: List of retrieved context chunks
            
        Returns:
            Generated answer with citations
        """
        if not context_chunks:
            return "I don't have enough information to answer this question."
        
        # Prepare context
        context_text = self._prepare_context(context_chunks)
        
        if self.use_openai and OPENAI_AVAILABLE:
            return self._generate_with_openai(question, context_text)
        elif self.generator:
            return self._generate_with_llm(question, context_text, context_chunks)
        else:
            return self._generate_with_template(question, context_chunks)
    
    def _prepare_context(self, chunks: List[Dict]) -> str:
        """Prepare context from retrieved chunks - focus on most relevant parts"""
        if not chunks:
            return ""
        
        # Use only the top 2 most relevant chunks to avoid information overload
        context_parts = []
        
        for i, chunk in enumerate(chunks[:2]):
            source = chunk.get('metadata', {}).get('source_file', 'Unknown')
            page = chunk.get('metadata', {}).get('page_number', 'Unknown')
            
            # Clean up source filename
            if source != 'Unknown':
                source = source.split('\\')[-1].split('/')[-1]
            
            # Limit chunk text to avoid too much context
            chunk_text = chunk['text'].strip()
            if len(chunk_text) > 300:
                sentences = chunk_text.split('.')
                if len(sentences) > 2:
                    chunk_text = '. '.join(sentences[:2]) + '.'
                else:
                    chunk_text = chunk_text[:300] + "..."
            
            context_parts.append(f"[Source: {source}, Page: {page}]\n{chunk_text}\n")
        
        return "\n".join(context_parts)
    
    def _generate_with_llm(self, question: str, context: str, chunks: List[Dict] = None) -> str:
        """Generate answer using local LLM"""
        try:
            # Create prompt
            prompt = f"""Based on the following context, provide a concise and accurate answer to the question. Focus only on the most relevant information.

Context:
{context}

Question: {question}

Answer (be concise and specific):"""
            
            # Generate response
            response = self.generator(
                prompt,
                max_length=len(self.tokenizer.encode(prompt)) + self.max_length,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            # Extract generated text
            generated_text = response[0]['generated_text']
            answer = generated_text[len(prompt):].strip()
            
            return answer if answer else "I couldn't generate a specific answer based on the available context."
            
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            # Use template generation with the original chunks
            if chunks:
                return self._generate_with_template(question, chunks)
            else:
                return "I couldn't generate a specific answer based on the available context."
    
    def _generate_with_template(self, question: str, chunks: List[Dict]) -> str:
        """Generate answer using template-based approach"""
        if not chunks:
            return "I don't have enough information to answer this question."
        
        # Extract the most relevant information based on the question
        question_lower = question.lower()
        most_relevant_chunk = chunks[0]  # Use only the most relevant chunk
        
        # Get source info
        source = most_relevant_chunk.get('metadata', {}).get('source_file', 'Unknown')
        page = most_relevant_chunk.get('metadata', {}).get('page_number', 'Unknown')
        
        # Clean up source filename
        if source != 'Unknown':
            source = source.split('\\')[-1].split('/')[-1]
        
        # Extract the most relevant sentence or phrase
        chunk_text = most_relevant_chunk['text'].strip()
        sentences = chunk_text.split('.')
        
        # Find the most relevant sentence
        relevant_sentence = ""
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 10:  # Avoid very short sentences
                # Check if sentence contains question keywords
                sentence_lower = sentence.lower()
                question_words = [word for word in question_lower.split() if len(word) > 3]
                
                if any(word in sentence_lower for word in question_words):
                    relevant_sentence = sentence
                    break
        
        # If no keyword match found, use the first meaningful sentence
        if not relevant_sentence:
            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) > 20:  # Use first substantial sentence
                    relevant_sentence = sentence
                    break
        
        # Limit the answer length
        if len(relevant_sentence) > 150:
            relevant_sentence = relevant_sentence[:150] + "..."
        
        # Create a focused answer
        if relevant_sentence:
            return f"{relevant_sentence} (Source: {source}, page {page})"
        else:
            return f"I found information in {source} (page {page}) but it may not directly answer your question."
    
    def _generate_with_openai(self, question: str, context: str) -> str:
        """Generate answer using OpenAI API"""
        try:
            prompt = f"""Based on the following context, provide a concise and accurate answer to the question. Focus only on the most relevant information.

Context:
{context}

Question: {question}

Answer (be concise and specific):"""

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that provides accurate, concise answers based on the given context."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.3
            )
            
            answer = response.choices[0].message.content.strip()
            return answer if answer else "I couldn't generate a specific answer based on the available context."
            
        except Exception as e:
            logger.error(f"OpenAI generation failed: {e}")
            return f"OpenAI API error: {str(e)}. Please check your API key and internet connection."

class RAGSystem:
    """Complete RAG system combining retrieval and generation"""
    
    def __init__(self, vector_db: VectorDatabase, 
                 embedding_model_name: str = "all-MiniLM-L6-v2",
                 llm_model_name: str = "microsoft/DialoGPT-medium",
                 use_local_llm: bool = True,
                 use_openai: bool = False,
                 openai_api_key: str = None):
        """
        Initialize the RAG system
        
        Args:
            vector_db: Vector database instance
            embedding_model_name: Name of embedding model
            llm_model_name: Name of LLM model
            use_local_llm: Whether to use local LLM
        """
        self.vector_db = vector_db
        self.embedding_model = SentenceTransformer(embedding_model_name)
        self.llm_generator = LLMGenerator(
            llm_model_name, 
            use_local_llm, 
            use_openai=use_openai,
            openai_api_key=openai_api_key
        )
        
        logger.info("RAG system initialized")
    
    def query(self, question: str, top_k: int = 5) -> Dict:
        """
        Process a query through the RAG system
        
        Args:
            question: User's question
            top_k: Number of top chunks to retrieve
            
        Returns:
            Dictionary containing answer and metadata
        """
        logger.info(f"Processing query: {question}")
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([question])[0]
        
        # Retrieve relevant chunks
        distances, indices = self.vector_db.search(query_embedding, top_k)
        
        # Get retrieved chunks
        retrieved_chunks = []
        for idx in indices:
            chunk = self.vector_db.get_chunk_by_index(idx)
            if chunk:
                retrieved_chunks.append(chunk)
        
        logger.info(f"Retrieved {len(retrieved_chunks)} chunks")
        
        # Generate answer
        logger.info(f"Generating answer with {len(retrieved_chunks)} chunks")
        if retrieved_chunks:
            logger.info(f"First chunk text: {retrieved_chunks[0]['text'][:100]}...")
        answer = self.llm_generator.generate_answer(question, retrieved_chunks)
        
        # Prepare response
        response = {
            'question': question,
            'answer': answer,
            'retrieved_chunks': retrieved_chunks,
            'num_chunks': len(retrieved_chunks),
            'sources': self._extract_sources(retrieved_chunks)
        }
        
        return response
    
    def _extract_sources(self, chunks: List[Dict]) -> List[Dict]:
        """Extract source information from chunks"""
        sources = []
        seen_sources = set()
        
        for chunk in chunks:
            metadata = chunk.get('metadata', {})
            source_file = metadata.get('source_file', 'Unknown')
            page = metadata.get('page_number', 'Unknown')
            
            source_key = f"{source_file}_{page}"
            if source_key not in seen_sources:
                sources.append({
                    'file': source_file,
                    'page': page,
                    'text_snippet': chunk['text'][:200] + "..." if len(chunk['text']) > 200 else chunk['text']
                })
                seen_sources.add(source_key)
        
        return sources
    
    def batch_query(self, questions: List[str], top_k: int = 5) -> List[Dict]:
        """Process multiple queries"""
        results = []
        
        for question in questions:
            try:
                result = self.query(question, top_k)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to process question '{question}': {e}")
                results.append({
                    'question': question,
                    'answer': f"Error processing question: {str(e)}",
                    'retrieved_chunks': [],
                    'num_chunks': 0,
                    'sources': []
                })
        
        return results

class RAGPipeline:
    """Complete pipeline from PDF ingestion to RAG querying"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200,
                 embedding_model: str = "all-MiniLM-L6-v2",
                 llm_model: str = "microsoft/DialoGPT-medium",
                 use_local_llm: bool = True,
                 use_openai: bool = False,
                 openai_api_key: str = None):
        """
        Initialize the complete RAG pipeline
        
        Args:
            chunk_size: Maximum chunk size
            chunk_overlap: Overlap between chunks
            embedding_model: Embedding model name
            llm_model: LLM model name
            use_local_llm: Whether to use local LLM
        """
        from ingest import PDFIngestionPipeline
        from chunking import ChunkingAndEmbeddingPipeline
        
        self.ingestion_pipeline = PDFIngestionPipeline()
        self.chunking_pipeline = ChunkingAndEmbeddingPipeline(
            chunk_size, chunk_overlap, embedding_model
        )
        self.rag_system = None
        self.llm_model = llm_model
        self.use_local_llm = use_local_llm
        self.use_openai = use_openai
        self.openai_api_key = openai_api_key
        
        logger.info("RAG pipeline initialized")
    
    def process_pdfs(self, pdf_paths: List[str], save_path: str = "rag_database"):
        """
        Process PDFs and create RAG system
        
        Args:
            pdf_paths: List of PDF file paths
            save_path: Path to save the vector database
        """
        logger.info(f"Processing {len(pdf_paths)} PDFs")
        
        # Extract text from PDFs
        documents = []
        for pdf_path in pdf_paths:
            try:
                doc = self.ingestion_pipeline.extract_text_from_pdf(pdf_path)
                documents.append(doc)
            except Exception as e:
                logger.error(f"Failed to process {pdf_path}: {e}")
                continue
        
        # Process through chunking and embedding pipeline
        vector_db = self.chunking_pipeline.process_documents(documents)
        
        # Save database
        self.chunking_pipeline.save_database(save_path)
        
        # Initialize RAG system
        self.rag_system = RAGSystem(
            vector_db, 
            self.chunking_pipeline.embedding_generator.model_name,
            self.llm_model,
            self.use_local_llm,
            self.use_openai,
            self.openai_api_key
        )
        
        logger.info("PDF processing completed")
        return self.rag_system
    
    def load_existing_database(self, database_path: str):
        """Load existing vector database"""
        self.chunking_pipeline.load_database(database_path)
        self.rag_system = RAGSystem(
            self.chunking_pipeline.vector_db,
            self.chunking_pipeline.embedding_generator.model_name,
            self.llm_model,
            self.use_local_llm,
            self.use_openai,
            self.openai_api_key
        )
        logger.info("Loaded existing database")
    
    def query(self, question: str, top_k: int = 5) -> Dict:
        """Query the RAG system"""
        if not self.rag_system:
            raise RuntimeError("RAG system not initialized. Process PDFs first or load existing database.")
        
        return self.rag_system.query(question, top_k)

# Example usage
if __name__ == "__main__":
    # Initialize pipeline
    pipeline = RAGPipeline()
    
    # Process PDFs
    pdf_files = ["English_Textbook.pdf"]
    
    try:
        rag_system = pipeline.process_pdfs(pdf_files)
        
        # Test query
        question = "What is the main topic of this textbook?"
        result = pipeline.query(question)
        
        print(f"Question: {result['question']}")
        print(f"Answer: {result['answer']}")
        print(f"Sources: {result['sources']}")
        
    except Exception as e:
        print(f"Error: {e}") 
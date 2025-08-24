# High-Level Design (HLD) Document
## Retrieval-Augmented Generation (RAG) System for PDF Processing

### 1. System Overview

The RAG system is designed to process PDF documents (both text-based and scanned) and provide intelligent question-answering capabilities with source citations. The system combines document processing, vector search, and language model generation to deliver accurate, contextual responses.

### 2. Architecture Diagram

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   PDF Input     │    │  Text-Based     │    │   Scanned       │
│   (Multiple)    │───▶│     PDFs        │    │     PDFs        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Text Extraction Layer                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │  PyMuPDF    │  │ pdfplumber  │  │   OCR       │            │
│  │ (fitz)      │  │             │  │ pytesseract │            │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Text Processing Layer                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │  Cleaning   │  │  Chunking   │  │  Metadata   │            │
│  │             │  │             │  │  Addition   │            │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Embedding Layer                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │ Sentence    │  │  Embedding  │  │  Vector     │            │
│  │Transformers │──▶│ Generation  │──▶│  Storage   │            │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Vector Database (FAISS)                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │  Index      │  │  Search     │  │  Metadata   │            │
│  │ Creation    │  │  Engine     │  │  Storage    │            │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Retrieval Layer                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │  Query      │  │  Vector     │  │  Top-K      │            │
│  │ Embedding   │──▶│  Search     │──▶│ Retrieval  │            │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Generation Layer                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │  Context    │  │  LLM        │  │  Answer     │            │
│  │ Preparation │──▶│ Generation  │──▶│ Formatting │            │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    User Interface (Streamlit)                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │  File       │  │  Chat       │  │  Results    │            │
│  │  Upload     │  │  Interface  │  │  Display    │            │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
└─────────────────────────────────────────────────────────────────┘
```

### 3. Component Details

#### 3.1 PDF Ingestion Pipeline (`ingest.py`)

**Purpose**: Extract text from various types of PDF documents

**Key Features**:
- **Multi-method extraction**: Uses PyMuPDF, pdfplumber, and PyPDF2
- **OCR support**: Handles scanned PDFs using pytesseract
- **Robust fallback**: Tries multiple extraction methods
- **Metadata preservation**: Maintains page numbers and source information

**Methods**:
- `extract_text_from_pdf()`: Main extraction function
- `_extract_with_pymupdf()`: Fast text extraction
- `_extract_with_pdfplumber()`: Layout-aware extraction
- `_extract_with_ocr()`: OCR for scanned documents

#### 3.2 Text Chunking and Embedding (`chunking.py`)

**Purpose**: Process extracted text into searchable chunks and generate embeddings

**Key Features**:
- **Intelligent chunking**: Sentence-aware splitting with overlap
- **Embedding generation**: Uses sentence-transformers
- **Vector storage**: FAISS-based vector database
- **Metadata tracking**: Preserves source and position information

**Classes**:
- `TextChunker`: Handles text splitting strategies
- `EmbeddingGenerator`: Manages embedding model and generation
- `VectorDatabase`: FAISS-based vector storage and search
- `ChunkingAndEmbeddingPipeline`: Complete processing pipeline

#### 3.3 RAG System (`rag.py`)

**Purpose**: Combine retrieval and generation for question answering

**Key Features**:
- **Local LLM support**: Uses HuggingFace transformers
- **Context-aware generation**: Incorporates retrieved chunks
- **Citation support**: Provides source references
- **Fallback mechanisms**: Template-based generation if LLM fails

**Classes**:
- `LLMGenerator`: Handles language model generation
- `RAGSystem`: Main RAG orchestration
- `RAGPipeline`: Complete end-to-end pipeline

#### 3.4 User Interface (`ui.py`)

**Purpose**: Provide web-based interface for system interaction

**Key Features**:
- **Streamlit-based UI**: Modern, responsive interface
- **File upload**: Drag-and-drop PDF processing
- **Chat interface**: Interactive question-answering
- **Configuration options**: Adjustable parameters
- **Progress tracking**: Real-time processing feedback

### 4. Data Flow

#### 4.1 Document Processing Flow

1. **PDF Upload**: User uploads PDF files through Streamlit interface
2. **Text Extraction**: System attempts multiple extraction methods
3. **OCR Processing**: If text extraction fails, OCR is applied
4. **Text Cleaning**: Normalize and clean extracted text
5. **Chunking**: Split text into manageable chunks with overlap
6. **Embedding Generation**: Convert chunks to vector embeddings
7. **Vector Storage**: Store embeddings in FAISS index
8. **Metadata Storage**: Save chunk metadata and source information

#### 4.2 Query Processing Flow

1. **Question Input**: User submits question through chat interface
2. **Query Embedding**: Convert question to vector embedding
3. **Vector Search**: Find most similar chunks using FAISS
4. **Context Retrieval**: Retrieve top-K relevant chunks
5. **Context Preparation**: Format retrieved chunks for LLM
6. **Answer Generation**: Generate answer using local LLM
7. **Citation Addition**: Include source references
8. **Response Display**: Present answer with citations

### 5. Technical Specifications

#### 5.1 Dependencies

**PDF Processing**:
- PyPDF2: Basic PDF text extraction
- pdfplumber: Layout-aware extraction
- PyMuPDF (fitz): Fast, comprehensive extraction
- pdf2image: PDF to image conversion for OCR
- pytesseract: OCR text recognition

**AI/ML**:
- sentence-transformers: Embedding generation
- transformers: Local LLM support
- torch: Deep learning framework
- faiss-cpu: Vector similarity search

**UI Framework**:
- streamlit: Web application framework

#### 5.2 Model Specifications

**Embedding Model**: `all-MiniLM-L6-v2`
- Dimensions: 384
- Speed: Fast inference
- Quality: Good semantic understanding

**LLM Model**: `microsoft/DialoGPT-medium`
- Parameters: 345M
- Type: Causal language model
- Use case: Text generation

#### 5.3 Performance Characteristics

**Processing Speed**:
- Text extraction: ~1-5 seconds per page
- OCR processing: ~10-30 seconds per page
- Embedding generation: ~100 chunks/second
- Vector search: ~1-10 milliseconds per query
- Answer generation: ~2-10 seconds per response

**Memory Usage**:
- Embedding model: ~90MB
- LLM model: ~700MB
- FAISS index: ~10-100MB (depending on document size)

### 6. Configuration Options

#### 6.1 Chunking Parameters
- **Chunk Size**: 500-2000 characters (default: 1000)
- **Chunk Overlap**: 0-500 characters (default: 200)
- **Sentence Splitting**: Automatic sentence boundary detection

#### 6.2 Search Parameters
- **Top-K Results**: 1-10 chunks (default: 5)
- **Similarity Metric**: L2 distance (Euclidean)
- **Index Type**: Flat index (fast, accurate)

#### 6.3 Generation Parameters
- **Max Length**: 100-1000 tokens (default: 512)
- **Temperature**: 0.1-1.0 (default: 0.7)
- **Model Selection**: Local vs. API models

### 7. Deployment Considerations

#### 7.1 System Requirements
- **CPU**: Multi-core processor (4+ cores recommended)
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 2GB for models, additional for documents
- **GPU**: Optional, for faster LLM inference

#### 7.2 Installation
```bash
pip install -r requirements.txt
```

#### 7.3 Running the System
```bash
streamlit run ui.py
```

### 8. Future Enhancements

#### 8.1 Planned Features
- **Multi-language support**: Non-English document processing
- **Advanced OCR**: Better handling of complex layouts
- **Hybrid search**: Combine semantic and keyword search
- **Batch processing**: Process multiple documents simultaneously
- **API endpoints**: RESTful API for integration

#### 8.2 Scalability Improvements
- **Distributed processing**: Multi-node document processing
- **Cloud deployment**: AWS/Azure integration
- **Database integration**: PostgreSQL for metadata storage
- **Caching**: Redis for frequently accessed data

### 9. Conclusion

This RAG system provides a comprehensive solution for PDF-based question answering with the following advantages:

- **Robust PDF handling**: Supports both text-based and scanned documents
- **Local deployment**: No external API dependencies
- **Accurate retrieval**: FAISS-based vector search
- **Contextual responses**: LLM-generated answers with citations
- **User-friendly interface**: Streamlit-based web UI
- **Modular architecture**: Easy to extend and customize

The system is designed for educational, research, and business applications where document-based question answering is required. 
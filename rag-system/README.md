# 📚 RAG PDF Question Answering System

A powerful Retrieval-Augmented Generation (RAG) system that can process both text-based and scanned PDFs to provide accurate, cited answers to questions.

## 🚀 Features

- **PDF Processing**: Handles both text-based and scanned PDFs with OCR
- **Smart Chunking**: Intelligent text splitting with overlap for better context
- **Vector Search**: Fast semantic search using FAISS vector database
- **Multiple LLM Options**: 
  - Template Generation (fastest)
  - Local LLM (better quality)
  - OpenAI GPT-3.5 (best quality)
- **Web Interface**: Beautiful Streamlit UI for easy interaction
- **Citation Support**: Every answer includes source file and page number
- **Enter Key Support**: Natural typing experience

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Git

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/rag-pdf-system.git
   cd rag-pdf-system
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the web interface**
   ```bash
   python -m streamlit run ui.py
   ```

4. **Open your browser** and go to `http://localhost:8501`

## 📖 Usage

### Web Interface (Recommended)

1. **Upload PDFs**: Drag and drop your PDF files
2. **Process Documents**: Click "Process PDFs" to create the knowledge base
3. **Ask Questions**: Type your questions and press Enter or click "Ask"
4. **Get Cited Answers**: Receive precise answers with source citations

### Command Line Interface

```python
from rag import RAGPipeline

# Initialize pipeline
pipeline = RAGPipeline(
    chunk_size=1000,
    chunk_overlap=200,
    embedding_model="all-MiniLM-L6-v2",
    llm_model="microsoft/DialoGPT-medium",
    use_local_llm=True
)

# Process PDFs
pipeline.process_pdfs(["document1.pdf", "document2.pdf"])

# Ask questions
result = pipeline.query("What is the main topic?")
print(result['answer'])
print(result['sources'])
```

### OpenAI Integration

For the best results, use OpenAI GPT-3.5:

1. **Get an OpenAI API key** from [OpenAI Platform](https://platform.openai.com/)
2. **Set your API key**:
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```
3. **Select "OpenAI GPT-3.5"** in the web interface
4. **Enter your API key** in the sidebar

## 🏗️ Architecture

```
PDF Input → Text Extraction → Chunking → Embeddings → Vector DB → Retrieval → LLM → Answer + Citations
```

### Components

- **`ingest.py`**: PDF text extraction and OCR
- **`chunking.py`**: Text chunking and embeddings
- **`rag.py`**: Core RAG system
- **`ui.py`**: Streamlit web interface
- **`main.py`**: CLI interface

## ⚙️ Configuration

### Model Settings

- **Embedding Models**: `all-MiniLM-L6-v2`, `all-mpnet-base-v2`, `multi-qa-MiniLM-L6-cos-v1`
- **LLM Models**: `microsoft/DialoGPT-medium`, `gpt2`, `microsoft/DialoGPT-small`
- **Chunk Size**: 500-2000 tokens (default: 1000)
- **Chunk Overlap**: 0-500 tokens (default: 200)
- **Top-K Results**: 1-10 chunks (default: 2)

### Performance Tips

- **For Speed**: Use "Template Generation"
- **For Quality**: Use "OpenAI GPT-3.5"
- **For Balance**: Use "Local LLM"
- **Lower Top-K**: More focused answers
- **Smaller Chunks**: More precise retrieval

## 📁 Project Structure

```
rag-system/
├── ingest.py              # PDF processing and OCR
├── chunking.py            # Text chunking and embeddings
├── rag.py                 # Core RAG system
├── ui.py                  # Streamlit web interface
├── main.py                # CLI interface
├── demo.py                # Demo script
├── test_system.py         # System testing
├── requirements.txt       # Dependencies
├── README.md             # This file
├── .gitignore            # Git ignore rules
└── HLD.md                # High-level design document
```

## 🔧 Development

### Running Tests
```bash
python test_system.py
```

### Running Demo
```bash
python demo.py
```

### Code Structure
- **Modular Design**: Each component is independent and reusable
- **Error Handling**: Comprehensive error handling throughout
- **Logging**: Detailed logging for debugging
- **Type Hints**: Full type annotations for better code quality

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Sentence Transformers](https://www.sbert.net/) for embeddings
- [FAISS](https://github.com/facebookresearch/faiss) for vector search
- [Streamlit](https://streamlit.io/) for the web interface
- [Hugging Face](https://huggingface.co/) for transformer models
- [OpenAI](https://openai.com/) for GPT models

## 📞 Support

If you encounter any issues or have questions:

1. Check the [Issues](https://github.com/yourusername/rag-pdf-system/issues) page
2. Create a new issue with detailed information
3. Include error messages and system information

## 🚀 Roadmap

- [ ] Support for more document formats (DOCX, TXT)
- [ ] Multi-language support
- [ ] Advanced filtering and search
- [ ] Batch processing capabilities
- [ ] API endpoints for integration
- [ ] Mobile-friendly interface
- [ ] Real-time collaboration features

---

**Made with ❤️ for better document understanding and question answering** 
"""
Installation Script for RAG System
Helps users set up the system with proper dependencies and configuration
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def print_banner():
    """Print installation banner"""
    print("=" * 60)
    print("🚀 RAG PDF Question Answering System - Installation")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def install_pip_packages():
    """Install required pip packages"""
    print("\n📦 Installing Python packages...")
    
    try:
        # Install requirements
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Python packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install packages: {e}")
        return False

def check_tesseract():
    """Check if Tesseract is installed"""
    print("\n🔍 Checking Tesseract installation...")
    
    try:
        result = subprocess.run(["tesseract", "--version"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Tesseract is installed")
            return True
        else:
            print("❌ Tesseract not found")
            return False
    except FileNotFoundError:
        print("❌ Tesseract not found")
        return False

def install_tesseract_instructions():
    """Provide instructions for installing Tesseract"""
    print("\n📋 Tesseract Installation Instructions:")
    print("-" * 40)
    
    system = platform.system().lower()
    
    if system == "windows":
        print("Windows:")
        print("1. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. Install to default location")
        print("3. Add to PATH or specify path in code")
        print("4. Restart terminal/command prompt")
        
    elif system == "darwin":  # macOS
        print("macOS:")
        print("1. Install Homebrew if not installed:")
        print("   /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
        print("2. Install Tesseract:")
        print("   brew install tesseract")
        
    elif system == "linux":
        print("Linux (Ubuntu/Debian):")
        print("1. Update package list:")
        print("   sudo apt update")
        print("2. Install Tesseract:")
        print("   sudo apt install tesseract-ocr")
        
    print("\nAfter installation, run this script again to verify.")

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = ['data', 'models', 'output', 'logs']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def download_models():
    """Download required models"""
    print("\n🤖 Downloading AI models...")
    
    try:
        # This will trigger model downloads on first use
        print("Models will be downloaded automatically on first use:")
        print("- Sentence transformer: all-MiniLM-L6-v2")
        print("- LLM: microsoft/DialoGPT-medium")
        print("✅ Model download setup complete")
        return True
    except Exception as e:
        print(f"❌ Model setup failed: {e}")
        return False

def test_installation():
    """Test the installation"""
    print("\n🧪 Testing installation...")
    
    try:
        # Test imports
        import PyPDF2
        import pdfplumber
        import fitz
        import sentence_transformers
        import faiss
        import streamlit
        import torch
        
        print("✅ All packages imported successfully")
        
        # Test basic functionality
        from ingest import PDFIngestionPipeline
        from chunking import ChunkingAndEmbeddingPipeline
        from rag import RAGPipeline
        
        print("✅ RAG system components imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import test failed: {e}")
        return False

def create_config_file():
    """Create a configuration file"""
    print("\n⚙️ Creating configuration file...")
    
    config_content = """# RAG System Configuration

# PDF Processing
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Models
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL = "microsoft/DialoGPT-medium"
USE_LOCAL_LLM = True

# Search
TOP_K_RESULTS = 5

# Paths
DATA_DIR = "data"
MODELS_DIR = "models"
OUTPUT_DIR = "output"
LOGS_DIR = "logs"

# OCR (Windows users may need to specify path)
TESSERACT_PATH = None
"""
    
    with open("config.py", "w") as f:
        f.write(config_content)
    
    print("✅ Configuration file created: config.py")

def print_next_steps():
    """Print next steps for the user"""
    print("\n" + "=" * 60)
    print("🎉 Installation Complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Test the system:")
    print("   python test_system.py")
    print("\n2. Run the demo:")
    print("   python demo.py")
    print("\n3. Start the web interface:")
    print("   streamlit run ui.py")
    print("\n4. Use the command-line interface:")
    print("   python main.py")
    print("\n5. Place your PDF files in the current directory")
    print("\nFor help and documentation, see README.md")

def main():
    """Main installation function"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Install packages
    if not install_pip_packages():
        return False
    
    # Check Tesseract
    if not check_tesseract():
        install_tesseract_instructions()
        print("\n⚠️ Please install Tesseract and run this script again")
        return False
    
    # Create directories
    create_directories()
    
    # Setup models
    if not download_models():
        return False
    
    # Create config
    create_config_file()
    
    # Test installation
    if not test_installation():
        print("\n❌ Installation test failed")
        return False
    
    # Print next steps
    print_next_steps()
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("\n❌ Installation failed. Please check the errors above.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Installation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Installation crashed: {e}")
        sys.exit(1) 
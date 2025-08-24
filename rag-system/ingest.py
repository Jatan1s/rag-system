"""
PDF Ingestion Pipeline for RAG System
Handles both text-based and scanned PDFs
"""

import os
import fitz  # PyMuPDF
import pdfplumber
import PyPDF2
from pdf2image import convert_from_path
import pytesseract
import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFIngestionPipeline:
    """Handles PDF text extraction with OCR support for scanned documents"""
    
    def __init__(self, tesseract_path: Optional[str] = None):
        """
        Initialize the ingestion pipeline
        
        Args:
            tesseract_path: Path to tesseract executable (for Windows)
        """
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        self.extraction_methods = [
            self._extract_with_pymupdf,
            self._extract_with_pdfplumber,
            self._extract_with_pypdf2
        ]
    
    def extract_text_from_pdf(self, pdf_path: str) -> Dict[str, any]:
        """
        Extract text from PDF using multiple methods
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted text, metadata, and page information
        """
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        logger.info(f"Processing PDF: {pdf_path.name}")
        
        # Try text extraction first
        text_content = self._extract_text_content(pdf_path)
        
        # If no text found, try OCR
        if not text_content['text'] or len(text_content['text'].strip()) < 100:
            logger.info("No text found, attempting OCR...")
            ocr_content = self._extract_with_ocr(pdf_path)
            if ocr_content['text']:
                text_content = ocr_content
        
        # Add metadata
        text_content['source_file'] = str(pdf_path)
        text_content['file_size'] = pdf_path.stat().st_size
        
        logger.info(f"Extracted {len(text_content['text'])} characters from {pdf_path.name}")
        return text_content
    
    def _extract_text_content(self, pdf_path: Path) -> Dict[str, any]:
        """Try multiple text extraction methods"""
        for method in self.extraction_methods:
            try:
                result = method(pdf_path)
                if result['text'] and len(result['text'].strip()) > 50:
                    logger.info(f"Successfully extracted text using {method.__name__}")
                    return result
            except Exception as e:
                logger.warning(f"Method {method.__name__} failed: {e}")
                continue
        
        return {'text': '', 'pages': [], 'metadata': {}}
    
    def _extract_with_pymupdf(self, pdf_path: Path) -> Dict[str, any]:
        """Extract text using PyMuPDF (fitz)"""
        doc = fitz.open(pdf_path)
        text = ""
        pages = []
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            page_text = page.get_text()
            text += f"\n--- Page {page_num + 1} ---\n{page_text}"
            pages.append({
                'page_number': page_num + 1,
                'text': page_text,
                'bbox': page.rect
            })
        
        doc.close()
        return {
            'text': text,
            'pages': pages,
            'metadata': {'method': 'pymupdf'}
        }
    
    def _extract_with_pdfplumber(self, pdf_path: Path) -> Dict[str, any]:
        """Extract text using pdfplumber"""
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            pages = []
            
            for page_num, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""
                text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                pages.append({
                    'page_number': page_num + 1,
                    'text': page_text,
                    'bbox': page.bbox if hasattr(page, 'bbox') else None
                })
        
        return {
            'text': text,
            'pages': pages,
            'metadata': {'method': 'pdfplumber'}
        }
    
    def _extract_with_pypdf2(self, pdf_path: Path) -> Dict[str, any]:
        """Extract text using PyPDF2"""
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            pages = []
            
            for page_num, page in enumerate(reader.pages):
                page_text = page.extract_text() or ""
                text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                pages.append({
                    'page_number': page_num + 1,
                    'text': page_text,
                    'bbox': None
                })
        
        return {
            'text': text,
            'pages': pages,
            'metadata': {'method': 'pypdf2'}
        }
    
    def _extract_with_ocr(self, pdf_path: Path) -> Dict[str, any]:
        """Extract text using OCR for scanned PDFs"""
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_path, dpi=300)
            text = ""
            pages = []
            
            for page_num, image in enumerate(images):
                # Convert PIL image to OpenCV format
                img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
                
                # Preprocess image for better OCR
                gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
                # Apply thresholding to get binary image
                _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                
                # Extract text using OCR
                page_text = pytesseract.image_to_string(binary, config='--psm 6')
                
                text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                pages.append({
                    'page_number': page_num + 1,
                    'text': page_text,
                    'bbox': None,
                    'method': 'ocr'
                })
            
            return {
                'text': text,
                'pages': pages,
                'metadata': {'method': 'ocr'}
            }
            
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return {'text': '', 'pages': [], 'metadata': {'method': 'ocr', 'error': str(e)}}
    
    def batch_process_pdfs(self, pdf_directory: str) -> List[Dict[str, any]]:
        """
        Process multiple PDFs in a directory
        
        Args:
            pdf_directory: Directory containing PDF files
            
        Returns:
            List of extracted content dictionaries
        """
        pdf_dir = Path(pdf_directory)
        if not pdf_dir.exists():
            raise FileNotFoundError(f"Directory not found: {pdf_directory}")
        
        pdf_files = list(pdf_dir.glob("*.pdf"))
        results = []
        
        for pdf_file in pdf_files:
            try:
                result = self.extract_text_from_pdf(pdf_file)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to process {pdf_file}: {e}")
                continue
        
        return results

# Example usage
if __name__ == "__main__":
    # Initialize pipeline
    pipeline = PDFIngestionPipeline()
    
    # Process a single PDF
    try:
        result = pipeline.extract_text_from_pdf("English_Textbook.pdf")
        print(f"Extracted {len(result['text'])} characters")
        print(f"Number of pages: {len(result['pages'])}")
        print(f"Extraction method: {result['metadata'].get('method', 'unknown')}")
    except Exception as e:
        print(f"Error processing PDF: {e}") 
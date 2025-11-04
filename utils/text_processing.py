"""
Text Processing Utilities for Text Summarizer
Handles PDF/TXT extraction, text cleaning, and chunking for large texts
"""

import re
import PyPDF2
from typing import List, Optional
import nltk
from nltk.tokenize import sent_tokenize

# Download required NLTK data (will be called on first run)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)


def extract_text_from_pdf(pdf_file) -> str:
    """
    Extract text from uploaded PDF file
    
    Args:
        pdf_file: Uploaded PDF file object from Streamlit
        
    Returns:
        str: Extracted text from PDF
    """
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        raise Exception(f"Error reading PDF: {str(e)}")


def extract_text_from_txt(txt_file) -> str:
    """
    Extract text from uploaded TXT file
    
    Args:
        txt_file: Uploaded TXT file object from Streamlit
        
    Returns:
        str: Extracted text from TXT file
    """
    try:
        # Try different encodings
        try:
            text = txt_file.read().decode('utf-8')
        except UnicodeDecodeError:
            txt_file.seek(0)
            text = txt_file.read().decode('latin-1')
        return text
    except Exception as e:
        raise Exception(f"Error reading TXT file: {str(e)}")


def clean_text(text: str) -> str:
    """
    Clean and preprocess text by removing extra whitespace, special characters, etc.
    
    Args:
        text: Raw text string
        
    Returns:
        str: Cleaned text
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?;:\-\'"()]', '', text)
    
    # Remove multiple consecutive punctuation marks
    text = re.sub(r'([.!?]){2,}', r'\1', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def chunk_text(text: str, max_tokens: int = 512) -> List[str]:
    """
    Split large text into smaller chunks based on sentences to stay within model limits.
    Optimized for faster processing with smaller default chunk size.
    
    Args:
        text: Input text to chunk
        max_tokens: Maximum number of tokens per chunk (approximate by words)
        
    Returns:
        List[str]: List of text chunks
    """
    # Tokenize into sentences
    sentences = sent_tokenize(text)
    
    chunks = []
    current_chunk = []
    current_length = 0
    
    # Approximate token count: 1 token ≈ 0.75 words
    # Reduced for better CPU performance
    max_words = int(max_tokens * 0.7)  # More conservative estimate
    
    for sentence in sentences:
        sentence_length = len(sentence.split())
        
        # If adding this sentence exceeds limit, save current chunk and start new one
        if current_length + sentence_length > max_words and current_chunk:
            chunks.append(' '.join(current_chunk))
            current_chunk = [sentence]
            current_length = sentence_length
        else:
            current_chunk.append(sentence)
            current_length += sentence_length
    
    # Add the last chunk
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks


def get_word_count(text: str) -> int:
    """
    Count words in text
    
    Args:
        text: Input text
        
    Returns:
        int: Number of words
    """
    return len(text.split())


def get_char_count(text: str) -> int:
    """
    Count characters in text
    
    Args:
        text: Input text
        
    Returns:
        int: Number of characters
    """
    return len(text)


def validate_text(text: str, min_length: int = 50) -> tuple[bool, Optional[str]]:
    """
    Validate if text is suitable for summarization
    
    Args:
        text: Input text to validate
        min_length: Minimum number of characters required
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not text or text.strip() == "":
        return False, "Text is empty. Please provide some text to summarize."
    
    if len(text.strip()) < min_length:
        return False, f"Text is too short. Please provide at least {min_length} characters."
    
    return True, None

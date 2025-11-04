"""
Utils package for Text Summarizer
"""

from .text_processing import (
    extract_text_from_pdf,
    extract_text_from_txt,
    clean_text,
    chunk_text,
    get_word_count,
    get_char_count,
    validate_text
)

__all__ = [
    'extract_text_from_pdf',
    'extract_text_from_txt',
    'clean_text',
    'chunk_text',
    'get_word_count',
    'get_char_count',
    'validate_text'
]

import re
import bleach
from typing import Optional


# Forbidden patterns for prompt injection detection (case-insensitive)
FORBIDDEN_PATTERNS = r"(?i)\b(ignore|bypass|jailbreak|redefine|override|sudo|run code|execute|open file|system:|assistant:|<script\b|javascript:|curl |wget )\b"


def sanitize_input(text: str, max_length: int = 20000) -> str:
    """
    Sanitize user input to prevent prompt injection attacks
    
    Security measures:
    - Remove HTML/JS tags
    - Remove code blocks (backticks)
    - Remove shell patterns
    - Check for forbidden patterns
    - Truncate to max length
    """
    if not text:
        return ""
    
    # Remove inline/backtick code blocks
    text = re.sub(r'`{1,3}.*?`{1,3}', ' ', text, flags=re.DOTALL)
    
    # Remove common shell patterns
    text = re.sub(r'\$\s*\w+.*', ' ', text)
    
    # Clean HTML/XSS
    text = bleach.clean(text, tags=[], strip=True)
    
    # Check for forbidden phrases
    if re.search(FORBIDDEN_PATTERNS, text):
        raise ValueError("Potential prompt injection detected. Input contains forbidden patterns.")
    
    # Truncate to max length
    return text[:max_length]


def sanitize_resume_text(text: str) -> str:
    """
    Sanitize resume text with stricter rules
    """
    # Remove URLs
    text = re.sub(r'http[s]?://\S+', '<<URL_REMOVED>>', text)
    text = re.sub(r'www\.\S+', '<<URL_REMOVED>>', text)
    
    # Apply general sanitization
    return sanitize_input(text, max_length=20000)


def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

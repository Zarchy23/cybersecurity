"""
Utility functions for the chatbot application
"""

import hashlib
import uuid
from django.http import HttpRequest

def get_client_ip(request: HttpRequest) -> str:
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def get_user_agent(request: HttpRequest) -> str:
    """Get user agent string from request"""
    return request.META.get('HTTP_USER_AGENT', '')

def generate_session_id() -> str:
    """Generate a unique session ID"""
    return str(uuid.uuid4())[:16]

def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def validate_email(email: str) -> bool:
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def sanitize_message(message: str) -> str:
    """Basic message sanitization"""
    import html
    # Escape HTML characters
    sanitized = html.escape(message)
    # Remove excessive whitespace
    sanitized = ' '.join(sanitized.split())
    return sanitized

def truncate_message(message: str, max_length: int = 500) -> str:
    """Truncate message to specified length"""
    if len(message) <= max_length:
        return message
    return message[:max_length-3] + '...'

def format_timestamp(timestamp) -> str:
    """Format timestamp for display"""
    return timestamp.strftime('%Y-%m-%d %H:%M:%S')

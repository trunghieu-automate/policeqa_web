import os
import uuid
from datetime import datetime

def generate_session_id():
    """Generate a unique session ID"""
    return f"session_{int(datetime.now().timestamp())}_{uuid.uuid4().hex[:8]}"

def ensure_directory_exists(directory):
    """Ensure that a directory exists, create if it doesn't"""
    os.makedirs(directory, exist_ok=True)

def format_timestamp(timestamp):
    """Format a timestamp string for display"""
    try:
        dt = datetime.fromisoformat(timestamp)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        return timestamp
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'policeqa_secret_key'
    MAX_RETRIES = 2
    TIMEOUT_SECONDS = 60
    MAX_CLARIFICATION_ROUNDS = 3
    SESSION_DIR = "/Users/kimthoa/things/python/ollama_apps/policeqa_app/policeqa/prompt_sessions"
    DEFAULT_MODEL = "gemma3:4b"
    UPLOAD_FOLDER = '/Users/kimthoa/things/python/ollama_apps/policeqa_app/policeqa/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload size
import json
import os
from typing import List, Dict, Optional
from policeqa.config import Config

class SessionManager:
    """Handles session persistence and loading"""
    
    @staticmethod
    def save_session(session_id: str, data: Dict):
        os.makedirs(Config.SESSION_DIR, exist_ok=True)
        path = os.path.join(Config.SESSION_DIR, f"{session_id}.json")
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
    
    @staticmethod
    def load_session(session_id: str) -> Optional[Dict]:
        path = os.path.join(Config.SESSION_DIR, f"{session_id}.json")
        if os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
        return None
    
    @staticmethod
    def list_sessions() -> List[str]:
        if not os.path.exists(Config.SESSION_DIR):
            return []
        return [f.replace('.json', '') for f in os.listdir(Config.SESSION_DIR) if f.endswith('.json')]

    @staticmethod
    def delete_session(session_id: str) -> bool:
        path = os.path.join(Config.SESSION_DIR, f"{session_id}.json")
        try:
            if os.path.exists(path):
                os.remove(path)
                return True
            return False
        except Exception:
            return False
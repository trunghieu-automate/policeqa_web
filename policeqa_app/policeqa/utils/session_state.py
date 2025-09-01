import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from policeqa.config import Config

class SessionState:
    """Manages the state of a session"""
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.data = self._load_or_create()
    
    def _load_or_create(self) -> Dict[str, Any]:
        """Load existing session data or create new session data"""
        path = os.path.join(Config.SESSION_DIR, f"{self.session_id}.json")
        
        if os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
        else:
            return {
                "session_id": self.session_id,
                "created_at": datetime.now().isoformat(),
                "model_used": "",
                "initial_prompts": [],
                "refinements": [],
                "current_prompt_index": 0,
                "current_round": 0,
                "context": [],
                "current_question": "",
                "is_processing": False,
                "is_complete": False
            }
    
    def save(self):
        """Save session data to file"""
        os.makedirs(Config.SESSION_DIR, exist_ok=True)
        path = os.path.join(Config.SESSION_DIR, f"{self.session_id}.json")
        with open(path, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def get(self, key: str, default=None):
        """Get a value from session data"""
        return self.data.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set a value in session data"""
        self.data[key] = value
        self.save()
    
    def add_refinement(self, refinement: Dict[str, Any]):
        """Add a refinement to the session"""
        self.data["refinements"].append(refinement)
        self.save()
    
    def get_current_prompt(self) -> Optional[str]:
        """Get the current prompt being processed"""
        if self.data["current_prompt_index"] < len(self.data["initial_prompts"]):
            return self.data["initial_prompts"][self.data["current_prompt_index"]]
        return None
    
    def is_last_round(self) -> bool:
        """Check if current round is the last round"""
        return self.data["current_round"] >= Config.MAX_CLARIFICATION_ROUNDS  # 0-indexed, so 4 is the 5th round

    def advance_round(self):
        """Advance to the next round"""
        self.data["current_round"] += 1
        self.save()
    
    def advance_prompt(self):
        """Advance to the next prompt"""
        self.data["current_prompt_index"] += 1
        self.data["current_round"] = 0
        self.data["context"] = []
        self.save()
    
    def complete_session(self):
        """Mark the session as complete"""
        self.data["is_complete"] = True
        self.save()
    
    def add_qa_pair(self, question: str, answer: str):
        """Add a question-answer pair to the current context"""
        self.data["context"].append({"role": "assistant", "content": question})
        self.data["context"].append({"role": "user", "content": answer})
        self.save()
    
    def set_current_question(self, question: str):
        """Set the current question"""
        self.data["current_question"] = question
        self.save()
    
    def get_current_question(self) -> str:
        """Get the current question"""
        return self.data.get("current_question", "")
    
    def set_processing(self, is_processing: bool):
        """Set the processing state"""
        self.data["is_processing"] = is_processing
        self.save()
    
    def is_processing(self) -> bool:
        """Check if the session is currently processing"""
        return self.data.get("is_processing", False)
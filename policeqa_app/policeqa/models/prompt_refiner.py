import os
from datetime import datetime
from typing import List, Dict, Optional
from policeqa.models.ollama_interface import OllamaInterface
from policeqa.services.session_manager import SessionManager
from policeqa.utils.session_state import SessionState
from policeqa.config import Config

class PromptRefiner:
    """Main application workflow"""

    def __init__(self, model_name: str = Config.DEFAULT_MODEL):
        self.llm = OllamaInterface(model_name)
        self.current_session = None
        self.session_state = None
    
    def start_new_session(self, initial_prompts: List[str]) -> str:
        """Initialize new refinement session"""
        session_id = f"session_{int(datetime.now().timestamp())}"
        self.session_state = SessionState(session_id)
        self.session_state.set("model_used", self.llm.model_name)
        self.session_state.set("initial_prompts", initial_prompts)
        self.current_session = self.session_state.data
        return session_id
    
    def load_session(self, session_id: str) -> bool:
        """Load existing session"""
        self.session_state = SessionState(session_id)
        self.current_session = self.session_state.data
        
        # Update model to the one used in the session
        self.llm.model_name = self.current_session.get("model_used", Config.DEFAULT_MODEL)
        return True
    
    def get_next_clarification(self) -> Optional[str]:
        """Get the next clarification question for the current prompt"""
        if not self.session_state:
            raise ValueError("No active session")
        
        # Check if we've processed all prompts
        if self.session_state.get("current_prompt_index") >= len(self.session_state.get("initial_prompts", [])):
            return None
        
        # Initialize context for new prompt
        if self.session_state.get("current_round") == 0:
            prompt_index = self.session_state.get("current_prompt_index")
            initial_prompt = self.session_state.get("initial_prompts")[prompt_index]
            self.session_state.set("context", [{"role": "user", "content": initial_prompt}])
        
        # Generate clarification question
        try:
            question = self.llm.generate_clarification(self.session_state.get("context"))
            self.session_state.set_current_question(question)
            return question
        except Exception as e:
            print(f"Error generating clarification: {str(e)}")
            return None
    
    def submit_answer(self, answer: str) -> Dict:
        """Submit an answer to the current clarification question"""
        if not self.session_state:
            raise ValueError("No active session")
        
        # Get the current question
        question = self.session_state.get_current_question()
        
        # Add question and answer to context
        self.session_state.add_qa_pair(question, answer)
        
        # Increment round
        self.session_state.advance_round()
        
        # Check if we've reached max rounds
        if self.session_state.is_last_round():
            return self.generate_refined_prompts()
        
        return {"status": "continue"}
    
    def generate_refined_prompts(self) -> Dict:
        """Generate refined prompts from the current context"""
        if not self.session_state:
            raise ValueError("No active session")
        
        try:
            system_prompt, user_prompt = self.llm.generate_refined_prompts(self.session_state.get("context"))
            
            # Create refinement entry
            prompt_index = self.session_state.get("current_prompt_index")
            initial_prompt = self.session_state.get("initial_prompts")[prompt_index]
            
            refinement = {
                "initial_prompt": initial_prompt,
                "qa_pairs": [],
                "refined_system": system_prompt,
                "refined_user": user_prompt
            }
            
            # Extract Q&A pairs from context
            context = self.session_state.get("context")
            for i in range(1, len(context), 2):
                if i + 1 < len(context):
                    question = context[i]["content"]
                    answer = context[i+1]["content"]
                    refinement["qa_pairs"].append({"question": question, "answer": answer})
            
            # Add refinement to session
            self.session_state.add_refinement(refinement)
            
            # Reset for next prompt
            self.session_state.advance_prompt()
            
            return {
                "status": "refined",
                "system_prompt": system_prompt,
                "user_prompt": user_prompt
            }
        except Exception as e:
            print(f"Error generating refined prompts: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def get_response(self, refinement_index: int = -1) -> str:
        """Process the refined prompts at the given index and return the LLM response"""
        if not self.session_state:
            raise ValueError("No active session")
        
        refinements = self.session_state.get("refinements", [])
        if not refinements:
            raise ValueError("No refined prompts available")
        
        # Use the last refinement by default
        if refinement_index < 0:
            refinement_index = len(refinements) - 1
        
        if refinement_index >= len(refinements):
            raise ValueError(f"Refinement index {refinement_index} out of range")
        
        refinement = refinements[refinement_index]
        system_prompt = refinement["refined_system"]
        user_prompt = refinement["refined_user"]
        
        return self.llm.get_response(system_prompt, user_prompt)
    
    def process_prompts_from_file(self, file_path: str) -> List[str]:
        """Load initial prompts from file"""
        with open(file_path, 'r') as f:
            prompts = [line.strip() for line in f if line.strip()]
        return prompts
    
    def list_sessions(self):
        """List all saved sessions"""
        return SessionManager.list_sessions()
    
    def display_session(self, session_id: str):
        """Display a specific session"""
        if not self.load_session(session_id):
            return None
        return self.current_session
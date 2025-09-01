import ollama
import threading
from queue import Queue
from typing import List, Dict, Tuple, Optional

class OllamaInterface:
    """Handles communication with local Ollama models"""
    
    def __init__(self, model_name: str):
        self.model_name = model_name
    
    def _call_llm(self, messages: List[Dict], max_retries: int = None) -> str:
        """Internal LLM call with timeout and retries"""
        from policeqa.config import Config
        
        if max_retries is None:
            max_retries = Config.MAX_RETRIES

        result_queue = Queue()
        
        def worker():
            try:
                response = ollama.chat(
                    model=self.model_name,
                    messages=messages
                )
                result_queue.put(response['message']['content'])
            except Exception as e:
                result_queue.put(e)
        
        for attempt in range(max_retries):
            thread = threading.Thread(target=worker)
            thread.start()
            thread.join(timeout=Config.TIMEOUT_SECONDS)

            if not thread.is_alive():
                result = result_queue.get()
                if isinstance(result, Exception):
                    # Handle model not found errors specifically
                    if "model" in str(result).lower() and "not found" in str(result).lower():
                        print(f"Model {self.model_name} not found. Attempting to pull...")
                        try:
                            ollama.pull(self.model_name)
                            print(f"Model {self.model_name} pulled successfully. Retrying...")
                            # Retry the call after pulling
                            return self._call_llm(messages, max_retries - attempt)
                        except Exception as pull_error:
                            raise Exception(f"Failed to pull model {self.model_name}: {str(pull_error)}")
                    else:
                        raise result
                return result
            
            print(f"LLM call timed out (attempt {attempt + 1}/{max_retries})")
        
        raise TimeoutError(f"LLM call stalled after maximum retries with model {self.model_name}")
    
    def generate_clarification(self, context: List[Dict]) -> str:
        """Generate next clarification question"""
        system_message = {
            "role": "system",
            "content": "You are an AI assistant that helps users refine their prompts. Based on the conversation, generate the next most important clarification question to improve the prompt. Respond with only the question text."
        }
        messages = [system_message] + context
        return self._call_llm(messages)
    
    def generate_refined_prompts(self, context: List[Dict]) -> Tuple[str, str]:
        """Generate final system and user prompts"""
        system_message = {
            "role": "system",
            "content": """You are an expert prompt engineer. Based on the conversation, create a refined system prompt and user prompt that incorporates all clarifications.
Format your response exactly as:
SYSTEM: [system prompt]
USER: [user prompt]"""
        }
        messages = [system_message] + context
        response = self._call_llm(messages)
        return self._parse_refined_prompts(response)
    
    def get_response(self, system_prompt: str, user_prompt: str) -> str:
        """Get response from LLM using system and user prompts"""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        return self._call_llm(messages)
    
    def _parse_refined_prompts(self, response: str) -> Tuple[str, str]:
        """Parse LLM response into system and user prompts"""
        system_prompt = ""
        user_prompt = ""
        
        for line in response.split('\n'):
            if line.startswith("SYSTEM:"):
                system_prompt = line.replace("SYSTEM:", "").strip()
            elif line.startswith("USER:"):
                user_prompt = line.replace("USER:", "").strip()
        
        return system_prompt, user_prompt
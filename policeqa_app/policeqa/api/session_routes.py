from flask import jsonify, request
from policeqa.models.prompt_refiner import PromptRefiner
import time

# Global refiner instance
refiner = PromptRefiner()

# Dictionary to track last request time per session
last_request_time = {}

def register_session_routes(app):
    @app.route('/api/session/<session_id>/next_question')
    def next_question(session_id):
        # Check if too many requests in a short time
        current_time = time.time()
        cooldown_period = 0.5  # Reduced from 1.0 to 0.5 seconds
        
        if session_id in last_request_time and current_time - last_request_time[session_id] < cooldown_period:
            return jsonify({"error": "Too many requests. Please wait."}), 429
        
        last_request_time[session_id] = current_time
        
        if not refiner.load_session(session_id):
            return jsonify({"error": "Session not found"}), 404
        
        # Check if session is already processing
        if refiner.session_state.is_processing():
            return jsonify({"error": "Session is already processing a request"}), 429
        
        # Mark session as processing
        refiner.session_state.set_processing(True)
        
        try:
            question = refiner.get_next_clarification()
            if question is None:
                # No more questions, all prompts processed
                refiner.session_state.complete_session()
                return jsonify({"status": "complete"})
            
            return jsonify({"question": question})
        finally:
            # Mark session as not processing
            refiner.session_state.set_processing(False)
    
    @app.route('/api/session/<session_id>/submit_answer', methods=['POST'])
    def submit_answer(session_id):
        # Check if too many requests in a short time
        current_time = time.time()
        cooldown_period = 0.5  # Reduced from 1.0 to 0.5 seconds
        
        if session_id in last_request_time and current_time - last_request_time[session_id] < cooldown_period:
            return jsonify({"error": "Too many requests. Please wait."}), 429
        
        last_request_time[session_id] = current_time
        
        if not refiner.load_session(session_id):
            return jsonify({"error": "Session not found"}), 404
        
        # Check if session is already processing
        if refiner.session_state.is_processing():
            return jsonify({"error": "Session is already processing a request"}), 429
        
        # Mark session as processing
        refiner.session_state.set_processing(True)
        
        try:
            data = request.get_json()
            answer = data.get('answer')
            
            if not answer:
                return jsonify({"error": "No answer provided"}), 400
            
            result = refiner.submit_answer(answer)
            return jsonify(result)
        finally:
            # Mark session as not processing
            refiner.session_state.set_processing(False)
    
    @app.route('/api/session/<session_id>/get_response')
    def get_response(session_id):
        # Check if too many requests in a short time
        current_time = time.time()
        cooldown_period = 0.5  # Reduced from 1.0 to 0.5 seconds
        
        if session_id in last_request_time and current_time - last_request_time[session_id] < cooldown_period:
            return jsonify({"error": "Too many requests. Please wait."}), 429
        
        last_request_time[session_id] = current_time
        
        if not refiner.load_session(session_id):
            return jsonify({"error": "Session not found"}), 404
        
        # Check if session is already processing
        if refiner.session_state.is_processing():
            return jsonify({"error": "Session is already processing a request"}), 429
        
        # Mark session as processing
        refiner.session_state.set_processing(True)
        
        try:
            response = refiner.get_response()
            return jsonify({"response": response})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        finally:
            # Mark session as not processing
            refiner.session_state.set_processing(False)
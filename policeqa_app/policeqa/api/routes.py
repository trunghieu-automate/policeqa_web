from flask import jsonify, request, flash, redirect, url_for, render_template
from policeqa.models.prompt_refiner import PromptRefiner
from policeqa.config import Config
import os

# Global refiner instance
refiner = PromptRefiner()

def register_routes(app):
    @app.route('/')
    def index():
        """Home page with options to start a new session or load an existing one"""
        return render_template('index.html')
    
    @app.route('/new_session', methods=['GET', 'POST'])
    def new_session():
        """Create a new session"""
        if request.method == 'POST':
            prompt = request.form.get('prompt')
            file = request.files.get('file')
            model = request.form.get('model', Config.DEFAULT_MODEL)

            # Update model for this session
            refiner.llm.model_name = model
            
            if file and file.filename:
                # Save uploaded file and process
                filename = file.filename
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                file.save(file_path)
                
                try:
                    initial_prompts = refiner.process_prompts_from_file(file_path)
                    session_id = refiner.start_new_session(initial_prompts)
                    from policeqa.services.session_manager import SessionManager
                    SessionManager.save_session(session_id, refiner.current_session)
                    return redirect(url_for('session', session_id=session_id))
                except Exception as e:
                    flash(f"Error processing file: {str(e)}", "error")
            
            elif prompt:
                # Use single prompt
                session_id = refiner.start_new_session([prompt])
                from policeqa.services.session_manager import SessionManager
                SessionManager.save_session(session_id, refiner.current_session)
                return redirect(url_for('session', session_id=session_id))
            
            else:
                flash("Please enter a prompt or upload a file", "error")
        
        return render_template('new_session.html')
    
    @app.route('/session/<session_id>')
    def session(session_id):
        """View and interact with a session"""
        if not refiner.load_session(session_id):
            flash("Session not found", "error")
            return redirect(url_for('index'))
        
        from policeqa.config import Config
        return render_template('session.html', session=refiner.current_session, max_rounds=Config.MAX_CLARIFICATION_ROUNDS)

    @app.route('/sessions')
    def list_sessions():
        """List all saved sessions"""
        sessions = refiner.list_sessions()
        return render_template('sessions.html', sessions=sessions)
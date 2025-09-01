from flask import Flask
from policeqa.config import Config
from policeqa.api.routes import register_routes
from policeqa.api.session_routes import register_session_routes
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Register routes
    register_routes(app)
    register_session_routes(app)
    
    return app
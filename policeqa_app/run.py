import argparse
from policeqa.app import create_app
from policeqa.config import Config

def main():
    parser = argparse.ArgumentParser(description="PoliceQA Web UI")
    parser.add_argument("--port", type=int, default=5000, help="Port to run the web server on")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host to bind the web server to")
    parser.add_argument("--debug", action="store_true", help="Run in debug mode")
    
    args = parser.parse_args()
    
    app = create_app(Config)
    
    print(f"Starting PoliceQA Web UI on http://{args.host}:{args.port}")
    app.run(host=args.host, port=args.port, debug=args.debug)

if __name__ == '__main__':
    main()
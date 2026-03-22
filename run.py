"""
Quick start script for SymptoCure
Runs the Flask app without debug auto-reload
"""
import os
os.environ['FLASK_ENV'] = 'development'

from app import app

if __name__ == '__main__':
    print("="*60)
    print("SymptoCure - Starting Application")
    print("="*60)
    print("Access at: http://127.0.0.1:5001")
    print("="*60)
    app.run(host='0.0.0.0', port=5001, debug=False, use_reloader=False)

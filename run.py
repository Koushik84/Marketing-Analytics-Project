
"""
Quick launcher for Google Merchandise Store Retention Dashboard (Streamlit)
Usage:
    python run.py
"""

import sys
import subprocess
import os
import webbrowser
import threading
import time

def open_browser():
    time.sleep(1.5)
    try:
        webbrowser.open("http://localhost:8501")
    except Exception:
        pass

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    app_path = os.path.join(script_dir, "app.py")
    if not os.path.exists(app_path):
        app_path = os.path.join(script_dir, "src", "app.py")
    
    if not os.path.exists(app_path):
        print(f"Error: Could not find app.py at {app_path}")
        sys.exit(1)
        
    print("=" * 65)
    print("🚀 Launching Google Merchandise Store Streamlit Dashboard...")
    print(f"📂 App File: {app_path}")
    print("🌐 Direct URL: http://localhost:8501")
    print("=" * 65)
    print("Opening web browser directly...\n")
    
    # Start thread to trigger browser directly
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run streamlit
    cmd = [
        sys.executable,
        "-m", "streamlit", "run", app_path,
        "--server.port=8501",
        "--server.headless=true",
        "--browser.serverAddress=localhost"
    ]
    
    try:
        subprocess.run(cmd, cwd=script_dir)
    except KeyboardInterrupt:
        print("\n🛑 Streamlit dashboard stopped.")

if __name__ == "__main__":
    main()

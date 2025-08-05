import subprocess
import os
import sys
import webbrowser
import time

def main():
    # Resolve path to fashion_dash.py
    base_dir = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, 'frozen', False) else __file__))
    script_path = os.path.join(base_dir, "fashion_dash.py")

    # Launch Streamlit
    try:
        subprocess.Popen(f"streamlit run \"{script_path}\"", shell=True)

        # Wait for server to start
        time.sleep(4)

        # Open browser
        webbrowser.open("http://localhost:8501")

    except Exception as e:
        print("❌ Failed to launch Streamlit app:", e)
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()

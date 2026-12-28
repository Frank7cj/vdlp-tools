
import sys
import os

# Add src to path
sys.path.append(os.path.abspath("src"))

from logic.pdf_engine import PDFEngine

def test_gs():
    engine = PDFEngine()
    gs_exe = engine._find_gs_executable()
    print(f"GS Executable: {gs_exe}")
    
    if not gs_exe:
        print("GS not found!")
        return

    # Create a dummy PDF if possible, or use one if exists
    # Actually, I'll just check if it can run GS
    import subprocess
    try:
        res = subprocess.run([gs_exe, "--version"], capture_output=True, text=True)
        print(f"GS Version: {res.stdout.strip()}")
    except Exception as e:
        print(f"Error running GS: {e}")

if __name__ == "__main__":
    test_gs()

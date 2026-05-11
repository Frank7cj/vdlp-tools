"""
build_exe.py - Build script for creating a Windows executable with PyInstaller
"""
import PyInstaller.__main__
import os

def build():
    """
    Main function to run PyInstaller with specific configurations.
    """
    # Paths for icon and entry point
    icon_path = os.path.join("assets", "logo.ico")
    main_script = os.path.join("src", "main.py")

    # Command-line arguments for PyInstaller
    args = [
        main_script,
        "--onefile",
        "--windowed",
        f"--icon={icon_path}",
        "--name=Docu-Profe",
        "--add-data=assets;assets",
        "--add-data=bin/gs;bin/gs",
        "--clean"
    ]

    print(f"Building executable for {main_script} using PyInstaller...")
    PyInstaller.__main__.run(args)

if __name__ == "__main__":
    build()

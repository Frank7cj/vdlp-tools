"""
build_exe.py - Build script for creating a Windows executable with PyInstaller
"""
import PyInstaller.__main__
import os

def build():
    """
    Main function to run PyInstaller with specific configurations.
    """
    # Resolve paths relative to this script so imports and assets are found
    # regardless of the caller's current working directory.
    project_dir = os.path.dirname(os.path.abspath(__file__))
    source_dir = os.path.join(project_dir, "src")
    icon_path = os.path.join(project_dir, "assets", "logo.ico")
    main_script = os.path.join(source_dir, "main.py")

    # Command-line arguments for PyInstaller
    args = [
        main_script,
        "--onefile",
        "--windowed",
        f"--paths={source_dir}",
        f"--icon={icon_path}",
        "--name=Docu-Profe",
        f"--add-data={os.path.join(project_dir, 'assets')};assets",
        f"--add-data={os.path.join(project_dir, 'bin', 'gs')};bin/gs",
        "--clean"
    ]

    print(f"Building executable for {main_script} using PyInstaller...")
    PyInstaller.__main__.run(args)

if __name__ == "__main__":
    build()

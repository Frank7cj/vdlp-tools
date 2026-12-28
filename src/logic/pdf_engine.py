"""
pdf_engine.py - Core PDF processing engine for the Docu-Profe App
"""
from PIL import Image, JpegImagePlugin, PdfImagePlugin
import os
import subprocess
import shutil
import sys

class PDFEngine:
    """
    Engine to handle PDF conversion and compression using Pillow or Ghostscript.
    """
    def __init__(self):
        """
        Initializes the PDFEngine with default options.
        """
        self.output_directory = "output"
        if not os.path.exists(self.output_directory):
            os.makedirs(self.output_directory)
        
        self.compression_levels = {
            "high": "/screen",
            "normal": "/ebook",
            "low": "/printer"
        }

    def _find_gs_executable(self):
        """
        Finds the Ghostscript executable in the internal bin/gs folder or system PATH.
        Prioritizes the internal bundle for portability.
        """
        # 1. Check for bundled Ghostscript in PyInstaller's _MEIPASS
        if hasattr(sys, '_MEIPASS'):
            bundle_gs_path = os.path.join(sys._MEIPASS, "bin", "gs", "bin", "gswin64c.exe")
            if os.path.exists(bundle_gs_path):
                return bundle_gs_path
        
        # 2. Check for local bin/gs folder relative to project root
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        local_gs_path = os.path.join(project_root, "bin", "gs", "bin", "gswin64c.exe")
        if os.path.exists(local_gs_path):
            return local_gs_path

        # 3. Fallback: Try common executable names in PATH
        for name in ['gswin64c', 'gswin32c', 'gs']:
            if shutil.which(name):
                return name
        
        # 4. Fallback: Try common installation paths on Windows
        common_paths = [
            r"C:\Program Files\gs",
            r"C:\Program Files (x86)\gs"
        ]
        if os.name == 'nt':
            for base_path in common_paths:
                if os.path.exists(base_path):
                    for version_dir in os.listdir(base_path):
                        bin_path = os.path.join(base_path, version_dir, "bin")
                        if os.path.exists(bin_path):
                            for exe in ['gswin64c.exe', 'gswin32c.exe']:
                                full_path = os.path.join(bin_path, exe)
                                if os.path.exists(full_path):
                                    return full_path
        return None

    def get_compressed_size(self, input_path, level="normal"):
        """
        Estimates the compressed size of a PDF by running Ghostscript to a temp file.
        Returns the size in bytes, or None if it fails.
        """
        if not os.path.exists(input_path):
            return None

        gs_exe = self._find_gs_executable()
        if not gs_exe:
            return None
            
        import tempfile
        temp_fd, temp_path = tempfile.mkstemp(suffix=".pdf")
        os.close(temp_fd) # Close the file descriptor, gs will overwrite it

        command = [
            gs_exe,
            "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.4",
            f"-dPDFSETTINGS={self.compression_levels.get(level, '/ebook')}",
            "-dNOPAUSE",
            "-dQUIET",
            "-dBATCH",
            f"-sOutputFile={temp_path}",
            input_path
        ]

        try:
            subprocess.run(command, check=True, capture_output=True, text=True)
            size = os.path.getsize(temp_path)
            return size
        except subprocess.CalledProcessError as e:
            print(f"Error estimating compressed size: {e}")
            print(f"GS Output: {e.output}")
            print(f"GS Error: {e.stderr}")
            return None
        except Exception as e:
            print(f"Unexpected error during size estimation: {e}")
            return None
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def compress_pdf(self, input_path, level="normal"):
        """
        Compresses a PDF file using Ghostscript. 
        If Ghostscript is not found, falls back to a simple copy.
        
        Args:
            input_path (str): The path to the input PDF file.
            level (str): The compression level ('high', 'normal', 'low').
        """
        if not os.path.exists(input_path):
            return False
            
        filename = os.path.basename(input_path)
        name, ext = os.path.splitext(filename)
        output_name = f"{name}_compressed{ext}"
        output_path = os.path.join(self.output_directory, output_name)
        
        gs_exe = self._find_gs_executable()
        if not gs_exe:
            print("Ghostscript not found. Falling back to simple copy.")
            shutil.copy2(input_path, output_path)
            return True

        command = [
            gs_exe,
            "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.4",
            f"-dPDFSETTINGS={self.compression_levels.get(level, '/ebook')}",
            "-dNOPAUSE",
            "-dQUIET",
            "-dBATCH",
            f"-sOutputFile={output_path}",
            input_path
        ]

        try:
            subprocess.run(command, check=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error compressing PDF with Ghostscript: {e}")
            # Fallback to copy if compression fails
            shutil.copy2(input_path, output_path)
            return True

    def convert_images_to_pdf(self, image_data, output_name):
        """
        Converts a list of images (with rotation data) to a single PDF.
        
        Args:
            image_data (list): List of (file_path, rotation_angle) tuples.
            output_name (str): The name for the output PDF.
        """
        if not image_data:
            return False
        
        output_path = os.path.join(self.output_directory, output_name)
        images = []
        try:
            for path, rotation in image_data:
                try:
                    with Image.open(path) as source:
                        img = source.convert('RGB')

                    # Apply Rotation (Pillow rotates CCW, so use -rotation for CW)
                    if rotation != 0:
                        rotated = img.rotate(-rotation, expand=True)
                        img.close()
                        img = rotated

                    images.append(img)
                except Exception as e:
                    print(f"Error loading image {path}: {e}")

            # Save first image and append the rest
            if images:
                images[0].save(output_path, save_all=True, append_images=images[1:])
                return True
            return False
        finally:
            for img in images:
                img.close()


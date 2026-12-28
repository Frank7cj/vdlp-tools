# Docu-Profe - Document Management & PDF Processor

A professional tool for school administrators and teachers to manage documents, compress PDFs, and perform batch file operations.

## Features

- **PDF Compression**: Reduce the size of your scanned documents without losing quality.
- **Batch Renaming**: Rename entire folders of files in seconds with customizable prefixes.
- **Image to PDF**: Convert scanned images into professional PDF portfolios.

## Practical Limits

- **No configured size or batch limit**: The app does not set a maximum file size,
   image dimension, PDF page count, or selected-file count. Available memory and
   disk space are the practical limits; converting many or very large images can
   use substantial memory.
- **PDF compression**: The picker accepts PDF files. High, Normal, and Low select
   Ghostscript presets; they do not guarantee a smaller result. If Ghostscript is
   unavailable or fails, the current implementation may copy the original PDF
   unchanged. Outputs are written to `output` under the app's current working
   directory. Files with the same base name can target the same output name.
- **Image to PDF**: The picker accepts PNG, JPG/JPEG, BMP, and TIFF/TIF. Image
   transparency is discarded, and multi-frame files are converted from their
   first frame only. Large batches may require substantial memory.
- **Rename files**: Selected files are renamed in their original folders. A
   destination name that already exists is skipped. Renaming has no undo, so
   test with copies first and use a prefix that is valid for the operating system.

## Project Structure

```text
docu-profe-app/
├── assets/                # Icons, images, and brand logo
│   └── logo.ico
├── src/
│   ├── main.py            # Application entry point
│   ├── gui/               # PyQt6 User Interface
│   │   ├── app_window.py  # Main application logic
│   │   └── components.py  # Custom UI elements
│   └── logic/             # Core processing engine
│       ├── pdf_engine.py  # PDF processing (Pillow / Ghostscript)
│       └── file_utils.py  # File management (Renaming, Sanitize)
├── tests/                 # Placeholder for unit tests
├── requirements.txt       # Project dependencies
├── build_exe.py           # Executable build configuration
└── README.md
```

## Getting Started

1. **Create a virtual environment and install dependencies** (Windows):
   ```bash
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. **Run Application**:
   ```bash
   .\.venv\Scripts\python.exe src/main.py
   ```

3. **Build Executable**:
   ```bash
   .\.venv\Scripts\python.exe build_exe.py
   ```

Use the virtual-environment interpreter for all three commands so the app,
PyInstaller, and its GUI/PDF dependencies come from the same Python install.

## Requirements

- Python 3.9+
- PyQt6
- Pillow
- [Optional] Ghostscript for advanced PDF compression

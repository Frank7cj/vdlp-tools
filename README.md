# Docu-Profe - Document Management & PDF Processor

A professional tool for school administrators and teachers to manage documents, compress PDFs, and perform batch file operations.

## Features

- **PDF Compression**: Reduce the size of your scanned documents without losing quality.
- **Batch Renaming**: Rename entire folders of files in seconds with customizable prefixes.
- **Image to PDF**: Convert scanned images into professional PDF portfolios.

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

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Application**:
   ```bash
   python src/main.py
   ```

3. **Build Executable**:
   ```bash
   python build_exe.py
   ```

## Requirements

- Python 3.9+
- PyQt6
- Pillow
- [Optional] Ghostscript for advanced PDF compression

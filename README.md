# Merge PDF Tool - Toolverse

A modern, advanced, and responsive Flask-based web application for merging multiple PDF files into a single PDF. Built with Python and PyMuPDF.

## Features

- ✅ Merge multiple PDF files into one
- ✅ Drag and drop file reordering
- ✅ Modern, responsive UI matching Toolverse design
- ✅ Secure file handling
- ✅ RESTful API endpoints
- ✅ Preserves PDF quality

## Requirements

- Python 3.8+
- PyMuPDF (fitz)
- Flask

## Quick Start

### Local Development

1. Create virtual environment (optional but recommended):
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
# OR
source venv/bin/activate  # On macOS/Linux
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

The service will be available at `http://localhost:5000`

## API Endpoints

### POST /merge
Merge multiple PDF files into one.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: 
  - `files`: Multiple PDF files
  - `order`: Optional comma-separated order indices

**Response:**
- Success (200): Merged PDF file download
- Error (400/500): JSON error message

### GET /health
Check service health and PDF library availability.

**Response:**
```json
{
  "status": "OK",
  "service": "Merge PDF Tool",
  "pdf_library_available": true,
  "timestamp": "2024-01-01T00:00:00.000000"
}
```

### GET /info
Get service information and available endpoints.

## Usage Examples

### Merge PDFs
1. Upload multiple PDF files
2. Drag files to reorder them
3. Click "Merge PDFs"
4. Download the merged PDF

## Configuration

- Maximum total file size: 100MB (configurable in `app.py`)
- Upload folder: `uploads/`
- Output folder: `outputs/`

## File Structure

```
merge pdf/
├── app.py                 # Flask application
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── templates/
│   └── index.html         # Main UI template
└── static/
    ├── css/
    │   └── style.css      # Custom styles
    └── js/
        └── script.js      # Frontend JavaScript
```

## Notes

- All uploaded files are automatically cleaned up after processing
- PDFs are merged in the order they appear in the file list
- The tool preserves PDF quality and formatting
- Maximum total file size is 100MB by default

## License

Part of the Toolverse suite of tools.




"""
Merge PDF Tool - Flask Backend
Merges multiple PDF files into a single PDF using PyMuPDF
"""

import os
import logging
import tempfile
import shutil
from flask import Flask, request, jsonify, send_file, render_template, Response
from werkzeug.utils import secure_filename
from datetime import datetime
import uuid
import time

try:
    import fitz  # PyMuPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size (for multiple files)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf'}

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)


def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def merge_pdfs(input_paths, output_path, order=None):
    """
    Merge multiple PDF files into a single PDF.
    
    Args:
        input_paths: List of paths to input PDF files
        output_path: Path to save the merged PDF
        order: Optional list of indices specifying the order (if None, use input order)
    
    Returns:
        (success, error_message_or_none)
    """
    try:
        if not input_paths:
            return False, "No PDF files provided"
        
        # Use specified order or default order
        if order:
            try:
                ordered_paths = [input_paths[i] for i in order if 0 <= i < len(input_paths)]
            except (IndexError, TypeError):
                ordered_paths = input_paths
        else:
            ordered_paths = input_paths
        
        # Create new PDF document
        merged_doc = fitz.open()
        
        # Merge each PDF
        for pdf_path in ordered_paths:
            if not os.path.exists(pdf_path):
                logger.warning(f"PDF file not found: {pdf_path}")
                continue
            
            try:
                pdf_doc = fitz.open(pdf_path)
                # Insert all pages from this PDF
                merged_doc.insert_pdf(pdf_doc)
                pdf_doc.close()
            except Exception as e:
                logger.error(f"Error merging PDF {pdf_path}: {str(e)}")
                continue
        
        if len(merged_doc) == 0:
            merged_doc.close()
            return False, "No pages were merged"
        
        # Save merged PDF
        merged_doc.save(output_path, incremental=False, encryption=fitz.PDF_ENCRYPT_NONE)
        merged_doc.close()
        
        # Verify PDF is valid
        try:
            verify_doc = fitz.open(output_path)
            if len(verify_doc) == 0:
                verify_doc.close()
                return False, "Merged PDF has no pages"
            verify_doc.close()
        except Exception as e:
            logger.error(f"PDF validation failed: {str(e)}")
            return False, f"PDF validation failed: {str(e)}"
        
        return True, None
        
    except Exception as e:
        logger.error(f"Merge error: {str(e)}")
        return False, f"Merge error: {str(e)}"


@app.route('/', methods=['GET'])
def home():
    return render_template('index.html')


@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'OK',
        'service': 'Merge PDF Tool',
        'pdf_library_available': PDF_AVAILABLE,
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/info', methods=['GET'])
def info():
    return jsonify({
        'service': 'Merge PDF Tool',
        'version': '1.0.0',
        'supported_formats': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': app.config['MAX_CONTENT_LENGTH'] // (1024 * 1024),
        'pdf_library_available': PDF_AVAILABLE,
        'endpoints': {
            'merge': 'POST /merge - Merge PDF files',
            'health': 'GET /health - Health check',
            'info': 'GET /info - Service information'
        }
    })


@app.route('/merge', methods=['POST'])
def merge_files():
    """Merge multiple PDF files into one."""
    try:
        if 'files' not in request.files:
            logger.warning("No files uploaded")
            return jsonify({'error': 'No files uploaded'}), 400

        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            logger.warning("No files selected")
            return jsonify({'error': 'No files selected'}), 400

        if not PDF_AVAILABLE:
            return jsonify({'error': 'PDF library not available. Please install PyMuPDF.'}), 500

        # Get merge order if provided
        order_str = request.form.get('order', '')
        order = None
        if order_str:
            try:
                order = [int(x) for x in order_str.split(',') if x.strip()]
            except ValueError:
                pass

        # Save uploaded files
        temp_dir = tempfile.mkdtemp()
        input_paths = []
        file_info = []

        try:
            for idx, file in enumerate(files):
                if file.filename == '':
                    continue
                
                if not allowed_file(file.filename):
                    logger.warning(f"Invalid file type: {file.filename}")
                    continue

                filename = secure_filename(file.filename)
                unique_id = str(uuid.uuid4())[:8]
                filename = f"{unique_id}_{filename}"
                upload_path = os.path.join(temp_dir, filename)
                file.save(upload_path)
                
                # Verify it's a valid PDF
                try:
                    test_doc = fitz.open(upload_path)
                    page_count = len(test_doc)
                    test_doc.close()
                    
                    if page_count > 0:
                        input_paths.append(upload_path)
                        file_info.append({
                            'index': len(input_paths) - 1,
                            'filename': file.filename,
                            'pages': page_count,
                            'size': os.path.getsize(upload_path)
                        })
                    else:
                        logger.warning(f"PDF has no pages: {file.filename}")
                except Exception as e:
                    logger.error(f"Invalid PDF file {file.filename}: {str(e)}")
                    continue

            if not input_paths:
                return jsonify({'error': 'No valid PDF files were uploaded'}), 400

            # Create output file
            base_name = "merged"
            if file_info:
                base_name = os.path.splitext(file_info[0]['filename'])[0]
            output_filename = f"{base_name}_merged.pdf"
            output_path = os.path.join(temp_dir, output_filename)

            # Merge PDFs
            success, error_msg = merge_pdfs(input_paths, output_path, order)
            
            if success:
                # Verify output file
                if not os.path.exists(output_path):
                    return jsonify({'error': 'Merged file was not created'}), 500
                
                file_size = os.path.getsize(output_path)
                if file_size == 0:
                    return jsonify({'error': 'Merged file is empty'}), 500
                
                # Verify PDF is valid before sending
                try:
                    verify_doc = fitz.open(output_path)
                    if len(verify_doc) == 0:
                        verify_doc.close()
                        return jsonify({'error': 'Merged PDF is invalid'}), 500
                    verify_doc.close()
                except Exception as e:
                    logger.error(f"PDF validation failed: {str(e)}")
                    return jsonify({'error': 'Merged PDF is corrupted'}), 500
                
                # Read file as binary and send it
                try:
                    with open(output_path, 'rb') as f:
                        file_data = f.read()
                    
                    # Verify we read the correct amount
                    if len(file_data) != file_size:
                        return jsonify({'error': 'File read error'}), 500
                    
                    # Verify PDF header
                    if not file_data.startswith(b'%PDF'):
                        return jsonify({'error': 'Invalid PDF file format'}), 500
                    
                    response = Response(
                        file_data,
                        mimetype='application/pdf',
                        headers={
                            'Content-Disposition': f'attachment; filename="{output_filename}"',
                            'Content-Length': str(file_size),
                            'Content-Type': 'application/pdf'
                        }
                    )
                    return response
                except Exception as e:
                    logger.error(f"Error reading file: {str(e)}")
                    return jsonify({'error': 'Failed to read merged file'}), 500
            else:
                return jsonify({'error': error_msg or 'Failed to merge PDFs'}), 500

        finally:
            # Cleanup temp directory
            try:
                if os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir)
            except Exception as e:
                logger.error(f"Cleanup error: {str(e)}")

    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({'error': 'An unexpected error occurred. Please try again.'}), 500


@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum total size is 100MB.'}), 413


@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Internal server error: {str(e)}")
    return jsonify({'error': 'Internal server error. Please try again.'}), 500


if __name__ == '__main__':
    logger.info("Starting Merge PDF Tool service")
    if not PDF_AVAILABLE:
        logger.warning("PyMuPDF not available. Please install it: pip install PyMuPDF")
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)




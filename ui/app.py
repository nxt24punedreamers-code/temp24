import io
import os
from datetime import datetime

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS

from backend.services.exporter import FORMATS, blocks_from_json, build_blocks, export as export_blocks, slugify
from data.mock_data import get_mock_pitch_pack, SAMPLE_RFPS

app = Flask(__name__)
CORS(app)

app.config['JSON_SORT_KEYS'] = False
MAX_UPLOAD_MB = 15
app.config['MAX_CONTENT_LENGTH'] = MAX_UPLOAD_MB * 1024 * 1024

TEXT_EXTENSIONS = {'.txt', '.md', '.csv', '.json'}
EXTRACTABLE_EXTENSIONS = TEXT_EXTENSIONS | {'.pdf', '.docx'}
ALLOWED_EXTENSIONS = EXTRACTABLE_EXTENSIONS | {'.pptx', '.xlsx', '.png', '.jpg', '.jpeg'}
MAX_TEXT_CHARS = 200_000


def extract_text(ext, data):
    """Return (text, page_count) for supported formats."""
    if ext == '.pdf':
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise ValueError('This PDF is password-protected.')
        pages = [(page.extract_text() or '') for page in reader.pages]
        return '\n\n'.join(pages).strip(), len(pages)
    if ext == '.docx':
        from docx import Document
        doc = Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                parts.append(' | '.join(cell.text for cell in row.cells))
        return '\n'.join(parts).strip(), None
    return data.decode('utf-8', errors='replace').strip(), None


@app.route('/')
def index():
    return render_template('dashboard.html')


@app.route('/api/extract', methods=['POST'])
def extract_endpoint():
    """Extract plain text from an uploaded document (nothing is stored on disk)."""
    upload = request.files.get('file')
    if upload is None or not upload.filename:
        return jsonify({'error': 'No file received'}), 400

    ext = os.path.splitext(upload.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({'error': f"'{ext or 'this'}' files aren't supported. Try PDF, DOCX or TXT."}), 415

    data = upload.read()
    result = {'filename': upload.filename, 'size': len(data), 'ext': ext,
              'extracted': False, 'text': '', 'pages': None, 'truncated': False}

    if ext not in EXTRACTABLE_EXTENSIONS:
        result['warning'] = 'Attached, but text preview is not available for this file type.'
        return jsonify(result), 200

    try:
        text, pages = extract_text(ext, data)
    except ValueError as err:
        return jsonify({'error': str(err)}), 422
    except Exception:
        return jsonify({'error': "Couldn't read that file. Is it corrupted?"}), 422

    result.update(extracted=True, pages=pages, truncated=len(text) > MAX_TEXT_CHARS,
                  text=text[:MAX_TEXT_CHARS])
    if not text:
        result['warning'] = 'No selectable text found. If this is a scanned document, paste the text instead.'
    return jsonify(result), 200


@app.route('/api/analyze-rfp', methods=['POST'])
def analyze_rfp_endpoint():
    """Analyze RFP and generate pitch starter pack (currently canned demo data)."""
    try:
        data = request.get_json(silent=True) or {}
        rfp_text = data.get('rfp_text', '')

        if not rfp_text.strip():
            return jsonify({'error': 'RFP text is required'}), 400

        return jsonify(get_mock_pitch_pack()), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/edit', methods=['POST'])
def edit_endpoint():
    return jsonify({'error': 'Prompt-to-edit needs the LLM backend, which is not connected yet.'}), 501


@app.route('/api/export', methods=['POST'])
def export_endpoint():
    """Build a downloadable file from the (edited) document. Refuses unless a human approval is attached."""
    data = request.get_json(silent=True) or {}
    fmt = str(data.get('format', '')).lower()
    if fmt not in FORMATS:
        return jsonify({'error': f"Unknown format. Choose one of: {', '.join(FORMATS)}"}), 400

    approval = data.get('approval') if isinstance(data.get('approval'), dict) else {}
    if not str(approval.get('approved_by', '')).strip() or approval.get('confirmed') is not True:
        return jsonify({'error': 'A human must approve this document before it can be downloaded.'}), 403

    pack = data.get('pack') if isinstance(data.get('pack'), dict) else None
    try:
        if data.get('blocks') is not None:
            blocks = blocks_from_json(data['blocks'])
        elif pack and isinstance(pack.get('rfpAnalysis'), dict):
            blocks = build_blocks(pack)
        else:
            return jsonify({'error': 'Nothing to export'}), 400
    except ValueError as err:
        return jsonify({'error': str(err)}), 400

    try:
        payload, mimetype, ext = export_blocks(blocks, approval, fmt, pack)
    except Exception:
        app.logger.exception('Export failed (%s)', fmt)
        return jsonify({'error': f"Couldn't build the {fmt.upper()} file"}), 500

    title = next((v for k, v in blocks if k == 'title'), 'pitch-pack')
    return send_file(io.BytesIO(payload), mimetype=mimetype, as_attachment=True, download_name=f"{slugify(title)}.{ext}")


@app.route('/api/samples', methods=['GET'])
def get_samples():
    return jsonify({'samples': SAMPLE_RFPS}), 200


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()}), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(413)
def too_large(error):
    return jsonify({'error': f'File is too large (max {MAX_UPLOAD_MB} MB).'}), 413


@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Server error'}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000, host='127.0.0.1')

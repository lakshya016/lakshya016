#!/usr/bin/env python3
"""
AAY to MP3 Converter Web Service
Self-hosted converter for ZX Spectrum AY music files to MP3 format
"""

import os
import subprocess
import uuid
from pathlib import Path
from flask import Flask, render_template, request, send_file, jsonify, flash, redirect, url_for
from flask_httpauth import HTTPBasicAuth
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import shutil

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 10 * 1024 * 1024))  # 10MB default
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads')
app.config['OUTPUT_FOLDER'] = os.getenv('OUTPUT_FOLDER', 'output')

# Ensure folders exist
Path(app.config['UPLOAD_FOLDER']).mkdir(parents=True, exist_ok=True)
Path(app.config['OUTPUT_FOLDER']).mkdir(parents=True, exist_ok=True)

# Setup HTTP Basic Auth
auth = HTTPBasicAuth()

# User credentials from environment
users = {
    os.getenv('AUTH_USERNAME', 'admin'): generate_password_hash(os.getenv('AUTH_PASSWORD', 'changeme123'))
}

@auth.verify_password
def verify_password(username, password):
    """Verify username and password"""
    if username in users and check_password_hash(users.get(username), password):
        return username
    return None

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'ay', 'aay'}

def check_dependencies():
    """Check if required dependencies are installed"""
    dependencies = {'aylet': 'aylet', 'ffmpeg': 'ffmpeg'}
    missing = []

    for name, cmd in dependencies.items():
        if not shutil.which(cmd):
            missing.append(name)

    return missing

def convert_ay_to_mp3(ay_file_path, output_path):
    """
    Convert AY file to MP3
    Steps: AY -> WAV (using aylet) -> MP3 (using ffmpeg)
    """
    wav_path = output_path.with_suffix('.wav')

    try:
        # Step 1: Convert AY to WAV using aylet
        # aylet -w output.wav input.ay
        result = subprocess.run(
            ['aylet', '-w', str(wav_path), str(ay_file_path)],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode != 0:
            return False, f"aylet conversion failed: {result.stderr}"

        if not wav_path.exists():
            return False, "WAV file was not created"

        # Step 2: Convert WAV to MP3 using ffmpeg
        result = subprocess.run(
            ['ffmpeg', '-i', str(wav_path), '-codec:a', 'libmp3lame',
             '-qscale:a', '2', '-y', str(output_path)],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode != 0:
            return False, f"ffmpeg conversion failed: {result.stderr}"

        # Clean up WAV file
        if wav_path.exists():
            wav_path.unlink()

        if not output_path.exists():
            return False, "MP3 file was not created"

        return True, "Conversion successful"

    except subprocess.TimeoutExpired:
        return False, "Conversion timed out"
    except Exception as e:
        return False, f"Conversion error: {str(e)}"
    finally:
        # Cleanup temporary WAV file if it exists
        if wav_path.exists():
            try:
                wav_path.unlink()
            except:
                pass

@app.route('/')
@auth.login_required
def index():
    """Main page with upload form"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
@auth.login_required
def upload_file():
    """Handle file upload and conversion"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Only .ay and .aay files are allowed'}), 400

    try:
        # Generate unique filename
        unique_id = str(uuid.uuid4())
        original_name = secure_filename(file.filename)
        base_name = original_name.rsplit('.', 1)[0]

        # Save uploaded file
        upload_path = Path(app.config['UPLOAD_FOLDER']) / f"{unique_id}_{original_name}"
        file.save(upload_path)

        # Convert to MP3
        output_filename = f"{unique_id}_{base_name}.mp3"
        output_path = Path(app.config['OUTPUT_FOLDER']) / output_filename

        success, message = convert_ay_to_mp3(upload_path, output_path)

        # Clean up uploaded file
        upload_path.unlink()

        if success:
            return jsonify({
                'success': True,
                'message': message,
                'filename': output_filename,
                'download_url': url_for('download_file', filename=output_filename)
            })
        else:
            return jsonify({'error': message}), 500

    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/download/<filename>')
@auth.login_required
def download_file(filename):
    """Download converted MP3 file"""
    try:
        file_path = Path(app.config['OUTPUT_FOLDER']) / secure_filename(filename)

        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404

        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename.split('_', 1)[1] if '_' in filename else filename
        )
    except Exception as e:
        return jsonify({'error': f'Download error: {str(e)}'}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    missing_deps = check_dependencies()

    if missing_deps:
        return jsonify({
            'status': 'unhealthy',
            'missing_dependencies': missing_deps
        }), 503

    return jsonify({'status': 'healthy'})

@app.route('/cleanup', methods=['POST'])
@auth.login_required
def cleanup():
    """Clean up old files (admin only)"""
    try:
        # Clean output folder
        output_path = Path(app.config['OUTPUT_FOLDER'])
        files_deleted = 0

        for file in output_path.glob('*'):
            if file.is_file():
                file.unlink()
                files_deleted += 1

        return jsonify({
            'success': True,
            'files_deleted': files_deleted
        })
    except Exception as e:
        return jsonify({'error': f'Cleanup error: {str(e)}'}), 500

if __name__ == '__main__':
    # Check dependencies on startup
    missing = check_dependencies()
    if missing:
        print(f"WARNING: Missing dependencies: {', '.join(missing)}")
        print("Please install: sudo apt-get install aylet ffmpeg")

    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))

    app.run(host=host, port=port, debug=False)

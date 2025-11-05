#!/usr/bin/env python3
"""
Dual-Format Audio Converter Web Service
Self-hosted converter supporting:
- Audible Audiobooks (.aa, .aax, .aaxc) with DRM removal
- ZX Spectrum Chiptune (.ay, .aay) music files

For personal use only. Users must own all content they convert.
"""

import os
import subprocess
import uuid
import re
from pathlib import Path
from flask import Flask, render_template, request, send_file, jsonify, session, url_for
from flask_httpauth import HTTPBasicAuth
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import shutil

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
# Increased to 2GB for large audiobooks
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 2 * 1024 * 1024 * 1024))
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads')
app.config['OUTPUT_FOLDER'] = os.getenv('OUTPUT_FOLDER', 'output')

# Conversion timeouts (in seconds)
app.config['CHIPTUNE_TIMEOUT'] = int(os.getenv('CHIPTUNE_TIMEOUT', 120))
app.config['AUDIBLE_TIMEOUT'] = int(os.getenv('AUDIBLE_TIMEOUT', 3600))  # 1 hour for large audiobooks

# Ensure folders exist
Path(app.config['UPLOAD_FOLDER']).mkdir(parents=True, exist_ok=True)
Path(app.config['OUTPUT_FOLDER']).mkdir(parents=True, exist_ok=True)

# Setup HTTP Basic Auth
auth = HTTPBasicAuth()

# User credentials from environment
users = {
    os.getenv('AUTH_USERNAME', 'admin'): generate_password_hash(os.getenv('AUTH_PASSWORD', 'changeme123'))
}

# File type definitions
AUDIBLE_EXTENSIONS = {'aa', 'aax', 'aaxc'}
CHIPTUNE_EXTENSIONS = {'ay', 'aay'}
ALL_ALLOWED_EXTENSIONS = AUDIBLE_EXTENSIONS | CHIPTUNE_EXTENSIONS

@auth.verify_password
def verify_password(username, password):
    """Verify username and password"""
    if username in users and check_password_hash(users.get(username), password):
        return username
    return None

def get_file_type(filename):
    """
    Determine file type from extension
    Returns: 'audible', 'chiptune', or None
    """
    if '.' not in filename:
        return None

    ext = filename.rsplit('.', 1)[1].lower()

    if ext in AUDIBLE_EXTENSIONS:
        return 'audible'
    elif ext in CHIPTUNE_EXTENSIONS:
        return 'chiptune'
    else:
        return None

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALL_ALLOWED_EXTENSIONS

def validate_activation_bytes(activation_bytes):
    """
    Validate Audible activation bytes format
    Should be 8 hex characters (4 bytes)
    """
    if not activation_bytes:
        return False

    # Remove any spaces or formatting
    activation_bytes = activation_bytes.strip().replace(' ', '').replace('-', '')

    # Check if it's 8 hex characters
    return bool(re.match(r'^[0-9a-fA-F]{8}$', activation_bytes))

def check_dependencies():
    """Check if required dependencies are installed"""
    dependencies = {
        'ffmpeg': 'ffmpeg',
        'aylet': 'aylet'  # Only needed for chiptune
    }
    missing = []

    for name, cmd in dependencies.items():
        if not shutil.which(cmd):
            missing.append(name)

    return missing

def convert_chiptune_to_mp3(input_path, output_path):
    """
    Convert ZX Spectrum chiptune file to MP3
    Steps: AY/AAY -> WAV (using aylet) -> MP3 (using ffmpeg)

    Args:
        input_path: Path to .ay or .aay file
        output_path: Path for output .mp3 file

    Returns:
        tuple: (success: bool, message: str, file_size: int)
    """
    wav_path = output_path.with_suffix('.wav')

    try:
        # Step 1: Convert chiptune to WAV using aylet
        result = subprocess.run(
            ['aylet', '-w', str(wav_path), str(input_path)],
            capture_output=True,
            text=True,
            timeout=app.config['CHIPTUNE_TIMEOUT']
        )

        if result.returncode != 0:
            return False, f"Chiptune decoding failed: {result.stderr}", 0

        if not wav_path.exists():
            return False, "WAV file was not created by aylet", 0

        # Step 2: Convert WAV to MP3 using ffmpeg
        # Using VBR quality 2 (high quality ~190kbps)
        result = subprocess.run(
            ['ffmpeg', '-i', str(wav_path),
             '-codec:a', 'libmp3lame', '-qscale:a', '2',
             '-y', str(output_path)],
            capture_output=True,
            text=True,
            timeout=app.config['CHIPTUNE_TIMEOUT']
        )

        if result.returncode != 0:
            return False, f"MP3 encoding failed: {result.stderr}", 0

        # Clean up WAV file
        if wav_path.exists():
            wav_path.unlink()

        if not output_path.exists():
            return False, "MP3 file was not created", 0

        file_size = output_path.stat().st_size
        return True, "Chiptune conversion successful", file_size

    except subprocess.TimeoutExpired:
        return False, "Conversion timed out (chiptune files should convert quickly)", 0
    except Exception as e:
        return False, f"Chiptune conversion error: {str(e)}", 0
    finally:
        # Cleanup temporary WAV file
        if wav_path.exists():
            try:
                wav_path.unlink()
            except:
                pass

def convert_audible_to_mp3(input_path, output_path, activation_bytes=None):
    """
    Convert Audible audiobook to MP3
    Supports: .aa, .aax (with activation bytes), .aaxc (experimental)

    Args:
        input_path: Path to .aa, .aax, or .aaxc file
        output_path: Path for output .mp3 file
        activation_bytes: 8-character hex string for DRM decryption

    Returns:
        tuple: (success: bool, message: str, file_size: int)
    """
    file_ext = input_path.suffix.lower()

    try:
        # Build ffmpeg command based on file type
        cmd = ['ffmpeg', '-i', str(input_path)]

        # Add activation bytes for .aax files
        if file_ext == '.aax':
            if not activation_bytes:
                return False, "Activation bytes required for .aax files", 0

            if not validate_activation_bytes(activation_bytes):
                return False, "Invalid activation bytes format (should be 8 hex characters)", 0

            # Prepend activation bytes parameter
            cmd = ['ffmpeg', '-activation_bytes', activation_bytes.strip(),
                   '-i', str(input_path)]

        elif file_ext == '.aaxc':
            # AAXC requires different handling - may need voucher files
            # For now, try direct conversion (may fail without proper keys)
            return False, "AAXC format requires additional authentication files (experimental support only)", 0

        # Add MP3 encoding parameters
        # Using VBR quality 4 for audiobooks (~140kbps - good for speech)
        cmd.extend([
            '-vn',  # No video
            '-codec:a', 'libmp3lame',
            '-qscale:a', '4',  # VBR quality (0=best, 9=worst)
            '-y',  # Overwrite output
            str(output_path)
        ])

        # Execute conversion
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=app.config['AUDIBLE_TIMEOUT']
        )

        if result.returncode != 0:
            # Check for common errors
            if 'activation_bytes' in result.stderr.lower():
                return False, "Invalid activation bytes - please verify your Audible activation code", 0
            elif 'invalid data found' in result.stderr.lower():
                return False, "Invalid or corrupted Audible file", 0
            else:
                return False, f"Audible conversion failed: {result.stderr[:200]}", 0

        if not output_path.exists():
            return False, "MP3 file was not created", 0

        file_size = output_path.stat().st_size

        # Verify the output is valid
        if file_size < 1000:  # Less than 1KB is probably an error
            return False, "Output file is too small - conversion may have failed", 0

        return True, "Audible audiobook conversion successful", file_size

    except subprocess.TimeoutExpired:
        return False, "Conversion timed out - file may be too large or corrupted", 0
    except Exception as e:
        return False, f"Audible conversion error: {str(e)}", 0

def format_file_size(size_bytes):
    """Format file size in human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"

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
        return jsonify({'error': f'Invalid file type. Allowed: {", ".join(ALL_ALLOWED_EXTENSIONS)}'}), 400

    # Determine file type
    file_type = get_file_type(file.filename)
    if not file_type:
        return jsonify({'error': 'Could not determine file type'}), 400

    # Get activation bytes for Audible files
    activation_bytes = None
    if file_type == 'audible':
        activation_bytes = request.form.get('activation_bytes', '').strip()

        # Check if it's an .aax file that requires activation bytes
        if file.filename.lower().endswith('.aax') and not activation_bytes:
            return jsonify({'error': 'Activation bytes required for .aax files'}), 400

    try:
        # Generate unique filename
        unique_id = str(uuid.uuid4())
        original_name = secure_filename(file.filename)
        base_name = original_name.rsplit('.', 1)[0]

        # Save uploaded file
        upload_path = Path(app.config['UPLOAD_FOLDER']) / f"{unique_id}_{original_name}"
        file.save(upload_path)

        upload_size = upload_path.stat().st_size

        # Convert based on file type
        output_filename = f"{unique_id}_{base_name}.mp3"
        output_path = Path(app.config['OUTPUT_FOLDER']) / output_filename

        if file_type == 'chiptune':
            success, message, file_size = convert_chiptune_to_mp3(upload_path, output_path)
        elif file_type == 'audible':
            success, message, file_size = convert_audible_to_mp3(upload_path, output_path, activation_bytes)
        else:
            success, message, file_size = False, "Unknown file type", 0

        # Clean up uploaded file
        upload_path.unlink()

        if success:
            return jsonify({
                'success': True,
                'message': message,
                'filename': output_filename,
                'original_name': original_name,
                'file_type': file_type,
                'input_size': format_file_size(upload_size),
                'output_size': format_file_size(file_size),
                'download_url': url_for('download_file', filename=output_filename)
            })
        else:
            return jsonify({'error': message}), 500

    except Exception as e:
        # Clean up if file exists
        if 'upload_path' in locals() and upload_path.exists():
            try:
                upload_path.unlink()
            except:
                pass

        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/download/<filename>')
@auth.login_required
def download_file(filename):
    """Download converted MP3 file"""
    try:
        file_path = Path(app.config['OUTPUT_FOLDER']) / secure_filename(filename)

        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404

        # Extract original name (remove UUID prefix)
        download_name = filename.split('_', 1)[1] if '_' in filename else filename

        return send_file(
            file_path,
            as_attachment=True,
            download_name=download_name
        )
    except Exception as e:
        return jsonify({'error': f'Download error: {str(e)}'}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    missing_deps = check_dependencies()

    status_info = {
        'status': 'healthy' if not missing_deps else 'degraded',
        'supported_formats': {
            'audible': list(AUDIBLE_EXTENSIONS),
            'chiptune': list(CHIPTUNE_EXTENSIONS)
        },
        'max_upload_size': format_file_size(app.config['MAX_CONTENT_LENGTH']),
        'timeouts': {
            'chiptune': f"{app.config['CHIPTUNE_TIMEOUT']}s",
            'audible': f"{app.config['AUDIBLE_TIMEOUT']}s"
        }
    }

    if missing_deps:
        status_info['missing_dependencies'] = missing_deps
        status_info['warnings'] = []

        if 'ffmpeg' in missing_deps:
            status_info['warnings'].append('ffmpeg required for all conversions')
        if 'aylet' in missing_deps:
            status_info['warnings'].append('aylet required for chiptune conversions')

        return jsonify(status_info), 503

    return jsonify(status_info)

@app.route('/cleanup', methods=['POST'])
@auth.login_required
def cleanup():
    """Clean up old files (admin only)"""
    try:
        # Clean output folder
        output_path = Path(app.config['OUTPUT_FOLDER'])
        upload_path = Path(app.config['UPLOAD_FOLDER'])

        files_deleted = 0
        size_freed = 0

        # Clean output files
        for file in output_path.glob('*'):
            if file.is_file():
                size_freed += file.stat().st_size
                file.unlink()
                files_deleted += 1

        # Clean any leftover uploads
        for file in upload_path.glob('*'):
            if file.is_file():
                size_freed += file.stat().st_size
                file.unlink()
                files_deleted += 1

        return jsonify({
            'success': True,
            'files_deleted': files_deleted,
            'space_freed': format_file_size(size_freed)
        })
    except Exception as e:
        return jsonify({'error': f'Cleanup error: {str(e)}'}), 500

if __name__ == '__main__':
    # Check dependencies on startup
    missing = check_dependencies()
    if missing:
        print(f"⚠️  WARNING: Missing dependencies: {', '.join(missing)}")
        if 'ffmpeg' in missing:
            print("   ffmpeg is REQUIRED for all conversions")
        if 'aylet' in missing:
            print("   aylet is required for chiptune (.ay, .aay) conversions")
        print("\n   Install with: sudo apt-get install ffmpeg aylet")
    else:
        print("✅ All dependencies found")

    print("\n🎵 Dual-Format Audio Converter")
    print(f"   Supported: Audible ({', '.join(AUDIBLE_EXTENSIONS)}) + Chiptune ({', '.join(CHIPTUNE_EXTENSIONS)})")
    print(f"   Max upload: {format_file_size(app.config['MAX_CONTENT_LENGTH'])}")
    print(f"   For personal use only - respect content creators' rights\n")

    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))

    app.run(host=host, port=port, debug=False)

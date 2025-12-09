import hashlib
import os
from flask import jsonify, request, url_for, send_file
from werkzeug.datastructures import FileStorage
from ..database.models import User
from .config import api_bp

# Use absolute path from the app directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # app/
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
MAX_SIZE = 5 * 1024 * 1024  # 5 MiB
ALLOWED_EXTENSIONS = {'.jpeg', '.jpg', '.png', '.webp'}

# --- Helper functions ------------------------------------------------------
def enforce_size(file: FileStorage) -> bool:
    file.stream.seek(0, os.SEEK_END)
    size = file.stream.tell()
    file.stream.seek(0)
    return size <= MAX_SIZE

def allowed_file(filename: str) -> bool:
    _, ext = os.path.splitext(filename.lower())
    return ext in ALLOWED_EXTENSIONS

def extension_to_mime(ext: str) -> str:
    mapping = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp'
    }
    return mapping.get(ext.lower(), 'application/octet-stream')

# --- Upload endpoint --------------------------------------------------------
@api_bp.route('/photos', methods=['POST'])
def upload_photo():
    user_email = request.headers.get('X-User-Email')
    user = User.query.filter_by(email=user_email, is_deleted=False).first()
    if not user_email or not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401

    if "file" not in request.files:
        return jsonify({'error': "Bad request: missing form field 'file'"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "Bad request: empty filename"}), 400

    if not enforce_size(file):
        return jsonify({'error': "Payload too large: max 5 MiB"}), 413

    if not allowed_file(file.filename):
        return jsonify({"error": "Unsupported file type: only JPEG, PNG, WEBP"}), 415

    # --- Read file bytes and hash for deduplication ------------------------
    file_bytes = file.read()
    digest = hashlib.sha256(file_bytes).hexdigest()
    _, ext = os.path.splitext(file.filename.lower())

    # --- Build filename with user email and hash ----------------------------
    filename = f"{user_email}-{digest}{ext}"

    # --- Save the file ------------------------------------------------------
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        with open(path, "wb") as f:
            f.write(file_bytes)

    file.stream.seek(0)

    # --- Build URL and return JSON ------------------------------------------
    absolute_url = url_for("api.get_photo", photo_id=filename, _external=True)
    mime_type = extension_to_mime(ext)

    response = jsonify({
        "url": absolute_url,
        "mime_type": mime_type
    })
    response.status_code = 201
    response.headers["Location"] = absolute_url
    return response

# --- Get photo endpoint -----------------------------------------------------
@api_bp.route('/photos/<photo_id>', methods=['GET'])
def get_photo(photo_id):
    filepath = os.path.join(UPLOAD_DIR, photo_id)
    if not os.path.exists(filepath):
        return jsonify({'error': 'Not found'}), 404

    return send_file(filepath)


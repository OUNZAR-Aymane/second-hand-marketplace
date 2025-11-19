import hashlib
from flask import Blueprint, jsonify, request, Response, url_for, send_file
from werkzeug.security import generate_password_hash
from database.models import *
from database.database import db
from datetime import timezone, datetime
from api.config import api_bp, ADMIN_EMAIL
from werkzeug.datastructures import FileStorage
import os
import imghdr

UPLOAD_DIR = "uploads"
MAX_SIZE = 5 * 1024 * 1024  # 5 MiB
ALLOWED_TYPES = {"jpeg", "png", "webp"}  # imghdr returns these values

def enforce_size(file: FileStorage):
    file.stream.seek(0, os.SEEK_END)
    size = file.stream.tell()
    file.stream.seek(0)
    return size <= MAX_SIZE

### ChatGPT solution...
@api_bp.route('/photos', methods=['POST'])
def upload_photo():
    user_email = request.headers.get('X-User-Email')
    user = User.query.filter_by(email=user_email).first()
    if not user_email or not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    
    if "file" not in request.files:
        return jsonify({'error': "Bad request: missing form field 'file'"}), 400
    
    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "Bad request: missing form field 'file'"}), 400

    if not enforce_size(file):
        return jsonify({'error': "Payload too large: max 5 MiB"}), 400

    # --- Detect MIME type safely --------------------------------------------
    file_bytes = file.read()
    detected_type = imghdr.what(None, file_bytes)

    if detected_type not in ALLOWED_TYPES:
        return jsonify({"error": "Unsupported media type: only JPEG, PNG, WEBP"}), 415
    

    # --- Create opaque filename (hash) to allow deduplication ----------------
    digest = hashlib.sha256(file_bytes).hexdigest()
    filename = f"{digest}"

    # Optionally add extension for debug, but clients should NOT depend on it
    # filename = f"{digest}.{detected_type}"

    # --- Save the file (dedup safe) ------------------------------------------
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    path = os.path.join(UPLOAD_DIR, filename)

    if not os.path.exists(path):
        with open(path, "wb") as f:
            f.write(file_bytes)

    # Restore pointer after reading bytes
    file.stream.seek(0)

    # --- Build absolute URL --------------------------------------------------
    absolute_url = url_for("static", filename=f"uploads/{filename}", _external=True)

    # --- Return JSON + Location header ---------------------------------------
    response = jsonify({
        "url": absolute_url,
        "mime_type": f"image/{detected_type}"
    })
    response.status_code = 201
    response.headers["Location"] = absolute_url

    return response

@api_bp.route('/api/photos/<photo_id>', methods=['GET'])
def get_photo(photo_id):
    filepath = os.path.join(UPLOAD_DIR, photo_id)
    if not os.path.exists(filepath):
        return jsonify({'error': 'Not found'}), 404

    response = send_file(filepath)

    response.status_code = 200

    return response



    



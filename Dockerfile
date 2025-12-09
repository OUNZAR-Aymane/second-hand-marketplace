# ---- base image ----
    FROM python:3.11-slim

    # ---- system settings ----
    ENV PYTHONUNBUFFERED=1 \
        PIP_NO_CACHE_DIR=1 \
        PIP_DISABLE_PIP_VERSION_CHECK=1 \
        PIP_DEFAULT_TIMEOUT=100
    # ---- Python deps ----------------
    COPY requirements.txt .
    RUN pip install -r requirements.txt
    
    # ---- default command ----
    CMD ["bash"]
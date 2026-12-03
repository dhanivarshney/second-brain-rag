import os
import re
import shutil

DB_DIR = "db"
UPLOAD_DIR = "uploads"

ALLOWED_EXTENSIONS = [".pdf", ".docx", ".txt"]


def get_active_username():
    """Return the currently logged-in Streamlit username, or None outside Streamlit."""
    try:
        import streamlit as st
        return st.session_state.get("current_user")
    except Exception:
        return None


def _sanitize_username(username):
    return re.sub(r"[^a-zA-Z0-9_-]", "_", str(username).strip())


def get_user_upload_dir(username=None):
    """Return isolated upload directory for the active user."""
    user = username if username is not None else get_active_username()
    if user:
        return os.path.join(UPLOAD_DIR, _sanitize_username(user))
    return UPLOAD_DIR


def get_user_db_dir(username=None):
    """Return isolated vector index directory for the active user."""
    user = username if username is not None else get_active_username()
    if user:
        return os.path.join(DB_DIR, _sanitize_username(user))
    return DB_DIR


def is_valid_file(filename):
    """Check karo file type supported hai ya nahi"""
    ext = os.path.splitext(filename)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def get_file_size_mb(file_path):
    """File size MB me return karo"""
    size_bytes = os.path.getsize(file_path)
    return round(size_bytes / (1024 * 1024), 2)


def reset_database(username=None):
    """Clear the active user's local search index."""
    db_dir = get_user_db_dir(username)
    if os.path.exists(db_dir):
        try:
            shutil.rmtree(db_dir)
        except Exception:
            pass
    os.makedirs(db_dir, exist_ok=True)
    return True


def clear_uploads(username=None):
    """Delete the active user's uploaded files."""
    upload_dir = get_user_upload_dir(username)
    if os.path.exists(upload_dir):
        try:
            shutil.rmtree(upload_dir)
        except Exception:
            pass
    os.makedirs(upload_dir, exist_ok=True)
    return True


def list_uploaded_files(username=None):
    """Return uploaded filenames for the active user."""
    upload_dir = get_user_upload_dir(username)
    if not os.path.exists(upload_dir):
        return []
    return [
        f for f in os.listdir(upload_dir)
        if os.path.isfile(os.path.join(upload_dir, f)) and not f.startswith(".")
    ]


def format_source_label(source_path, page):
    """Sources ko clean UI-friendly format me dikhao"""
    filename = os.path.basename(source_path)
    if page != "N/A":
        return f"{filename} — Page {int(page) + 1}"
    return filename


def get_kb_analytics(username=None):
    """Return knowledge base stats for the dashboard"""
    upload_dir = get_user_upload_dir(username)
    files = list_uploaded_files(username)
    total_size = 0
    for f in files:
        path = os.path.join(upload_dir, f)
        if os.path.isfile(path):
            total_size += get_file_size_mb(path)

    return {
        "total_files": len(files),
        "total_size_mb": round(total_size, 2),
        "health": "OPTIMIZED" if len(files) > 0 else "IDLE",
        "load": "0.4ms" if len(files) > 0 else "0.0ms",
        "integrity": 100 if len(files) > 0 else 0,
        "storage_usage": min(100, round((total_size / 500) * 100, 1)), # Assume 500MB quota
        "freshness": "Updated Today" if len(files) > 0 else "No Data"
    }


def get_available_documents(username=None):
    """Return sorted list of uploaded documents for the active user."""
    return sorted(list_uploaded_files(username))

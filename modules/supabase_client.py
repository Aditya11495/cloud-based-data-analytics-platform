
"""
Supabase Client Configuration
Cloud-Based Data Analytics Platform

Handles:
1. Supabase connection
2. Dataset uploads
3. Listing stored datasets
4. Downloading datasets
5. Deleting datasets
"""

import os
import mimetypes
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from supabase import create_client, Client


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

# Load local environment variables
load_dotenv(dotenv_path=ENV_FILE)


def get_setting(name, default=None):
    """
    Read configuration from Streamlit Secrets first.
    If unavailable, fall back to local .env variables.
    """

    try:
        value = st.secrets.get(name)

        if value is not None and str(value).strip():
            return value

    except Exception:
        pass

    return os.getenv(name, default)


SUPABASE_URL = get_setting("SUPABASE_URL")
SUPABASE_KEY = get_setting("SUPABASE_KEY")
BUCKET_NAME = get_setting("SUPABASE_BUCKET", "datasets")


# ==========================================
# 2. VALIDATE CONFIGURATION
# ==========================================

def validate_supabase_config():

    if not SUPABASE_URL:
        raise ValueError(
            "SUPABASE_URL is missing. "
            "Configure it in Streamlit Secrets or your .env file."
        )

    if not SUPABASE_KEY:
        raise ValueError(
            "SUPABASE_KEY is missing. "
            "Configure it in Streamlit Secrets or your .env file."
        )

    if not SUPABASE_URL.startswith("https://"):
        raise ValueError("Invalid Supabase URL.")


# ==========================================
# 3. CREATE SUPABASE CLIENT
# ==========================================

def get_supabase_client() -> Client:

    validate_supabase_config()

    try:

        supabase = create_client(
            SUPABASE_URL,
            SUPABASE_KEY
        )

        return supabase

    except Exception as e:

        raise ConnectionError(
            f"Unable to initialize Supabase: {e}"
        ) from e


# ==========================================
# 4. GET STORAGE BUCKET
# ==========================================

def get_storage_bucket():

    supabase = get_supabase_client()

    return supabase.storage.from_(BUCKET_NAME)


# ==========================================
# 5. UPLOAD DATASET
# ==========================================

def upload_dataset(file_name, file_bytes):

    if not file_name:
        raise ValueError("Filename cannot be empty.")

    if not isinstance(file_bytes, bytes):
        raise TypeError("File content must be bytes.")

    safe_file_name = Path(file_name).name

    content_type, _ = mimetypes.guess_type(
        safe_file_name
    )

    if content_type is None:
        content_type = "application/octet-stream"

    try:

        bucket = get_storage_bucket()

        response = bucket.upload(
            path=safe_file_name,
            file=file_bytes,
            file_options={
                "content-type": content_type,
                "upsert": "true"
            }
        )

        return response

    except Exception as e:

        raise RuntimeError(
            f"Dataset upload failed: {e}"
        ) from e


# ==========================================
# 6. LIST STORED DATASETS
# ==========================================

def list_datasets():

    try:

        bucket = get_storage_bucket()

        response = bucket.list()

        return response

    except Exception as e:

        raise RuntimeError(
            f"Unable to retrieve datasets: {e}"
        ) from e


# ==========================================
# 7. DOWNLOAD DATASET
# ==========================================

def download_dataset(file_name):

    if not file_name:
        raise ValueError("Filename cannot be empty.")

    safe_file_name = Path(file_name).name

    try:

        bucket = get_storage_bucket()

        response = bucket.download(
            safe_file_name
        )

        return response

    except Exception as e:

        raise RuntimeError(
            f"Dataset download failed: {e}"
        ) from e


# ==========================================
# 8. DELETE DATASET
# ==========================================

def delete_dataset(file_name):

    if not file_name:
        raise ValueError("Filename cannot be empty.")

    safe_file_name = Path(file_name).name

    try:

        bucket = get_storage_bucket()

        response = bucket.remove(
            [safe_file_name]
        )

        return response

    except Exception as e:

        raise RuntimeError(
            f"Dataset deletion failed: {e}"
        ) from e

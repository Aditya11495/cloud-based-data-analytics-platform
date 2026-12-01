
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
from dotenv import load_dotenv
from supabase import create_client, Client


# ------------------------------------------
# 1. Load Environment Variables
# ------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_FILE)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

BUCKET_NAME = os.getenv("SUPABASE_BUCKET", "datasets")


# ------------------------------------------
# 2. Validate Configuration
# ------------------------------------------

def validate_supabase_config():

    if not SUPABASE_URL:
        raise ValueError(
            "SUPABASE_URL is missing. "
            "Check your .env file."
        )

    if not SUPABASE_KEY:
        raise ValueError(
            "SUPABASE_KEY is missing. "
            "Check your .env file."
        )

    if not SUPABASE_URL.startswith("https://"):
        raise ValueError(
            "Invalid Supabase URL."
        )


# ------------------------------------------
# 3. Create Supabase Client
# ------------------------------------------

def get_supabase_client() -> Client:
    """
    Create and return a Supabase client.
    """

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


# ------------------------------------------
# 4. Get Storage Bucket
# ------------------------------------------

def get_storage_bucket():

    supabase = get_supabase_client()

    return supabase.storage.from_(BUCKET_NAME)


# ------------------------------------------
# 5. Upload Dataset
# ------------------------------------------

def upload_dataset(file_name, file_bytes):
    """
    Upload CSV or Excel dataset to Supabase Storage.

    Parameters:
        file_name: Original dataset filename
        file_bytes: File content in bytes
    """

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


# ------------------------------------------
# 6. List Stored Datasets
# ------------------------------------------

def list_datasets():
    """
    Return all files stored in the datasets bucket.
    """

    try:

        bucket = get_storage_bucket()

        response = bucket.list()

        return response

    except Exception as e:

        raise RuntimeError(
            f"Unable to retrieve datasets: {e}"
        ) from e


# ------------------------------------------
# 7. Download Dataset
# ------------------------------------------

def download_dataset(file_name):
    """
    Download a dataset from Supabase Storage.

    Returns:
        File content in bytes.
    """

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


# ------------------------------------------
# 8. Delete Dataset
# ------------------------------------------

def delete_dataset(file_name):
    """
    Delete a dataset from Supabase Storage.
    """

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

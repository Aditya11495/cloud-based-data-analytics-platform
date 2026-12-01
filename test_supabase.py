
from modules.supabase_client import get_supabase_client

try:
    client = get_supabase_client()
    print("Supabase client initialized successfully!")

except Exception as exc:
    print(f"Supabase connection setup failed: {exc}")

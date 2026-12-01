
from modules.supabase_client import list_datasets

try:
    files = list_datasets()

    print("Supabase Storage access successful!")
    
    if files:
        print("\nFiles in datasets bucket:")
        for file in files:
            print("-", file.get("name"))
    else:
        print("No files found in the bucket.")

except Exception as exc:
    print("Storage access failed:", exc)

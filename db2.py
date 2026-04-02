from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")

supabase = create_client(url, key)

def run_query(table_name, columns="*"):
    response = supabase.table(table_name).select(columns).execute()
    return response.data
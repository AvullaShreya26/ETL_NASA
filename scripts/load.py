import os
import pandas as pd
from dotenv import load_dotenv
from supabase import create_client, Client

# Load environment variables from the .env file
load_dotenv()

# --- Configuration ---
# Get Supabase values from the .env file
SUPABASE_URL: str = os.environ.get("SUPABASE_URL")
SUPABASE_KEY: str = os.environ.get("SUPABASE_KEY")

# Define target directories relative to the script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STAGED_DATA_DIR = os.path.join(SCRIPT_DIR, '..', 'data', 'staged')

# The name of the table in your Supabase database
TABLE_NAME = "nasa_apod"
# ---------------------

def connect_to_supabase() -> Client | None:
    """Initializes and returns the Supabase client."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        print(" Error: SUPABASE_URL or SUPABASE_KEY not found in .env file.")
        print("   Please ensure your .env file is correct.")
        return None
    
    try:
        # Check your .env file again—SUPABASE_KEY must be the actual Supabase Public Key.
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        return supabase
    except Exception as e:
        print(f" Error connecting to Supabase: {e}")
        return None

def load_data_to_supabase():
    # 1. Connect to the Database
    supabase = connect_to_supabase()
    if not supabase:
        return

    # 2. Find the Staged CSV Data File
    # Look for files starting with 'staged_' and ending with '.csv'
    staged_csv_files = [f for f in os.listdir(STAGED_DATA_DIR) if f.startswith('staged_') and f.endswith('.csv')]
    
    if not staged_csv_files:
        print("No staged CSV files found in data/staged/. Run transform.py first.")
        return

    # We load the latest staged file
    staged_file_name = staged_csv_files[-1]
    staged_file_path = os.path.join(STAGED_DATA_DIR, staged_file_name)
    
    print(f"Loading data from: {staged_file_path}")

    # 3. Read the Transformed CSV Data using pandas
    try:
        # Read the CSV into a pandas DataFrame
        df = pd.read_csv(staged_file_path)
        
        # Convert the DataFrame rows into a list of dictionaries (records)
        # This is the format the Supabase client library expects
        records_to_insert = df.to_dict(orient='records')
        
    except Exception as e:
        print(f"Error reading staged CSV file with pandas: {e}")
        return

    # 4. Perform the Bulk Insert
    try:
        print(f"Attempting to insert {len(records_to_insert)} record(s) into '{TABLE_NAME}'...")
        
        # Use the insert method to push data to the table
        response = supabase.table(TABLE_NAME).insert(records_to_insert).execute()
        
        # Check for Supabase errors in the response
        if response.data:
            print(f" Success! Loaded {len(response.data)} record(s) into Supabase.")
        else:
            print(" Insert failed or returned an unexpected response.")
            print(f"Response: {response}")

    except Exception as e:
        print(f" Database Insert Error: {e}")

if __name__ == "__main__":
    load_data_to_supabase()
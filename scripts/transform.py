import os
import json
import csv
from datetime import date

# Define directories relative to the script location (assuming script is in 'scripts/')
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_METADATA_DIR = os.path.join(SCRIPT_DIR, '..', 'data', 'raw')
STAGED_DATA_DIR = os.path.join(SCRIPT_DIR, '..', 'data', 'staged')

def transform_nasa_data_to_csv():
    # 1. Ensure the staged directory exists
    os.makedirs(STAGED_DATA_DIR, exist_ok=True)
    print(f"Staged Data Target: {STAGED_DATA_DIR}")

    # List all JSON files in the raw data directory
    json_files = [f for f in os.listdir(RAW_METADATA_DIR) if f.endswith('.json')]
    
    if not json_files:
        print(" No JSON files found in data/raw/. Run extract.py first.")
        return

    # Process the most recent file
    raw_file_name = json_files[-1] 
    raw_file_path = os.path.join(RAW_METADATA_DIR, raw_file_name)

    print(f"Reading raw data from: {raw_file_path}")

    # 2. Load the Raw Data
    try:
        with open(raw_file_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
    except Exception as e:
        print(f"Error reading JSON file: {e}")
        return

    # 3. Apply Transformation Logic
    # We explicitly define the fieldnames to match your Supabase SQL table columns
    FIELD_NAMES = ['date', 'title', 'explanation', 'media_type', 'image_url']
    
    # Determine the correct image URL (HD or standard)
    image_link = raw_data.get('hdurl') if raw_data.get('media_type') == 'image' else raw_data.get('url')
    
    transformed_record = {
        'date': raw_data.get('date'),
        'title': raw_data.get('title'),
        'explanation': raw_data.get('explanation'),
        'media_type': raw_data.get('media_type'),
        'image_url': image_link,
        # 'id' and 'inserted_at' are handled by the database
    }
    
    # 4. Data Cleaning and Validation
    if not all(transformed_record.get(field) for field in ['date', 'title', 'explanation']):
        print(" Data validation failed: Missing required fields.")
        return
    
    # Check date format validity
    try:
        date.fromisoformat(transformed_record['date'])
    except ValueError:
        print(" Date field is not in the expected YYYY-MM-DD format.")
        return
    
    print("Transformation successful. Data is clean.")

    # 5. Save the Transformed Data to data/staged/ as a CSV file
    staged_file_name = f"staged_{raw_file_name.replace('.json', '.csv')}"
    staged_file_path = os.path.join(STAGED_DATA_DIR, staged_file_name)

    # We use 'w' mode and newline='' to prevent extra blank rows in Windows
    with open(staged_file_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=FIELD_NAMES)

        # Write the header (column names)
        writer.writeheader()

        # Write the single transformed record
        writer.writerow(transformed_record)
    
    print(f"✅ Transformed data saved to: {staged_file_path}")

if __name__ == "__main__":
    transform_nasa_data_to_csv()
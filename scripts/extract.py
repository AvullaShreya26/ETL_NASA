import requests
import shutil
import os
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

# --- Configuration ---
# Read the full NASA API URL directly from the variable you specified
NASA_APOD_ENDPOINT = os.getenv("SUPABASE_KEY")

# Define target directories relative to the script location (assuming script is in 'scripts/')
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Target for image files: ../data/images/
IMAGE_DIR = os.path.join(SCRIPT_DIR, '..', 'data', 'images')
# Target for JSON metadata: ../data/raw/
RAW_METADATA_DIR = os.path.join(SCRIPT_DIR, '..', 'data', 'raw')
# ---------------------

def extract_nasa_data():
    if not NASA_APOD_ENDPOINT:
        print("Error: SUPABASE_KEY (which is your NASA endpoint) not found in .env file.")
        return

    # 1. Ensure target directories exist
    os.makedirs(IMAGE_DIR, exist_ok=True)
    os.makedirs(RAW_METADATA_DIR, exist_ok=True)
    print(f"Image Target: {IMAGE_DIR}")
    print(f"Metadata Target: {RAW_METADATA_DIR}")
    
    # 2. Fetch Data
    # The URL already contains the API key and base endpoint.
    # We will append the 'hd=True' parameter to request the high-definition image.
    full_url = f"{NASA_APOD_ENDPOINT}&hd=True"
    print(f"Requesting data from: {full_url}")
    
    response = requests.get(full_url)

    if response.status_code == 200:
        data = response.json()
        
        # Use title for clean filenames
        title = data.get('title', 'NASA_APOD').replace(" ", "_").replace(":", "")
        
        # 3. Save the RAW JSON metadata to data/raw/
        json_filename = f"{title}.json"
        json_save_path = os.path.join(RAW_METADATA_DIR, json_filename)
        
        with open(json_save_path, 'w', encoding='utf-8') as f:
            import json
            json.dump(data, f, indent=4)
        print(f"✅ Metadata saved to: {json_save_path}")

        # 4. Download and Save the Image to data/images/
        image_url = data.get('hdurl', data.get('url'))
        
        if data.get('media_type') == 'image' and image_url:
            print(f"Downloading Image: {title}")
            image_res = requests.get(image_url, stream=True)
            
            if image_res.status_code == 200:
                # Use a specific filename for the image
                image_filename = f"{title}.jpg"
                image_save_path = os.path.join(IMAGE_DIR, image_filename)

                with open(image_save_path, 'wb') as f:
                    image_res.raw.decode_content = True
                    shutil.copyfileobj(image_res.raw, f)
                
                print(f" Image saved to: {image_save_path}")
            else:
                print(f"Error downloading image: Status {image_res.status_code}")
        else:
            print(f"Today's APOD is not an image (Type: {data.get('media_type')}). Skipping image download.")

    else:
        print(f" API Error: Status {response.status_code}. Please verify your key and endpoint in the .env file.")

if __name__ == "__main__":
    extract_nasa_data()
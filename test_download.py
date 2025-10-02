#!/usr/bin/env python3

import requests
import time

def test_download():
    run_id = "20251002-122002-3983c981"
    url = f"http://127.0.0.1:8000/download/{run_id}"
    
    print(f"🔽 Testing download endpoint for run {run_id}...")
    
    try:
        response = requests.get(url, timeout=30, stream=True)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            # Save the file
            with open("test_download.zip", "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            print("✅ Download successful!")
            
            # Check file size
            import os
            size = os.path.getsize("test_download.zip")
            print(f"📦 Downloaded file size: {size} bytes")
            
            return True
        else:
            print(f"❌ Download failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Download timed out")
        return False
    except Exception as e:
        print(f"❌ Download error: {e}")
        return False

if __name__ == "__main__":
    test_download()
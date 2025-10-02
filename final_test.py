#!/usr/bin/env python3

import requests
import json
import time
import os

BASE_URL = "http://127.0.0.1:8000"

def test_full_workflow():
    """Test the complete API workflow"""
    print("🧪 RISIAN API COMPREHENSIVE TEST")
    print("="*60)
    
    # 1. Health check
    print("🔍 Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    # 2. Upload test file
    print("\n📤 Testing file upload...")
    with open("test_data.csv", "w") as f:
        f.write("AccidentYear,DevYear,IncrementalPaid,Premium\n")
        f.write("2020,0,1200,1300\n")
        f.write("2020,1,900,1300\n")
        f.write("2021,0,1100,1250\n")
    
    try:
        with open("test_data.csv", "rb") as f:
            files = {"file": ("test_data.csv", f, "text/csv")}
            response = requests.post(f"{BASE_URL}/upload", files=files)
            
        if response.status_code == 200:
            result = response.json()
            run_id = result["run_id"]
            print(f"✅ Upload successful, run_id: {run_id}")
        else:
            print(f"❌ Upload failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Upload error: {e}")
        return False
    
    # 3. Wait for completion
    print(f"\n⏳ Waiting for analysis to complete...")
    max_wait = 30
    wait_time = 0
    
    while wait_time < max_wait:
        try:
            response = requests.get(f"{BASE_URL}/status/{run_id}")
            if response.status_code == 200:
                status_data = response.json()
                status = status_data["status"]
                print(f"   Status: {status}")
                
                if status == "completed":
                    print("✅ Analysis completed successfully")
                    break
                elif status == "error":
                    print(f"❌ Analysis failed: {status_data.get('error', 'Unknown error')}")
                    return False
                    
        except Exception as e:
            print(f"❌ Status check error: {e}")
            return False
            
        time.sleep(2)
        wait_time += 2
        
    if wait_time >= max_wait:
        print("❌ Analysis timed out")
        return False
    
    # 4. Test results endpoint
    print(f"\n📊 Testing results retrieval...")
    try:
        response = requests.get(f"{BASE_URL}/results/{run_id}")
        if response.status_code == 200:
            results = response.json()
            print(f"✅ Results retrieved: Model={results.get('model')}, Reserves=${results.get('total_reserves', 0):.0f}")
        else:
            print(f"❌ Results failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Results error: {e}")
        return False
    
    # 5. Test download endpoint (with timeout)
    print(f"\n⬇️ Testing download...")
    try:
        response = requests.get(f"{BASE_URL}/download/{run_id}", timeout=10, stream=True)
        if response.status_code == 200:
            with open("test_download.zip", "wb") as f:
                for chunk in response.iter_content(chunk_size=1024):
                    if chunk:
                        f.write(chunk)
            
            size = os.path.getsize("test_download.zip")
            print(f"✅ Download successful: {size} bytes")
            
            # Cleanup
            os.remove("test_download.zip")
        else:
            print(f"❌ Download failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Download error: {e}")
        return False
    
    # 6. Test history
    print(f"\n📚 Testing history...")
    try:
        response = requests.get(f"{BASE_URL}/history")
        if response.status_code == 200:
            history = response.json()
            print(f"✅ History retrieved: {len(history)} runs")
        else:
            print(f"❌ History failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ History error: {e}")
        return False
    
    # Cleanup
    os.remove("test_data.csv")
    
    print("\n🎉 ALL TESTS PASSED!")
    print("="*60)
    print("✅ API is fully functional and ready for production!")
    print("🚀 Backend ready for Lovable frontend integration!")
    
    return True

if __name__ == "__main__":
    test_full_workflow()
#!/usr/bin/env python3
"""
Quick API test script for Risian backend
"""
import requests
import time
import json

BASE_URL = "http://127.0.0.1:8000"

def test_health():
    """Test health endpoint"""
    print("🔍 Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200

def test_upload():
    """Test file upload endpoint"""
    print("\n📤 Testing upload endpoint...")
    
    # Upload our sample data
    with open("data/claims.csv", "rb") as f:
        files = {"file": ("claims.csv", f, "text/csv")}
        response = requests.post(f"{BASE_URL}/upload", files=files)
    
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    
    if response.status_code == 200:
        return result["run_id"]
    return None

def test_status(run_id):
    """Test status endpoint"""
    print(f"\n📊 Testing status endpoint for run {run_id}...")
    
    # Poll status until complete
    for i in range(30):  # Max 30 attempts (60 seconds)
        response = requests.get(f"{BASE_URL}/status/{run_id}?tail_lines=5")
        status_data = response.json()
        
        print(f"Status: {status_data['status']} - {status_data['progress']}")
        
        if status_data["status"] in ["completed", "failed"]:
            print(f"Final status: {json.dumps(status_data, indent=2)}")
            return status_data["status"] == "completed"
        
        time.sleep(2)
    
    print("❌ Timeout waiting for completion")
    return False

def test_results(run_id):
    """Test results endpoint"""
    print(f"\n📋 Testing results endpoint for run {run_id}...")
    
    response = requests.get(f"{BASE_URL}/results/{run_id}")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        results = response.json()
        print(f"Results: {json.dumps(results, indent=2)}")
        return True
    else:
        print(f"Error: {response.text}")
        return False

def test_history():
    """Test history endpoint"""
    print(f"\n📚 Testing history endpoint...")
    
    response = requests.get(f"{BASE_URL}/history")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        history = response.json()
        print(f"History ({len(history)} runs):")
        for run in history[:3]:  # Show first 3 runs
            print(f"  - {run['run_id']}: {run['status']} ({run['filename']})")
        return True
    else:
        print(f"Error: {response.text}")
        return False

def main():
    """Run all tests"""
    print("🧪 RISIAN API INTEGRATION TEST")
    print("=" * 50)
    
    try:
        # Test health
        if not test_health():
            print("❌ Health check failed")
            return
        
        # Test upload
        run_id = test_upload()
        if not run_id:
            print("❌ Upload failed")
            return
        
        # Test status polling
        if not test_status(run_id):
            print("❌ Status polling failed")
            return
        
        # Test results
        if not test_results(run_id):
            print("❌ Results retrieval failed")
            return
        
        # Test history
        if not test_history():
            print("❌ History retrieval failed")
            return
        
        print("\n🎉 ALL TESTS PASSED!")
        print("=" * 50)
        print("✅ API is working correctly")
        print("✅ File upload works")
        print("✅ Background processing works")
        print("✅ Status polling works")
        print("✅ Results retrieval works")
        print("✅ History tracking works")
        print("\n🚀 Backend is ready for Lovable frontend integration!")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
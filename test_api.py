"""
Test script for Google Drive Checker API
Run this to verify your setup is working correctly.
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8000"

# Test data - replace with a real Google Drive ID you've shared with your service account
TEST_DRIVE_ID = "1a2b3c4d5e6f7g8h9i"  # Replace with a real ID
TEST_DRIVE_URL = f"https://drive.google.com/drive/folders/{TEST_DRIVE_ID}"

def test_health_check():
    """Test the health check endpoint."""
    print("\n" + "="*50)
    print("Testing Health Check Endpoint")
    print("="*50)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✓ Health check passed!")
            return True
        else:
            print("✗ Health check failed!")
            return False
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

def test_check_id():
    """Test the check-id endpoint."""
    print("\n" + "="*50)
    print("Testing Check ID Endpoint")
    print("="*50)
    
    print(f"\nTesting with ID: {TEST_DRIVE_ID}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/check-id",
            json={"id": TEST_DRIVE_ID},
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Response:\n{json.dumps(result, indent=2)}")
        
        if response.status_code == 200:
            print("\n✓ Check ID endpoint working!")
            
            # Provide feedback on result
            if result.get("access") == "accessible":
                print("✓ File/folder is accessible!")
            elif result.get("access") == "not_shared":
                print("⚠ File exists but is not shared with service account")
                print("  → Share it with your service account email to access")
            elif result.get("access") == "not_found":
                print("✗ File/folder not found")
                print("  → Check if the ID is correct")
            
            return True
        else:
            print("✗ Check ID endpoint failed!")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

def test_check_url():
    """Test with full Google Drive URL."""
    print("\n" + "="*50)
    print("Testing with Full URL")
    print("="*50)
    
    print(f"\nTesting with URL: {TEST_DRIVE_URL}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/check-id",
            json={"id": TEST_DRIVE_URL},
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Response:\n{json.dumps(result, indent=2)}")
        
        if response.status_code == 200:
            print("\n✓ URL parsing working!")
            return True
        else:
            print("✗ URL parsing failed!")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

def test_bulk_check():
    """Test bulk check endpoint."""
    print("\n" + "="*50)
    print("Testing Bulk Check Endpoint")
    print("="*50)
    
    test_ids = [TEST_DRIVE_ID, "invalid_id_12345", TEST_DRIVE_URL]
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/check-bulk",
            json={"ids": test_ids},
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Response:\n{json.dumps(result, indent=2)}")
        
        if response.status_code == 200:
            print(f"\n✓ Bulk check working! Checked {result.get('total', 0)} items")
            return True
        else:
            print("✗ Bulk check failed!")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

def test_invalid_request():
    """Test error handling with invalid request."""
    print("\n" + "="*50)
    print("Testing Error Handling")
    print("="*50)
    
    try:
        # Test with missing ID
        response = requests.post(
            f"{BASE_URL}/api/check-id",
            json={},
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 422:  # FastAPI validation error
            print("✓ Error handling working correctly!")
            return True
        else:
            print("⚠ Expected 422 status code for validation error")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("   GOOGLE DRIVE CHECKER - API TEST SUITE")
    print("="*60)
    print(f"\nBase URL: {BASE_URL}")
    print(f"Test Drive ID: {TEST_DRIVE_ID}")
    print("\nNote: Replace TEST_DRIVE_ID with a real ID in this script")
    print("      and share it with your service account email.")
    
    # Run tests
    results = {
        "Health Check": test_health_check(),
        "Check ID": test_check_id(),
        "Check URL": test_check_url(),
        "Bulk Check": test_bulk_check(),
        "Error Handling": test_invalid_request()
    }
    
    # Summary
    print("\n" + "="*60)
    print("   TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, passed_test in results.items():
        status = "✓ PASS" if passed_test else "✗ FAIL"
        print(f"{test_name:.<40} {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your API is working correctly.")
    else:
        print("\n⚠ Some tests failed. Check the errors above.")
        print("\nCommon issues:")
        print("1. Is the server running? (python main.py)")
        print("2. Is service-account.json present and valid?")
        print("3. Is the test Drive ID shared with your service account?")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    main()

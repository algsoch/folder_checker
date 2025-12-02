# Testing Guide

## Prerequisites

Before testing, ensure you have:

1. ✅ Installed all dependencies: `pip install -r requirements.txt`
2. ✅ Created a Google Service Account and downloaded the JSON file
3. ✅ Placed `service-account.json` in the project root
4. ✅ Enabled Google Drive API in Google Cloud Console
5. ✅ Created a test folder in Google Drive and shared it with your service account email

## Quick Test

### 1. Start the Server

```bash
python main.py
```

The server should start on `http://localhost:8000`

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 2. Open Browser

Navigate to: `http://localhost:8000`

You should see the Google Drive Checker interface.

### 3. Manual Testing

#### Test 1: Health Check
- Open: `http://localhost:8000/health`
- Expected: `{"status":"healthy","service":"Google Drive Checker"}`

#### Test 2: Check a Drive ID
1. Get a Google Drive folder/file ID:
   - Create a folder in Google Drive
   - Share it with your service account email (found in service-account.json)
   - Copy the folder ID from the URL (e.g., `1a2b3c4d5e6f7g8h9i`)
2. Enter the ID in the web interface
3. Click "Check"
4. Expected: Should show metadata and "accessible" status

#### Test 3: Check with Full URL
- Enter: `https://drive.google.com/drive/folders/YOUR_FOLDER_ID`
- Click "Check"
- Expected: Same result as above

#### Test 4: Bulk Check
1. Expand "Bulk Check" section
2. Enter multiple IDs (one per line)
3. Click "Check All"
4. Expected: Results for all IDs

#### Test 5: File Tree
1. Expand "File Tree Explorer"
2. Enter a folder ID
3. Click "Explore"
4. Expected: Tree structure showing folder contents

## Automated Testing

Run the included test script:

```bash
# Install requests if needed
pip install requests

# Update TEST_DRIVE_ID in test_api.py with a real ID
# Then run:
python test_api.py
```

Expected output:
```
GOOGLE DRIVE CHECKER - API TEST SUITE
========================================
Base URL: http://localhost:8000

Testing Health Check Endpoint
✓ Health check passed!

Testing Check ID Endpoint
✓ Check ID endpoint working!

...

TEST SUMMARY
========================================
Health Check................................. ✓ PASS
Check ID..................................... ✓ PASS
Check URL.................................... ✓ PASS
Bulk Check................................... ✓ PASS
Error Handling............................... ✓ PASS

Total: 5/5 tests passed

🎉 All tests passed! Your API is working correctly.
```

## Testing Different Scenarios

### Scenario 1: File Not Shared
1. Create a Drive file
2. Do NOT share it with service account
3. Check the ID
4. Expected: `"access": "not_shared"`

### Scenario 2: Invalid ID
1. Enter: `invalid_id_12345`
2. Expected: `"access": "not_found"`

### Scenario 3: Deleted File
1. Check a valid ID
2. Delete the file in Drive
3. Check again
4. Expected: `"access": "not_found"`

### Scenario 4: Rate Limiting
1. Make 61 requests within 1 minute
2. Expected: 429 Too Many Requests error

## Using cURL

Test endpoints directly with cURL:

### Health Check
```bash
curl http://localhost:8000/health
```

### Check ID
```bash
curl -X POST http://localhost:8000/api/check-id \
  -H "Content-Type: application/json" \
  -d '{"id":"YOUR_DRIVE_ID"}'
```

### Bulk Check
```bash
curl -X POST http://localhost:8000/api/check-bulk \
  -H "Content-Type: application/json" \
  -d '{"ids":["id1","id2","id3"]}'
```

### File Tree
```bash
curl -X POST http://localhost:8000/api/file-tree \
  -H "Content-Type: application/json" \
  -d '{"id":"YOUR_FOLDER_ID"}'
```

## Using Postman

Import this collection:

1. Create new request: `POST http://localhost:8000/api/check-id`
2. Headers: `Content-Type: application/json`
3. Body (raw JSON):
```json
{
  "id": "YOUR_DRIVE_ID"
}
```
4. Send

## Troubleshooting Tests

### Error: "Connection refused"
- **Solution**: Make sure the server is running (`python main.py`)

### Error: "Failed to initialize Google Drive API"
- **Solution**: Check that `service-account.json` exists and is valid
- Verify the file has correct permissions
- Ensure Drive API is enabled in Google Cloud Console

### Error: "not_shared" for all files
- **Solution**: Share files with service account email
- Email format: `name@project-id.iam.gserviceaccount.com`
- Wait 10-30 seconds after sharing for permissions to propagate

### Error: "ModuleNotFoundError"
- **Solution**: Install dependencies: `pip install -r requirements.txt`

### Test Script Fails
- **Solution**: 
  - Update `TEST_DRIVE_ID` in `test_api.py` with a real ID
  - Share that folder with your service account
  - Ensure server is running
  - Install requests: `pip install requests`

## Performance Testing

Test rate limits:

```bash
# Install Apache Bench
# macOS: brew install httpd
# Ubuntu: apt-get install apache2-utils

# Test 100 requests with 10 concurrent connections
ab -n 100 -c 10 -H "Content-Type: application/json" \
   -p test_payload.json \
   http://localhost:8000/api/check-id
```

Create `test_payload.json`:
```json
{"id":"YOUR_DRIVE_ID"}
```

## Checklist Before Deployment

- [ ] All manual tests pass
- [ ] Automated tests pass
- [ ] Health endpoint responds correctly
- [ ] Frontend loads without errors
- [ ] Service account credentials are secure
- [ ] Environment variables are set
- [ ] Rate limiting is working
- [ ] Error handling is correct
- [ ] Logs are being generated
- [ ] API documentation is accessible at `/docs`

## Next Steps

After local testing succeeds:
1. Commit code to Git (excluding service-account.json!)
2. Deploy to Render (see RENDER_DEPLOY.md)
3. Test production deployment
4. Monitor logs and performance

## API Documentation

FastAPI provides automatic interactive documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

Use these to explore and test all API endpoints interactively.

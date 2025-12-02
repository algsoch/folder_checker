# 🚀 Quick Start Guide

## 1. First-Time Setup (10 minutes)

### Get Google Service Account
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project: "Drive Checker"
3. Enable **Google Drive API**
4. Create **Service Account** under "Credentials"
5. Download JSON key file
6. Rename to `service-account.json`
7. Copy service account email (format: `name@project.iam.gserviceaccount.com`)

### Install & Run Locally
```bash
# Navigate to project folder
cd gdrive-checker

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Place service-account.json in this folder

# Start server
python main.py
```

### Open Browser
Visit: **http://localhost:8000**

## 2. Share Files with Service Account

**Critical Step:** Files MUST be shared with your service account to be accessible.

1. Open Google Drive
2. Right-click folder/file
3. Click "Share"
4. Enter: `your-service-account@project.iam.gserviceaccount.com`
5. Permission: **Viewer**
6. Click **Send**

## 3. Using the Application

### Check Single File/Folder
1. Copy Drive ID or full URL
   - Example ID: `1a2b3c4d5e6f7g8h9i`
   - Example URL: `https://drive.google.com/drive/folders/1a2b3c4d5e6f7g8h9i`
2. Paste in input field
3. Click **Check**
4. View results:
   - ✅ Accessible → File is shared and can be accessed
   - ⚠️ Not Shared → File exists but not shared with service account
   - ❌ Not Found → File doesn't exist or wrong ID

### Copy Direct Link
- After checking, click **📋 Copy Link**
- Direct Google Drive link copied to clipboard

### Bulk Check (Advanced)
1. Expand "Bulk Check" section
2. Enter multiple IDs/URLs (one per line)
3. Click **Check All**
4. View all results at once

### Explore Folder Structure
1. Expand "File Tree Explorer"
2. Enter folder ID/URL
3. Click **Explore**
4. See folder contents and subfolders (2 levels deep)

## 4. Deploy to Render (5 minutes)

### Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin YOUR_GITHUB_URL
git push -u origin main
```

### Deploy on Render
1. Sign up at [render.com](https://render.com)
2. Click **New +** → **Web Service**
3. Connect your GitHub repository
4. Configure:
   - **Name**: gdrive-checker
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add Environment Variable:
   - **Key**: `GOOGLE_APPLICATION_CREDENTIALS_JSON`
   - **Value**: Paste entire contents of `service-account.json`
6. Click **Create Web Service**

### Access Your App
Your app will be live at: `https://gdrive-checker.onrender.com`

## 5. Common Issues & Solutions

### ❌ "Failed to initialize Google Drive API"
**Solution:**
- Ensure `service-account.json` exists in project root
- Verify JSON file is valid (not corrupted)
- Check Drive API is enabled in Google Cloud Console

### ⚠️ "File/folder not shared with service account"
**Solution:**
- Share the file with service account email
- Double-check the email is correct
- Wait 10-30 seconds after sharing

### 🔍 "File or folder not found"
**Solution:**
- Verify the Drive ID is correct
- Check if file was deleted or moved to trash
- Ensure you have the right permission

### 🌐 "Connection refused" (Local)
**Solution:**
- Make sure server is running: `python main.py`
- Check if port 8000 is already in use
- Try: `lsof -i :8000` to see what's using the port

### 🚀 Render Deployment Issues
**Solution:**
- Verify build logs for errors
- Ensure environment variable is set correctly
- Check that requirements.txt includes all dependencies
- Review application logs for runtime errors

## 6. API Usage (for Developers)

### Health Check
```bash
curl http://localhost:8000/health
```

### Check ID via API
```bash
curl -X POST http://localhost:8000/api/check-id \
  -H "Content-Type: application/json" \
  -d '{"id":"YOUR_DRIVE_ID"}'
```

### Response Format
```json
{
  "exists": true,
  "name": "My Folder",
  "type": "folder",
  "drive_url": "https://drive.google.com/drive/folders/...",
  "access": "accessible",
  "parents": ["0AYxyz..."],
  "error": null
}
```

## 7. Tips & Best Practices

### For Best Results
- ✅ Always share files with service account before checking
- ✅ Use folder sharing for checking multiple files
- ✅ Bookmark your service account email for easy reference
- ✅ Test locally before deploying

### Security
- 🔒 Never commit `service-account.json` to Git
- 🔒 Use environment variables in production
- 🔒 Regularly rotate service account keys
- 🔒 Limit service account permissions to Drive API only

### Performance
- ⚡ Bulk check is rate-limited to 10 requests/minute
- ⚡ Single checks allow 60 requests/minute
- ⚡ Free Render tier has cold starts (~30 seconds)
- ⚡ Upgrade to Starter plan ($7/mo) for always-on service

## 8. Next Steps

### After Setup
1. ✅ Test with your own Drive files
2. ✅ Share with team members
3. ✅ Monitor usage and logs
4. ✅ Consider upgrading for production use

### Customize
- Edit `static/styles.css` for custom branding
- Modify rate limits in `main.py`
- Add authentication if needed
- Integrate with your existing systems

## 9. Support

### Documentation
- 📖 Full README: `README.md`
- 🧪 Testing Guide: `TESTING.md`
- 🌐 Render Guide: `RENDER_DEPLOY.md`
- 📊 Project Summary: `PROJECT_SUMMARY.md`

### API Documentation
Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Testing
Run automated tests:
```bash
# Update TEST_DRIVE_ID in test_api.py first
python test_api.py
```

## 10. Troubleshooting Checklist

Before asking for help, check:
- [ ] Is Python 3.9+ installed?
- [ ] Are all dependencies installed?
- [ ] Is `service-account.json` present?
- [ ] Is Drive API enabled?
- [ ] Are files shared with service account?
- [ ] Is the server running?
- [ ] Are there any errors in logs?

---

**🎉 You're all set! Start checking Drive files now!**

For detailed information, see the comprehensive `README.md` file.

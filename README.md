# 🔍 Google Drive Checker

A production-ready web application that checks Google Drive folder/file IDs and returns direct links, metadata, and access information **WITHOUT requiring any user login**. The app uses a **Google Service Account** for authentication.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

- **No User Login Required**: Uses Google Service Account authentication
- **Single ID Check**: Check any Drive file or folder instantly
- **Bulk ID Checking**: Check multiple IDs at once
- **File Tree Explorer**: Visualize folder structures (up to 2 levels deep)
- **Rate Limiting**: Built-in protection against abuse
- **Production Ready**: Comprehensive logging, error handling, and security
- **Responsive UI**: Clean, modern interface that works on all devices
- **Direct Links**: Get canonical Google Drive URLs
- **Access Status**: Know if files are shared with your service account

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Google Cloud Project with Drive API enabled
- Service Account JSON credentials

### Local Development

1. **Clone the repository**
   ```bash
   cd gdrive-checker
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up Service Account** (see detailed instructions below)
   - Place your `service-account.json` file in the project root

5. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env if needed (default settings work for local development)
   ```

6. **Run the application**
   ```bash
   python main.py
   ```

7. **Open in browser**
   ```
   http://localhost:8000
   ```

## 🔐 Google Service Account Setup

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **Select a project** → **New Project**
3. Enter project name (e.g., "Drive Checker")
4. Click **Create**

### Step 2: Enable Google Drive API

1. In your project, go to **APIs & Services** → **Library**
2. Search for **Google Drive API**
3. Click on it and press **Enable**

### Step 3: Create Service Account

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **Service Account**
3. Fill in details:
   - **Service account name**: `drive-checker-sa`
   - **Service account ID**: (auto-generated)
   - **Description**: `Service account for Drive checker app`
4. Click **Create and Continue**
5. **Grant access** (optional): Skip this step
6. Click **Done**

### Step 4: Generate JSON Key

1. Click on the newly created service account email
2. Go to the **Keys** tab
3. Click **Add Key** → **Create new key**
4. Choose **JSON** format
5. Click **Create**
6. The JSON file will download automatically
7. **Rename it to `service-account.json`** and place it in your project root

### Step 5: Note the Service Account Email

Open `service-account.json` and find the `client_email` field:
```json
{
  "client_email": "drive-checker-sa@your-project.iam.gserviceaccount.com",
  ...
}
```

**Save this email** - you'll need it to share folders!

## 📂 Sharing Folders with Service Account

For the app to access your Google Drive files/folders, you must share them with the service account:

1. **Open Google Drive** in your browser
2. **Right-click** on the folder/file you want to check
3. Click **Share**
4. **Enter the service account email**:
   ```
   drive-checker-sa@your-project.iam.gserviceaccount.com
   ```
5. Set permission to **Viewer** (or Editor if needed)
6. Click **Send**

**Important**: Any file/folder NOT shared with this email will show as "not_shared" in the app.

## 🌐 Deploy to Render

### Step 1: Prepare for Deployment

1. **Create a Render account** at [render.com](https://render.com)

2. **Push your code to GitHub** (excluding `service-account.json`):
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

### Step 2: Create Web Service on Render

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Click **New +** → **Web Service**
3. Connect your GitHub repository
4. Configure:
   - **Name**: `gdrive-checker`
   - **Region**: Choose closest to your users
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**:
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command**:
     ```bash
     uvicorn main:app --host 0.0.0.0 --port $PORT
     ```
   - **Instance Type**: Free (or upgrade as needed)

### Step 3: Add Service Account Credentials

**Option A: Environment Variable (Recommended for Render)**

1. In Render Dashboard, go to your service → **Environment**
2. Add an environment variable:
   - **Key**: `GOOGLE_APPLICATION_CREDENTIALS_JSON`
   - **Value**: Paste the **entire contents** of your `service-account.json` file
3. Update `main.py` to handle this (see code below)

**Option B: Upload File via Secret Files**

1. In Render Dashboard, go to your service → **Environment**
2. Scroll to **Secret Files**
3. Add secret file:
   - **Filename**: `service-account.json`
   - **Contents**: Paste your JSON content
4. Add environment variable:
   - **Key**: `GOOGLE_APPLICATION_CREDENTIALS`
   - **Value**: `/etc/secrets/service-account.json`

### Step 4: Deploy

1. Click **Create Web Service**
2. Render will automatically deploy your app
3. Wait for deployment to complete
4. Access your app at: `https://gdrive-checker.onrender.com`

### Handling JSON Credentials in Environment (Code Update)

If using Option A, update `main.py` to handle JSON from environment variable:

```python
import json

# Add this function before get_drive_service()
def get_credentials():
    """Get credentials from file or environment variable."""
    # Try environment variable first (for Render deployment)
    credentials_json = os.getenv('GOOGLE_APPLICATION_CREDENTIALS_JSON')
    if credentials_json:
        credentials_dict = json.loads(credentials_json)
        return service_account.Credentials.from_service_account_info(
            credentials_dict, scopes=SCOPES
        )
    
    # Fall back to file
    if os.path.exists(SERVICE_ACCOUNT_FILE):
        return service_account.Credentials.from_service_account_file(
            SERVICE_ACCOUNT_FILE, scopes=SCOPES
        )
    
    raise Exception("No credentials found. Set GOOGLE_APPLICATION_CREDENTIALS_JSON or provide service-account.json")

# Update get_drive_service()
def get_drive_service():
    """Initialize and return Google Drive API service."""
    try:
        credentials = get_credentials()
        service = build('drive', 'v3', credentials=credentials)
        logger.info("Google Drive API service initialized successfully")
        return service
    except Exception as e:
        logger.error(f"Failed to initialize Google Drive API: {str(e)}")
        raise
```

## 📡 API Endpoints

### `POST /api/check-id`
Check a single Google Drive ID

**Request:**
```json
{
  "id": "1a2b3c4d5e6f7g8h9i"
}
```

**Response:**
```json
{
  "exists": true,
  "name": "My Folder",
  "type": "folder",
  "drive_url": "https://drive.google.com/drive/folders/1a2b3c4d5e6f7g8h9i",
  "access": "accessible",
  "parents": ["0AYxyz..."],
  "error": null
}
```

### `POST /api/check-bulk`
Check multiple IDs at once

**Request:**
```json
{
  "ids": ["id1", "id2", "id3"]
}
```

**Response:**
```json
{
  "results": [
    { "exists": true, "name": "File 1", ... },
    { "exists": false, "access": "not_found", ... }
  ],
  "total": 2
}
```

### `POST /api/file-tree`
Get folder structure (up to 2 levels deep)

**Request:**
```json
{
  "id": "folder-id-here"
}
```

**Response:**
```json
{
  "id": "folder-id",
  "name": "My Folder",
  "type": "folder",
  "children": [
    {
      "id": "file-id",
      "name": "document.pdf",
      "type": "file"
    }
  ]
}
```

## 🎨 Frontend Usage

1. **Single Check**:
   - Enter a Drive ID or full URL
   - Click "Check"
   - View metadata, access status, and direct link
   - Click "Copy Link" to copy the Drive URL

2. **Bulk Check**:
   - Expand "Bulk Check" section
   - Enter multiple IDs/URLs (one per line)
   - Click "Check All"
   - View all results at once

3. **File Tree Explorer**:
   - Expand "File Tree Explorer" section
   - Enter a folder ID/URL
   - Click "Explore"
   - View folder structure with nested files

## 🔒 Security Best Practices

1. **Never commit `service-account.json`** to version control
2. **Use environment variables** for production deployments
3. **Restrict service account permissions** to Drive API only
4. **Enable rate limiting** (already configured)
5. **Use HTTPS** in production (Render provides this automatically)
6. **Regularly rotate** service account keys

## 🛠️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to service account JSON | `service-account.json` |
| `GOOGLE_APPLICATION_CREDENTIALS_JSON` | JSON content (for cloud deployment) | None |
| `PORT` | Server port | `8000` |

### Rate Limits

- Single check: 60 requests/minute per IP
- Bulk check: 10 requests/minute per IP
- File tree: 10 requests/minute per IP

Adjust in `main.py` by modifying `@limiter.limit()` decorators.

## 🐛 Troubleshooting

### Error: "Failed to initialize Google Drive API"
- Ensure `service-account.json` exists and is valid
- Check that Drive API is enabled in Google Cloud Console
- Verify JSON file is not corrupted

### Error: "File/folder not shared with service account"
- Make sure you've shared the folder/file with the service account email
- Double-check the service account email in `service-account.json`
- Wait a few seconds after sharing for permissions to propagate

### Error: "File or folder not found"
- Verify the Drive ID is correct
- Ensure the file/folder hasn't been deleted
- Check if it's in Trash

### Deployment Issues on Render
- Verify build and start commands are correct
- Check logs for error messages
- Ensure all environment variables are set
- Make sure `requirements.txt` includes all dependencies

## 📦 Project Structure

```
gdrive-checker/
├── main.py                 # FastAPI backend
├── requirements.txt        # Python dependencies
├── .env.example           # Environment template
├── .gitignore             # Git ignore rules
├── README.md              # This file
├── service-account.json   # Service account credentials (DO NOT COMMIT!)
└── static/                # Frontend files
    ├── index.html         # Main HTML page
    ├── styles.css         # Styling
    └── script.js          # Frontend logic
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - feel free to use this project for any purpose.

## 💡 Tips

- **Bookmark your service account email** for easy sharing
- **Create a shared folder** that contains all files you want to check
- **Use bulk check** for analyzing multiple files at once
- **Monitor rate limits** if you have high traffic
- **Set up monitoring** on Render to track uptime

## 🙋 Support

If you encounter issues:

1. Check the troubleshooting section
2. Review application logs
3. Verify service account permissions
4. Check Google Drive API quotas

## 🔗 Useful Links

- [Google Drive API Documentation](https://developers.google.com/drive/api/v3/about-sdk)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Render Documentation](https://render.com/docs)
- [Google Cloud Console](https://console.cloud.google.com/)

---

**Built with ❤️ using FastAPI and Google Drive API**

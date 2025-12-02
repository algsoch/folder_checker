# 🔐 Google Drive Service Account Setup Guide

## Why Do You Need This?

The app currently works **perfectly with GitHub** without any setup! 🎉

However, if you want to check **Google Drive files**, you need to set up a service account. This is optional.

## ⚡ Quick Setup (5 minutes)

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Select a project"** → **"NEW PROJECT"**
3. Enter project name: `drive-checker`
4. Click **"CREATE"**

### Step 2: Enable Google Drive API

1. In your project, go to **"APIs & Services"** → **"Library"**
2. Search for **"Google Drive API"**
3. Click on it and press **"ENABLE"**

### Step 3: Create Service Account

1. Go to **"APIs & Services"** → **"Credentials"**
2. Click **"CREATE CREDENTIALS"** → **"Service account"**
3. Enter details:
   - **Name**: `drive-checker-bot`
   - **Description**: `Service account for checking Drive files`
4. Click **"CREATE AND CONTINUE"**
5. Skip optional steps (click **"DONE"**)

### Step 4: Download JSON Key

1. In **"Credentials"**, find your service account
2. Click on it → Go to **"KEYS"** tab
3. Click **"ADD KEY"** → **"Create new key"**
4. Choose **"JSON"** format
5. Click **"CREATE"** - a JSON file will download

### Step 5: Add JSON File to Project

1. **Rename** the downloaded file to: `service-account.json`
2. **Move** it to your project folder:
   ```
   gdrive-checker/
   ├── service-account.json  ← Put it here!
   ├── main.py
   ├── static/
   └── ...
   ```

### Step 6: Share Drive Files with Service Account

To check a Drive file/folder:

1. Open the file/folder in Google Drive
2. Click **"Share"**
3. Add the service account email (looks like):
   ```
   drive-checker-bot@your-project.iam.gserviceaccount.com
   ```
4. Give **"Viewer"** access
5. Click **"Send"**

## ✅ Test It!

Restart your server:
```bash
python main.py
```

Now you can check Drive files! 🎉

## 🚀 For Deployment (Render.com)

Instead of uploading `service-account.json`, use environment variable:

1. Open your `service-account.json` file
2. Copy the **entire contents**
3. In Render.com dashboard:
   - Go to your service
   - Click **"Environment"**
   - Add new variable:
     - **Key**: `GOOGLE_APPLICATION_CREDENTIALS_JSON`
     - **Value**: Paste the entire JSON contents
4. Save and redeploy

## 🔒 Security Tips

- ✅ **DO**: Keep `service-account.json` secret
- ✅ **DO**: Add `service-account.json` to `.gitignore`
- ✅ **DO**: Use environment variables for deployment
- ❌ **DON'T**: Commit the JSON file to GitHub
- ❌ **DON'T**: Share the JSON file publicly

## 💡 Current Status

Your app works great right now for:
- ✅ **GitHub** - No setup needed!
- ✅ **Bulk checking GitHub IDs**
- ✅ **File tree explorer for GitHub**

Only set up service account if you need Google Drive support!

## 📝 Need Help?

Check the service account email in your JSON file:
```json
{
  "client_email": "drive-checker-bot@your-project.iam.gserviceaccount.com"
}
```

This is the email you need to share Drive files with!

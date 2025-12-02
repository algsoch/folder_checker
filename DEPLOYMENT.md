# 🚀 Secure Deployment Guide

## ⚠️ CRITICAL: Security Checklist

Before deploying, ensure:
- ✅ `service_account.json` is in `.gitignore`
- ✅ Never commit credentials to Git
- ✅ Use environment variables for sensitive data
- ✅ Enable HTTPS on production server

---

## 📦 Deployment Options

### Option 1: Deploy to Render (Free Tier) ⭐ RECOMMENDED

**Why Render?**
- Free SSL certificate (HTTPS)
- Automatic deployments from Git
- Easy environment variable management
- No credit card required for free tier

**Steps:**

1. **Create Render Account**
   - Go to https://render.com
   - Sign up with GitHub

2. **Push Code to GitHub (WITHOUT service_account.json)**
   ```bash
   cd "/Users/viclkykumar/Library/CloudStorage/GoogleDrive-vickyiitbombay2@gmail.com/My Drive/drive_link/gdrive-checker"
   
   # Verify service_account.json is NOT tracked
   git status
   
   # If it shows up, run:
   git rm --cached service_account.json
   
   # Add and commit
   git add .
   git commit -m "Prepare for deployment"
   git push
   ```

3. **Create Web Service on Render**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     ```
     Name: drive-github-checker
     Environment: Python 3
     Build Command: pip install -r requirements.txt
     Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT
     ```

4. **Add Service Account as Environment Variable** 🔐
   - In Render dashboard, go to "Environment"
   - Click "Add Environment Variable"
   - **Method A (Recommended)**: Add as JSON string
     ```
     Key: SERVICE_ACCOUNT_JSON
     Value: <paste entire content of service_account.json>
     ```
   - **Method B**: Add as Base64
     ```bash
     # On your Mac, encode the file:
     base64 -i service_account.json | pbcopy
     
     # Then in Render:
     Key: SERVICE_ACCOUNT_BASE64
     Value: <paste from clipboard>
     ```

5. **Update main.py to Read from Environment**
   - See section below "Code Changes for Production"

6. **Deploy!**
   - Click "Create Web Service"
   - Wait for deployment (2-3 minutes)
   - Your app will be live at: `https://drive-github-checker.onrender.com`

---

### Option 2: Deploy to Railway

**Steps:**

1. **Create Railway Account**
   - Go to https://railway.app
   - Sign up with GitHub

2. **Deploy from GitHub**
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway auto-detects Python and deploys

3. **Add Service Account Environment Variable**
   - Go to Variables tab
   - Add `SERVICE_ACCOUNT_JSON` with the JSON content

4. **Your app will be live at**: `https://your-app.up.railway.app`

---

### Option 3: Deploy to Vercel (Serverless)

**Note**: Requires converting to serverless functions.

1. Install Vercel CLI:
   ```bash
   npm install -g vercel
   ```

2. Create `vercel.json`:
   ```json
   {
     "builds": [
       {
         "src": "main.py",
         "use": "@vercel/python"
       }
     ],
     "routes": [
       {
         "src": "/(.*)",
         "dest": "main.py"
       }
     ]
   }
   ```

3. Deploy:
   ```bash
   vercel --prod
   ```

4. Add environment variable:
   ```bash
   vercel env add SERVICE_ACCOUNT_JSON
   ```

---

## 🔧 Code Changes for Production

### Update `main.py` to read credentials from environment:

```python
# At the top of main.py, add:
import os
import json
import base64

# Update the service account loading section:
def get_service_account_info():
    """Load service account from environment variable or file"""
    # Try environment variable first (production)
    if 'SERVICE_ACCOUNT_JSON' in os.environ:
        return json.loads(os.environ['SERVICE_ACCOUNT_JSON'])
    
    # Try base64 encoded version
    if 'SERVICE_ACCOUNT_BASE64' in os.environ:
        decoded = base64.b64decode(os.environ['SERVICE_ACCOUNT_BASE64'])
        return json.loads(decoded)
    
    # Fallback to local file (development)
    if os.path.exists('service_account.json'):
        with open('service_account.json', 'r') as f:
            return json.load(f)
    
    return None

# Then update the check_drive_id function to use this:
try:
    service_account_info = get_service_account_info()
    if service_account_info:
        credentials = service_account.Credentials.from_service_account_info(
            service_account_info,
            scopes=['https://www.googleapis.com/auth/drive.readonly']
        )
        # ... rest of code
except Exception as e:
    # Handle missing credentials gracefully
    pass
```

---

## 🔒 Security Best Practices

### 1. **Never Commit Credentials**
```bash
# Check what will be committed:
git status

# If service_account.json appears:
git rm --cached service_account.json
echo "service_account.json" >> .gitignore
git add .gitignore
git commit -m "Remove credentials from tracking"
```

### 2. **Rotate Keys Regularly**
- Go to Google Cloud Console
- IAM & Admin → Service Accounts
- Delete old keys, create new ones every 90 days

### 3. **Limit Permissions**
- Service account should only have Drive read access
- Share specific folders with the service account email: `drive-checker-bot@gen-lang-client-0364079522.iam.gserviceaccount.com`

### 4. **Use HTTPS Only**
- All production deployments should use HTTPS
- Render/Railway provide this automatically

### 5. **Add CORS Protection**
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Restrict to your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 🧪 Testing Production Deployment

After deployment, test with:

```bash
# Replace with your actual deployed URL
DEPLOYED_URL="https://your-app.onrender.com"

# Test health endpoint
curl "$DEPLOYED_URL/"

# Test ID check
curl -X POST "$DEPLOYED_URL/api/check-id" \
  -H "Content-Type: application/json" \
  -d '{"id": "684d43c1-0b61-4d2d-bf0a-feafe3048f07"}'
```

---

## 📊 Monitoring

### Render
- Built-in logs and metrics
- Email alerts for downtime

### Railway
- Real-time logs
- Resource usage dashboard

### Vercel
- Analytics dashboard
- Function logs

---

## 🆘 Troubleshooting

### "Service account not found"
- Verify environment variable is set correctly
- Check no extra spaces/newlines in JSON

### "Module not found"
- Ensure `requirements.txt` includes all dependencies
- Check build logs on deployment platform

### "Connection refused"
- Verify `--host 0.0.0.0` in start command
- Check port binding (use `$PORT` variable)

---

## 💰 Cost Estimates

| Platform | Free Tier | Paid Plans |
|----------|-----------|------------|
| **Render** | 750 hours/month | From $7/month |
| **Railway** | $5 credit/month | Pay as you go |
| **Vercel** | 100 GB-hours | From $20/month |

**Recommendation**: Start with Render's free tier for this project.

---

## 🔄 Continuous Deployment

Once set up, any push to main branch will auto-deploy:

```bash
# Make changes
git add .
git commit -m "Update feature"
git push

# Render/Railway will automatically deploy
```

---

## 📝 Environment Variables Summary

Required for production:

```
SERVICE_ACCOUNT_JSON=<entire JSON content>
# OR
SERVICE_ACCOUNT_BASE64=<base64 encoded JSON>
```

Optional:
```
PORT=8000  # Usually set by platform
LOG_LEVEL=info
```

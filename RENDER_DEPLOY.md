# Render.com Configuration Guide

## Quick Deploy to Render

### 1. Connect Repository
1. Sign up/login at [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub/GitLab repository

### 2. Service Configuration

**Basic Settings:**
- Name: `gdrive-checker`
- Region: Choose closest to your users
- Branch: `main`
- Runtime: `Python 3`

**Build Settings:**
- Build Command: `pip install -r requirements.txt`
- Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

**Advanced Settings:**
- Auto-Deploy: Yes (recommended)
- Health Check Path: `/health`

### 3. Environment Variables

Add the following environment variable in Render Dashboard:

**Method 1: JSON in Environment Variable (Recommended)**
```
Key: GOOGLE_APPLICATION_CREDENTIALS_JSON
Value: <paste entire contents of service-account.json>
```

**Method 2: Secret Files**
1. Go to "Environment" tab
2. Scroll to "Secret Files"
3. Add file:
   - Filename: `service-account.json`
   - Contents: <paste JSON content>
4. Add environment variable:
   ```
   Key: GOOGLE_APPLICATION_CREDENTIALS
   Value: /etc/secrets/service-account.json
   ```

### 4. Deploy

Click "Create Web Service" and wait for deployment to complete.

Your app will be available at: `https://YOUR-SERVICE-NAME.onrender.com`

## Render.yaml (Optional - Infrastructure as Code)

For automated deployments, you can add `render.yaml` to your repository:

```yaml
services:
  - type: web
    name: gdrive-checker
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: GOOGLE_APPLICATION_CREDENTIALS_JSON
        sync: false
    healthCheckPath: /health
```

## Free Tier Limitations

- Service spins down after 15 minutes of inactivity
- First request after spin-down may take 30-60 seconds
- 750 hours/month free

## Upgrade Options

For production use, consider:
- **Starter Plan** ($7/month): Always on, better performance
- **Standard Plan** ($25/month): Horizontal scaling, more resources

## Monitoring

Render provides:
- Real-time logs
- Metrics dashboard
- Email alerts for failures
- Custom health checks

## Troubleshooting

### Build Failures
- Check build logs for missing dependencies
- Ensure `requirements.txt` is correct
- Verify Python version compatibility

### Runtime Errors
- Check application logs
- Verify environment variables are set
- Test credentials JSON is valid

### Slow First Request
- Normal for free tier (cold start)
- Upgrade to Starter plan for always-on service

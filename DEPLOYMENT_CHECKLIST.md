# 📋 Deployment Checklist

Use this checklist to ensure everything is ready before deploying to production.

## Pre-Deployment Checklist

### 1. Google Cloud Setup
- [ ] Google Cloud Project created
- [ ] Project billing enabled (if needed)
- [ ] Google Drive API enabled
- [ ] Service Account created
- [ ] Service Account JSON key downloaded
- [ ] Service Account email noted and saved
- [ ] Test folder created in Google Drive
- [ ] Test folder shared with Service Account

### 2. Local Development
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] `service-account.json` placed in project root
- [ ] Server starts without errors (`python main.py`)
- [ ] Health endpoint accessible (http://localhost:8000/health)
- [ ] Frontend loads correctly (http://localhost:8000)
- [ ] Single ID check works
- [ ] Bulk check works
- [ ] File tree explorer works
- [ ] All manual tests pass
- [ ] Automated tests pass (`python test_api.py`)

### 3. Code Quality
- [ ] No hardcoded credentials in code
- [ ] Environment variables properly configured
- [ ] `.gitignore` includes `service-account.json`
- [ ] Error handling implemented for all endpoints
- [ ] Logging configured and working
- [ ] Rate limiting tested
- [ ] API documentation accessible (/docs)

### 4. Security
- [ ] Service account has minimum required permissions
- [ ] No sensitive data in error messages
- [ ] CORS configured appropriately
- [ ] Rate limits set to prevent abuse
- [ ] Service account JSON not committed to Git
- [ ] Environment variables used for credentials

### 5. Version Control
- [ ] Git repository initialized
- [ ] All files committed (except service-account.json)
- [ ] `.gitignore` configured correctly
- [ ] Repository pushed to GitHub/GitLab
- [ ] README.md complete and accurate
- [ ] All documentation up to date

## Render Deployment Checklist

### 1. Account Setup
- [ ] Render account created
- [ ] Payment method added (if using paid tier)
- [ ] GitHub/GitLab connected to Render

### 2. Service Configuration
- [ ] Web Service created
- [ ] Repository connected
- [ ] Branch selected (usually `main`)
- [ ] Runtime set to Python 3
- [ ] Build command configured: `pip install -r requirements.txt`
- [ ] Start command configured: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- [ ] Region selected (closest to users)

### 3. Environment Variables
- [ ] `GOOGLE_APPLICATION_CREDENTIALS_JSON` added
- [ ] JSON content properly formatted (no extra quotes)
- [ ] All required environment variables set
- [ ] Variables marked as secret/hidden

### 4. Deployment
- [ ] Initial deploy triggered
- [ ] Build logs checked for errors
- [ ] Deploy completed successfully
- [ ] Service URL noted and saved
- [ ] Health check enabled (path: `/health`)

### 5. Post-Deployment Testing
- [ ] Production URL accessible
- [ ] Health endpoint responds correctly
- [ ] Frontend loads without errors
- [ ] Can check Drive IDs successfully
- [ ] Bulk check works in production
- [ ] File tree explorer works
- [ ] Copy link functionality works
- [ ] Error handling works correctly
- [ ] Rate limiting enforced

### 6. Monitoring
- [ ] Logs accessible and readable
- [ ] No errors in production logs
- [ ] Response times acceptable (<1 second)
- [ ] Memory usage normal (<200MB)
- [ ] CPU usage reasonable
- [ ] Uptime monitoring configured

## Alternative Deployment (Railway/Heroku)

### Railway
- [ ] Railway account created
- [ ] New project created
- [ ] GitHub repo connected
- [ ] Environment variables added
- [ ] Domain configured (optional)
- [ ] Deployment successful

### Heroku
- [ ] Heroku account created
- [ ] Heroku CLI installed
- [ ] App created: `heroku create`
- [ ] Buildpack set: `heroku buildpacks:set heroku/python`
- [ ] Config vars set: `heroku config:set GOOGLE_APPLICATION_CREDENTIALS_JSON="..."`
- [ ] Deployed: `git push heroku main`
- [ ] Logs checked: `heroku logs --tail`

## Production Readiness Checklist

### Performance
- [ ] Response times < 1 second for single checks
- [ ] Handles concurrent requests (test with 10+ users)
- [ ] No memory leaks (monitor over 24 hours)
- [ ] Database queries optimized (if using database)
- [ ] Static files served efficiently

### Reliability
- [ ] Graceful error handling for all scenarios
- [ ] Service restarts automatically on crash
- [ ] Health check endpoint always responsive
- [ ] Proper logging for debugging
- [ ] Backup plan for service account credentials

### Security
- [ ] HTTPS enabled (automatic on Render)
- [ ] Rate limiting prevents abuse
- [ ] No sensitive data exposed in logs
- [ ] Input validation on all endpoints
- [ ] Service account permissions minimal

### Monitoring
- [ ] Uptime monitoring configured (UptimeRobot, Pingdom)
- [ ] Error tracking enabled (Sentry, optional)
- [ ] Log aggregation configured
- [ ] Alerts set up for downtime
- [ ] Performance metrics tracked

## Going Live Checklist

### Communication
- [ ] Service URL shared with team
- [ ] Service account email documented
- [ ] Usage instructions provided
- [ ] Support contact established
- [ ] Feedback mechanism in place

### Documentation
- [ ] README updated with production URL
- [ ] API documentation accessible
- [ ] Troubleshooting guide available
- [ ] Change log maintained
- [ ] Version number updated

### Maintenance Plan
- [ ] Update schedule defined
- [ ] Backup strategy documented
- [ ] Rollback procedure defined
- [ ] Key rotation schedule set
- [ ] Support process established

## Common Issues to Check

### Before Deploying
- [ ] All tests pass locally
- [ ] No commented-out code
- [ ] No debug prints in production code
- [ ] Requirements.txt includes all dependencies
- [ ] No deprecated dependencies

### After Deploying
- [ ] No 500 errors in logs
- [ ] No missing static files
- [ ] Environment variables loaded correctly
- [ ] Service account authentication works
- [ ] All features functional

## Final Sign-Off

### Technical Review
- [ ] Code reviewed by another developer (if team project)
- [ ] Security review completed
- [ ] Performance tested
- [ ] Documentation reviewed
- [ ] Deployment tested on staging (optional)

### Business Review
- [ ] Stakeholders informed
- [ ] Launch date confirmed
- [ ] Support team trained
- [ ] Success metrics defined
- [ ] Go/no-go decision made

## Post-Launch

### Week 1
- [ ] Monitor logs daily
- [ ] Check error rates
- [ ] Gather user feedback
- [ ] Address critical issues
- [ ] Optimize based on usage

### Month 1
- [ ] Review usage patterns
- [ ] Optimize performance
- [ ] Update documentation
- [ ] Plan feature enhancements
- [ ] Evaluate costs vs. usage

---

## Quick Reference

### Commands
```bash
# Local testing
python main.py
python test_api.py

# Git operations
git add .
git commit -m "message"
git push origin main

# Check logs (Render)
# View in Render Dashboard → Logs

# Health check
curl https://your-app.onrender.com/health
```

### Important URLs
- **Google Cloud Console**: https://console.cloud.google.com/
- **Render Dashboard**: https://dashboard.render.com/
- **API Docs (local)**: http://localhost:8000/docs
- **API Docs (prod)**: https://your-app.onrender.com/docs

### Support Contacts
- Service Owner: _____________
- Technical Lead: _____________
- Google Cloud Admin: _____________

---

**✅ Once all items are checked, you're ready to deploy!**

Last updated: 2024

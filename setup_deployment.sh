#!/bin/bash

# 🚀 Deployment Setup Script
# This script prepares your app for secure deployment

set -e  # Exit on error

echo "🔐 Starting secure deployment setup..."

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    echo -e "${RED}❌ Error: main.py not found. Run this script from the project root.${NC}"
    exit 1
fi

# Step 1: Initialize Git repository if not already done
echo -e "\n${YELLOW}Step 1: Initializing Git repository...${NC}"
if [ ! -d ".git" ]; then
    git init
    echo -e "${GREEN}✓ Git repository initialized${NC}"
else
    echo -e "${GREEN}✓ Git repository already exists${NC}"
fi

# Step 2: Verify .gitignore
echo -e "\n${YELLOW}Step 2: Verifying .gitignore...${NC}"
if grep -q "service_account.json" .gitignore; then
    echo -e "${GREEN}✓ service_account.json is in .gitignore${NC}"
else
    echo -e "${RED}❌ WARNING: service_account.json not found in .gitignore!${NC}"
    echo -e "${YELLOW}Adding it now...${NC}"
    echo "service_account.json" >> .gitignore
fi

# Step 3: Check if service_account.json exists
echo -e "\n${YELLOW}Step 3: Checking for service account credentials...${NC}"
if [ -f "service_account.json" ]; then
    echo -e "${GREEN}✓ service_account.json found${NC}"
    
    # Verify it's not in Git
    if git ls-files --error-unmatch service_account.json 2>/dev/null; then
        echo -e "${RED}❌ CRITICAL: service_account.json is tracked by Git!${NC}"
        echo -e "${YELLOW}Removing it from Git (file will remain on disk)...${NC}"
        git rm --cached service_account.json
        echo -e "${GREEN}✓ Removed from Git tracking${NC}"
    else
        echo -e "${GREEN}✓ service_account.json is NOT tracked by Git${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  service_account.json not found - you'll need to set it as environment variable${NC}"
fi

# Step 4: Create environment variable template
echo -e "\n${YELLOW}Step 4: Creating environment variable template...${NC}"
if [ -f "service_account.json" ]; then
    # Create a safe copy for deployment platforms
    echo "SERVICE_ACCOUNT_JSON=$(cat service_account.json | tr -d '\n')" > .env.template
    echo -e "${GREEN}✓ Created .env.template${NC}"
    echo -e "${YELLOW}Copy the content of .env.template to your deployment platform's environment variables${NC}"
    
    # Create base64 version too
    BASE64_VALUE=$(base64 -i service_account.json | tr -d '\n')
    echo "SERVICE_ACCOUNT_BASE64=$BASE64_VALUE" > .env.base64.template
    echo -e "${GREEN}✓ Created .env.base64.template (alternative format)${NC}"
fi

# Step 5: Add all files to Git (except ignored ones)
echo -e "\n${YELLOW}Step 5: Adding files to Git...${NC}"
git add .
echo -e "${GREEN}✓ Files added${NC}"

# Step 6: Show what will be committed
echo -e "\n${YELLOW}Step 6: Files ready to commit:${NC}"
git status --short

# Step 7: Final security check
echo -e "\n${YELLOW}Step 7: Final security check...${NC}"
if git diff --cached --name-only | grep -q "service_account.json"; then
    echo -e "${RED}❌ CRITICAL ERROR: service_account.json is about to be committed!${NC}"
    echo -e "${RED}Aborting! Fix .gitignore and try again.${NC}"
    exit 1
fi

if git diff --cached --name-only | grep -q ".env.template"; then
    echo -e "${YELLOW}⚠️  WARNING: .env.template contains credentials!${NC}"
    echo -e "${YELLOW}This is intentional - you'll copy this to deployment platform manually${NC}"
    echo -e "${YELLOW}NEVER commit this to a public repository!${NC}"
fi

echo -e "${GREEN}✓ Security check passed${NC}"

# Step 8: Create initial commit
echo -e "\n${YELLOW}Step 8: Creating initial commit...${NC}"
read -p "Create initial commit? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    git commit -m "Initial commit: Drive & GitHub checker app

- FastAPI backend with dual-service support
- GitHub integration (default: Naman-Bhalla/easy_tasks_data_files)
- Google Drive integration (service account)
- Secure credential handling via environment variables
- File tree explorer with download buttons
- Rate limiting and CORS configured"
    echo -e "${GREEN}✓ Initial commit created${NC}"
fi

# Step 9: Instructions
echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}🎉 Deployment setup complete!${NC}"
echo -e "${GREEN}========================================${NC}"

echo -e "\n${YELLOW}Next steps for deployment:${NC}"
echo -e "\n1. ${YELLOW}Create a GitHub repository:${NC}"
echo -e "   - Go to https://github.com/new"
echo -e "   - Create a new repository (make it PRIVATE if using .env.template)"
echo -e "   - Don't initialize with README"

echo -e "\n2. ${YELLOW}Push to GitHub:${NC}"
echo -e "   ${GREEN}git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git${NC}"
echo -e "   ${GREEN}git branch -M main${NC}"
echo -e "   ${GREEN}git push -u origin main${NC}"

echo -e "\n3. ${YELLOW}Deploy to Render:${NC}"
echo -e "   - Go to https://render.com"
echo -e "   - Click 'New +' → 'Web Service'"
echo -e "   - Connect your GitHub repository"
echo -e "   - Set build command: ${GREEN}pip install -r requirements.txt${NC}"
echo -e "   - Set start command: ${GREEN}uvicorn main:app --host 0.0.0.0 --port \$PORT${NC}"
echo -e "   - Add environment variable:"
echo -e "     Key: ${GREEN}SERVICE_ACCOUNT_JSON${NC}"
echo -e "     Value: ${GREEN}<copy from .env.template>${NC}"

echo -e "\n4. ${YELLOW}IMPORTANT: Clean up sensitive files${NC}"
echo -e "   ${RED}DO NOT commit .env.template or .env.base64.template to public repos!${NC}"
echo -e "   You can delete them after deployment:"
echo -e "   ${GREEN}rm .env.template .env.base64.template${NC}"

echo -e "\n${YELLOW}📚 For detailed instructions, see: DEPLOYMENT.md${NC}"
echo -e "${YELLOW}🔒 For security best practices, see: DEPLOYMENT.md (Security section)${NC}"

echo -e "\n${GREEN}✓ Setup complete!${NC}\n"

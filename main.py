"""
Google Drive & GitHub Folder/File Checker API
Checks both Google Drive (with Service Account) and GitHub (public repos)
without requiring user login.
"""

import os
import re
import json
import base64
import logging
import requests
from typing import Optional, List, Dict, Any
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Try to import Google Drive API (optional if only using GitHub)
try:
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_DRIVE_AVAILABLE = True
    logger.info("Google Drive API libraries available")
except ImportError:
    GOOGLE_DRIVE_AVAILABLE = False
    logger.warning("Google Drive API libraries not available - Drive features disabled")

# Initialize FastAPI app
app = FastAPI(
    title="Drive & GitHub Checker API",
    description="Check Google Drive and GitHub folder/file metadata",
    version="2.0.0"
)

# Configuration
DEFAULT_GITHUB_REPO = {
    "owner": "Naman-Bhalla",
    "repo": "easy_tasks_data_files",
    "branch": "main"
}
DEFAULT_DRIVE_FOLDER = os.getenv('DEFAULT_DRIVE_FOLDER')  # Optional default Drive folder

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Google Drive API scopes
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

# Service account credentials file (fallback for local development)
SERVICE_ACCOUNT_FILE = 'service_account.json'

def get_service_account_info():
    """
    Load service account credentials from multiple sources (in order of priority):
    1. SERVICE_ACCOUNT_JSON environment variable (full JSON as string)
    2. SERVICE_ACCOUNT_BASE64 environment variable (base64 encoded JSON)
    3. Local service_account.json file (development only)
    
    Returns dict with service account info or None if not found.
    """
    # Try SERVICE_ACCOUNT_JSON environment variable (RECOMMENDED FOR PRODUCTION)
    if 'SERVICE_ACCOUNT_JSON' in os.environ:
        try:
            logger.info("Loading service account from SERVICE_ACCOUNT_JSON env var")
            return json.loads(os.environ['SERVICE_ACCOUNT_JSON'])
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse SERVICE_ACCOUNT_JSON: {e}")
            raise ValueError("Invalid JSON in SERVICE_ACCOUNT_JSON environment variable")
    
    # Try SERVICE_ACCOUNT_BASE64 environment variable
    if 'SERVICE_ACCOUNT_BASE64' in os.environ:
        try:
            logger.info("Loading service account from SERVICE_ACCOUNT_BASE64 env var")
            decoded = base64.b64decode(os.environ['SERVICE_ACCOUNT_BASE64'])
            return json.loads(decoded)
        except Exception as e:
            logger.error(f"Failed to decode SERVICE_ACCOUNT_BASE64: {e}")
            raise ValueError("Invalid base64 in SERVICE_ACCOUNT_BASE64 environment variable")
    
    # Fallback to local file (development only)
    if os.path.exists(SERVICE_ACCOUNT_FILE):
        logger.info(f"Loading service account from local file: {SERVICE_ACCOUNT_FILE}")
        logger.warning("⚠️  Using local service account file - not recommended for production!")
        try:
            with open(SERVICE_ACCOUNT_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to read {SERVICE_ACCOUNT_FILE}: {e}")
            return None
    
    logger.warning("No service account credentials found - Drive features will be limited")
    return None

def get_credentials():
    """Get Google Drive API credentials."""
    if not GOOGLE_DRIVE_AVAILABLE:
        raise Exception("Google Drive API libraries not installed")
    
    service_account_info = get_service_account_info()
    if not service_account_info:
        raise Exception(
            "No Google Drive credentials found. Set SERVICE_ACCOUNT_JSON environment "
            "variable or provide service_account.json file for local development."
        )
    
    try:
        credentials = service_account.Credentials.from_service_account_info(
            service_account_info, 
            scopes=SCOPES
        )
        logger.info("✓ Google Drive credentials loaded successfully")
        return credentials
    except Exception as e:
        logger.error(f"Failed to create credentials from service account info: {e}")
        raise

# Initialize Google Drive API client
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

# Request/Response Models
class CheckIDRequest(BaseModel):
    id: str
    github_repo: Optional[str] = None  # Optional custom GitHub repo in format "owner/repo"
    drive_folder: Optional[str] = None  # Optional custom Drive folder ID = Field(..., description="Google Drive or GitHub file/folder ID or full URL")

class CheckIDResponse(BaseModel):
    exists: bool
    name: Optional[str] = None
    type: Optional[str] = None  # "folder" or "file"
    drive_url: Optional[str] = None
    github_url: Optional[str] = None
    access: str  # "accessible", "not_shared", "not_found", "github_public"
    parents: Optional[List[str]] = None
    source: str = "unknown"  # "google_drive", "github", "both", "unknown"
    suggestion: Optional[str] = None
    error: Optional[str] = None
    checked_locations: Optional[List[dict]] = None  # List of where we checked

class BulkCheckRequest(BaseModel):
    ids: List[str] = Field(..., description="List of IDs or URLs")
    github_repo: Optional[str] = None  # Optional custom GitHub repo
    drive_folder: Optional[str] = None  # Optional custom Drive folder

class FileTreeNode(BaseModel):
    id: str
    name: str
    type: str
    children: List['FileTreeNode'] = []

# Helper functions for URL detection and extraction
def detect_url_type(input_str: str) -> str:
    """Detect if input is Google Drive or GitHub URL."""
    if 'github.com' in input_str:
        return 'github'
    elif 'drive.google.com' in input_str:
        return 'google_drive'
    else:
        return 'unknown'

def extract_github_info(input_str: str) -> Optional[Dict[str, str]]:
    """Extract GitHub repo owner, name, and folder path from URL or format."""
    # Pattern: https://github.com/owner/repo/tree/branch/path
    github_pattern = r'github\.com/([^/]+)/([^/]+)(?:/tree/([^/]+)/(.+))?'
    match = re.search(github_pattern, input_str)
    
    if match:
        owner = match.group(1)
        repo = match.group(2)
        branch = match.group(3) or 'main'
        path = match.group(4) or ''
        
        return {
            'owner': owner,
            'repo': repo,
            'branch': branch,
            'path': path,
            'url': f"https://github.com/{owner}/{repo}/tree/{branch}/{path}" if path else f"https://github.com/{owner}/{repo}"
        }
    
    return None

def check_github_path(owner: str, repo: str, path: str = '', branch: str = 'main') -> CheckIDResponse:
    """Check if GitHub repository/folder exists using GitHub API."""
    try:
        # Try GitHub API to check if path exists
        api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
        params = {'ref': branch} if branch else {}
        
        response = requests.get(api_url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check if it's a file or directory
            if isinstance(data, list):
                # It's a directory
                github_url = f"https://github.com/{owner}/{repo}/tree/{branch}/{path}" if path else f"https://github.com/{owner}/{repo}"
                
                return CheckIDResponse(
                    exists=True,
                    name=path.split('/')[-1] if path else repo,
                    type="folder",
                    github_url=github_url,
                    access="github_public",
                    source="github",
                    suggestion="This is a public GitHub repository/folder",
                    error=None
                )
            else:
                # It's a file
                github_url = f"https://github.com/{owner}/{repo}/blob/{branch}/{path}"
                
                return CheckIDResponse(
                    exists=True,
                    name=data.get('name'),
                    type="file",
                    github_url=github_url,
                    access="github_public",
                    source="github",
                    suggestion="This is a public GitHub file",
                    error=None
                )
        
        elif response.status_code == 404:
            return CheckIDResponse(
                exists=False,
                access="not_found",
                source="github",
                suggestion="GitHub path not found. Try checking if the repository is private or the path is correct.",
                error="GitHub repository/path not found or is private"
            )
        else:
            return CheckIDResponse(
                exists=False,
                access="error",
                source="github",
                suggestion="GitHub API error. The repository might be private or rate limit exceeded.",
                error=f"GitHub API returned status {response.status_code}"
            )
            
    except requests.exceptions.Timeout:
        return CheckIDResponse(
            exists=False,
            access="error",
            source="github",
            error="Request to GitHub timed out"
        )
    except Exception as e:
        logger.error(f"Error checking GitHub: {str(e)}")
        return CheckIDResponse(
            exists=False,
            access="error",
            source="github",
            error=f"Error checking GitHub: {str(e)}"
        )

async def check_id_in_default_locations(file_id: str, github_repo: Optional[str] = None, drive_folder: Optional[str] = None) -> CheckIDResponse:
    """
    Check a file ID in both default GitHub repo and Drive folder.
    This is used when user just enters an ID without full URL.
    """
    checked_locations = []
    github_result = None
    drive_result = None
    
    # Determine which GitHub repo to use
    if github_repo:
        parts = github_repo.split('/')
        if len(parts) >= 2:
            repo_info = {"owner": parts[0], "repo": parts[1], "branch": "main"}
        else:
            repo_info = DEFAULT_GITHUB_REPO
    else:
        repo_info = DEFAULT_GITHUB_REPO
    
    # 1. Check GitHub default repo
    github_path = f"{repo_info['owner']}/{repo_info['repo']}/{repo_info['branch']}/{file_id}"
    github_url_to_check = f"https://github.com/{github_path}"
    
    checked_locations.append({
        "service": "GitHub",
        "location": f"{repo_info['owner']}/{repo_info['repo']}",
        "path": file_id
    })
    
    github_result = check_github_path(
        repo_info["owner"],
        repo_info["repo"],
        file_id,
        repo_info["branch"]
    )
    
    # 2. Check Google Drive (if available and folder specified)
    if GOOGLE_DRIVE_AVAILABLE:
        try:
            service = get_drive_service()
            # If drive_folder specified, check in that folder, otherwise check as direct ID
            if drive_folder:
                checked_locations.append({
                    "service": "Google Drive",
                    "location": "Custom folder",
                    "folder_id": drive_folder
                })
                # TODO: Implement folder search
                drive_result = get_file_metadata(service, file_id)
            else:
                checked_locations.append({
                    "service": "Google Drive",
                    "location": "Direct ID check"
                })
                drive_result = get_file_metadata(service, file_id)
        except Exception as e:
            logger.error(f"Drive check failed: {str(e)}")
            checked_locations.append({
                "service": "Google Drive",
                "location": "Error",
                "error": str(e)
            })
    
    # Combine results
    if github_result and github_result.exists:
        # Found in GitHub!
        return CheckIDResponse(
            exists=True,
            name=github_result.name,
            type=github_result.type,
            github_url=github_result.github_url,
            drive_url=drive_result.drive_url if drive_result and drive_result.exists else None,
            access=github_result.access,
            source="both" if (drive_result and drive_result.exists) else "github",
            suggestion=f"Found in GitHub: {repo_info['owner']}/{repo_info['repo']}",
            checked_locations=checked_locations
        )
    elif drive_result and drive_result.exists:
        # Found in Drive only
        return CheckIDResponse(
            exists=True,
            name=drive_result.name,
            type=drive_result.type,
            drive_url=drive_result.drive_url,
            github_url=f"https://github.com/{github_path}",  # Suggest GitHub URL
            access=drive_result.access,
            source="google_drive",
            suggestion=f"Found in Google Drive. Not found in GitHub ({repo_info['owner']}/{repo_info['repo']})",
            checked_locations=checked_locations
        )
    else:
        # Not found in either
        return CheckIDResponse(
            exists=False,
            access="not_found",
            github_url=f"https://github.com/{github_path}",
            source="both",
            suggestion=f"Not found in GitHub ({repo_info['owner']}/{repo_info['repo']}) or Google Drive. Check the ID or try a different repo.",
            error=f"ID '{file_id}' not found in default locations",
            checked_locations=checked_locations
        )

# Helper functions
def extract_drive_id(input_str: str) -> str:
    """Extract Google Drive ID from URL or return the ID itself."""
    # Pattern for folder URLs: https://drive.google.com/drive/folders/{ID}
    folder_pattern = r'drive\.google\.com/drive/folders/([a-zA-Z0-9_-]+)'
    # Pattern for file URLs: https://drive.google.com/file/d/{ID}/
    file_pattern = r'drive\.google\.com/file/d/([a-zA-Z0-9_-]+)'
    # Pattern for open URLs: https://drive.google.com/open?id={ID}
    open_pattern = r'drive\.google\.com/open\?id=([a-zA-Z0-9_-]+)'
    
    for pattern in [folder_pattern, file_pattern, open_pattern]:
        match = re.search(pattern, input_str)
        if match:
            return match.group(1)
    
    # If no pattern matches, assume it's already an ID
    return input_str.strip()

def get_file_metadata(service, file_id: str) -> CheckIDResponse:
    """Get metadata for a Google Drive file/folder."""
    if not GOOGLE_DRIVE_AVAILABLE:
        return CheckIDResponse(
            exists=False,
            access="error",
            source="google_drive",
            suggestion="Google Drive API not available. Install google-auth and google-api-python-client.",
            error="Google Drive libraries not installed"
        )
    
    try:
        # Request file metadata
        file = service.files().get(
            fileId=file_id,
            fields="id,name,mimeType,parents,webViewLink"
        ).execute()
        
        # Determine if it's a folder or file
        mime_type = file.get('mimeType', '')
        is_folder = mime_type == 'application/vnd.google-apps.folder'
        
        return CheckIDResponse(
            exists=True,
            name=file.get('name'),
            type="folder" if is_folder else "file",
            drive_url=file.get('webViewLink'),
            access="accessible",
            parents=file.get('parents', []),
            source="google_drive",
            suggestion="File accessible via Google Drive",
            error=None
        )
    
    except Exception as e:
        # Check if it's HttpError
        if GOOGLE_DRIVE_AVAILABLE and 'HttpError' in str(type(e)):
            logger.warning(f"HttpError for file_id {file_id}: {str(e)}")
            
            error_str = str(e)
            if '404' in error_str:
                return CheckIDResponse(
                    exists=False,
                    access="not_found",
                    source="google_drive",
                    suggestion="File not found. Try GitHub if this is a GitHub URL instead.",
                    error="File or folder not found"
                )
            elif '403' in error_str:
                return CheckIDResponse(
                    exists=True,
                    access="not_shared",
                    source="google_drive",
                    suggestion="File exists but not shared with service account. Share it or try GitHub if applicable.",
                    error="File/folder not shared with service account"
                )
            else:
                return CheckIDResponse(
                    exists=False,
                    access="error",
                    source="google_drive",
                    suggestion="API error. Check your service account credentials.",
                    error=f"API error: {str(e)}"
                )
        else:
            logger.error(f"Unexpected error for file_id {file_id}: {str(e)}")
            return CheckIDResponse(
                exists=False,
                access="error",
                source="google_drive",
                suggestion="Unexpected error. Check logs for details.",
                error=f"Unexpected error: {str(e)}"
            )

def get_folder_contents(service, folder_id: str, max_depth: int = 2, current_depth: int = 0) -> Optional[FileTreeNode]:
    """Recursively get folder contents (optional feature)."""
    if current_depth >= max_depth:
        return None
    
    try:
        # Get folder metadata
        folder = service.files().get(
            fileId=folder_id,
            fields="id,name,mimeType"
        ).execute()
        
        node = FileTreeNode(
            id=folder['id'],
            name=folder['name'],
            type="folder" if folder['mimeType'] == 'application/vnd.google-apps.folder' else "file",
            children=[]
        )
        
        # Get children if it's a folder
        if folder['mimeType'] == 'application/vnd.google-apps.folder':
            results = service.files().list(
                q=f"'{folder_id}' in parents and trashed=false",
                fields="files(id,name,mimeType)",
                pageSize=100
            ).execute()
            
            items = results.get('files', [])
            for item in items:
                if item['mimeType'] == 'application/vnd.google-apps.folder':
                    child_node = get_folder_contents(service, item['id'], max_depth, current_depth + 1)
                    if child_node:
                        node.children.append(child_node)
                else:
                    node.children.append(FileTreeNode(
                        id=item['id'],
                        name=item['name'],
                        type="file"
                    ))
        
        return node
    
    except Exception as e:
        logger.error(f"Error getting folder contents for {folder_id}: {str(e)}")
        return None

# API Endpoints
@app.get("/")
async def root():
    """Serve the frontend."""
    return FileResponse('static/index.html')

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Google Drive Checker"}

@app.post("/api/check-id", response_model=CheckIDResponse)
@limiter.limit("60/minute")
async def check_drive_id(request: Request, payload: CheckIDRequest):
    """
    Check a file/folder ID in default GitHub repo and Google Drive.
    
    When user enters just an ID (like "2ac01724-77a1-4edc-980f-5f39ef38e7d7"):
    - Checks in default GitHub repo: Naman-Bhalla/easy_tasks_data_files
    - Checks in Google Drive (if credentials available)
    - Returns results from both with links
    
    User can also provide full URLs for specific checking.
    """
    logger.info(f"Checking ID: {payload.id}")
    
    # Detect URL type
    url_type = detect_url_type(payload.id)
    logger.info(f"Detected URL type: {url_type}")
    
    # If it's a full GitHub URL, check that specific path
    if url_type == 'github':
        github_info = extract_github_info(payload.id)
        if github_info:
            logger.info(f"Checking specific GitHub URL: {github_info['owner']}/{github_info['repo']}/{github_info['path']}")
            result = check_github_path(
                github_info['owner'],
                github_info['repo'],
                github_info['path'],
                github_info['branch']
            )
            
            if not result.exists:
                result.suggestion = "GitHub path not found. Try checking in default repo or Google Drive."
            
            return result
    
    # If it's a full Drive URL, check that specific file
    elif url_type == 'google_drive':
        file_id = extract_drive_id(payload.id)
        logger.info(f"Checking specific Drive ID from URL: {file_id}")
        
        if not GOOGLE_DRIVE_AVAILABLE:
            return CheckIDResponse(
                exists=False,
                access="error",
                source="google_drive",
                suggestion="Google Drive API not available. Try GitHub URLs or install Google libraries.",
                error="Google Drive libraries not installed"
            )
        
        try:
            service = get_drive_service()
            result = get_file_metadata(service, file_id)
            
            if not result.exists:
                result.suggestion = "Drive file not found. Try checking in default GitHub repo."
            
            return result
            
        except Exception as e:
            logger.error(f"Drive service error: {str(e)}")
            return CheckIDResponse(
                exists=False,
                access="error",
                source="google_drive",
                suggestion="Service account not configured. Try GitHub URLs instead.",
                error="Google Drive service account not configured"
            )
    
    # If it's just an ID (unknown type), check BOTH default locations
    else:
        clean_id = payload.id.strip()
        logger.info(f"Checking ID in default locations: {clean_id}")
        
        result = await check_id_in_default_locations(
            clean_id,
            github_repo=payload.github_repo,
            drive_folder=payload.drive_folder
        )
        
        return result

@app.post("/api/check-bulk")
@limiter.limit("10/minute")
async def check_bulk_ids(request: Request, payload: BulkCheckRequest):
    """
    Check multiple IDs in bulk across default GitHub repo and Drive.
    
    For each ID entered, checks both:
    - Default GitHub repo (Naman-Bhalla/easy_tasks_data_files)
    - Google Drive (if credentials available)
    
    Returns full URLs for found files.
    """
    logger.info(f"Bulk checking {len(payload.ids)} IDs")
    
    results = []
    for file_id in payload.ids:
        clean_id = file_id.strip()
        
        # Detect type
        url_type = detect_url_type(clean_id)
        
        if url_type == 'unknown':
            # Check in default locations
            result = await check_id_in_default_locations(
                clean_id,
                github_repo=payload.github_repo,
                drive_folder=payload.drive_folder
            )
            results.append(result)
        elif url_type == 'github':
            # Specific GitHub URL
            github_info = extract_github_info(clean_id)
            if github_info:
                result = check_github_path(
                    github_info['owner'],
                    github_info['repo'],
                    github_info['path'],
                    github_info['branch']
                )
                results.append(result)
        elif url_type == 'google_drive':
            # Specific Drive URL
            extracted_id = extract_drive_id(clean_id)
            if GOOGLE_DRIVE_AVAILABLE:
                try:
                    service = get_drive_service()
                    result = get_file_metadata(service, extracted_id)
                    results.append(result)
                except Exception as e:
                    results.append(CheckIDResponse(
                        exists=False,
                        access="error",
                        source="google_drive",
                        error=str(e)
                    ))
            else:
                results.append(CheckIDResponse(
                    exists=False,
                    access="error",
                    source="google_drive",
                    error="Google Drive not available"
                ))
    
    return results

@app.post("/api/file-tree")
@limiter.limit("10/minute")
async def get_file_tree(request: Request, payload: CheckIDRequest):
    """
    Get file tree structure for a GitHub repo or Drive folder.
    
    Supports:
    - GitHub repository URLs (shows folder structure)
    - Google Drive folder IDs (shows nested files)
    """
    logger.info(f"Getting file tree for: {payload.id}")
    
    url_type = detect_url_type(payload.id)
    
    # GitHub tree
    if url_type == 'github':
        github_info = extract_github_info(payload.id)
        if github_info:
            try:
                # Get repository tree from GitHub API
                url = f"https://api.github.com/repos/{github_info['owner']}/{github_info['repo']}/git/trees/{github_info['branch']}?recursive=1"
                response = requests.get(url, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    # Filter to only the requested path
                    path_prefix = github_info['path']
                    filtered_tree = []
                    
                    for item in data.get('tree', []):
                        # Use GitHub's media download URL for files (handles LFS properly)
                        if item['type'] == 'blob':  # file
                            # Use GitHub's download endpoint which handles LFS files correctly
                            download_url = f"https://github.com/{github_info['owner']}/{github_info['repo']}/raw/{github_info['branch']}/{item['path']}"
                        else:  # tree (folder)
                            download_url = f"https://github.com/{github_info['owner']}/{github_info['repo']}/tree/{github_info['branch']}/{item['path']}"
                        
                        if path_prefix and item['path'].startswith(path_prefix):
                            filtered_tree.append({
                                "path": item['path'],
                                "type": item['type'],
                                "url": download_url
                            })
                        elif not path_prefix:
                            filtered_tree.append({
                                "path": item['path'],
                                "type": item['type'],
                                "url": download_url
                            })
                    
                    return {
                        "success": True,
                        "source": "github",
                        "repo": f"{github_info['owner']}/{github_info['repo']}",
                        "tree": filtered_tree[:100]  # Limit to 100 items
                    }
                else:
                    raise HTTPException(status_code=404, detail="GitHub repository not found")
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Error fetching GitHub tree: {str(e)}")
    
    # Default GitHub repo tree (when just ID is provided)
    elif url_type == 'unknown':
        # Show tree from default repo for this path
        try:
            url = f"https://api.github.com/repos/{DEFAULT_GITHUB_REPO['owner']}/{DEFAULT_GITHUB_REPO['repo']}/contents/{payload.id}?ref={DEFAULT_GITHUB_REPO['branch']}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                tree = []
                
                if isinstance(data, list):
                    for item in data:
                        # Use GitHub's /raw/ URL format for files (handles LFS properly)
                        if item['type'] == 'file':
                            # Construct URL using /raw/ path which handles LFS files correctly
                            download_url = f"https://github.com/{DEFAULT_GITHUB_REPO['owner']}/{DEFAULT_GITHUB_REPO['repo']}/raw/{DEFAULT_GITHUB_REPO['branch']}/{item['path']}"
                        else:
                            download_url = item['html_url']
                        
                        tree.append({
                            "name": item['name'],
                            "path": item['path'],
                            "type": item['type'],
                            "url": download_url
                        })
                
                return {
                    "success": True,
                    "source": "github",
                    "repo": f"{DEFAULT_GITHUB_REPO['owner']}/{DEFAULT_GITHUB_REPO['repo']}",
                    "tree": tree
                }
            else:
                raise HTTPException(status_code=404, detail="Path not found in default GitHub repo")
        except Exception as e:
            # Fall back to Drive if GitHub fails
            pass
    
    # Google Drive tree
    if GOOGLE_DRIVE_AVAILABLE:
        folder_id = extract_drive_id(payload.id)
        
        try:
            service = get_drive_service()
            tree = get_folder_contents(service, folder_id, max_depth=2)
            
            if tree:
                return {
                    "success": True,
                    "source": "google_drive",
                    "tree": tree
                }
            else:
                raise HTTPException(status_code=404, detail="Folder not found or not accessible")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error getting Drive tree: {str(e)}")
    
    raise HTTPException(status_code=400, detail="Unable to fetch file tree")

@app.get("/api/download")
@limiter.limit("10/minute")
async def download_file(request: Request, url: str):
    """
    Proxy download endpoint to force file downloads (handles cross-origin issues)
    """
    try:
        # Fetch the file from GitHub (follow redirects for LFS)
        response = requests.get(url, stream=True, timeout=30, allow_redirects=True)
        
        if response.status_code == 200:
            # Extract filename from URL
            filename = url.split('/')[-1]
            
            # Get content type from response or default to octet-stream
            content_type = response.headers.get('content-type', 'application/octet-stream')
            
            # Return the file with proper headers to force download
            # Don't set Content-Length as it may differ after LFS redirects
            return StreamingResponse(
                response.iter_content(chunk_size=8192),
                media_type=content_type,
                headers={
                    "Content-Disposition": f"attachment; filename={filename}"
                }
            )
        else:
            raise HTTPException(status_code=404, detail="File not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading file: {str(e)}")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

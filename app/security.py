from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from typing import Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Key header
auth_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Get valid API keys from environment
VALID_API_KEYS = set(
    key.strip() for key in os.getenv("API_KEYS", "").split(",") if key.strip()
)

async def get_api_key(api_key: Optional[str] = Security(auth_header)) -> str:
    """
    Validate the API key from the request header.
    
    Args:
        api_key: The API key from the request header
        
    Returns:
        The validated API key
        
    Raises:
        HTTPException: If the API key is invalid or missing
    """
    if not VALID_API_KEYS:
        # If no API keys are configured, allow all requests (for development)
        return ""
        
    if not api_key or api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API Key",
        )
    return api_key

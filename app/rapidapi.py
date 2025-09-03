"""
RapidAPI middleware and configuration for the Keyword Rank Checker API.
This module handles RapidAPI-specific headers and authentication.
"""
from fastapi import Request, HTTPException, status
from fastapi.middleware.base import BaseHTTPMiddleware
from typing import Optional, Dict, Any
import os

class RapidAPIMiddleware(BaseHTTPMiddleware):
    """
    Middleware to handle RapidAPI-specific headers and authentication.
    """
    def __init__(self, app, api_key_header: str = "X-RapidAPI-Key"):
        super().__init__(app)
        self.api_key_header = api_key_header
        self.rapidapi_proxy_secret = os.getenv("RAPIDAPI_PROXY_SECRET")
        self.rapidapi_user = os.getenv("RAPIDAPI_USER")
    
    async def dispatch(self, request: Request, call_next):
        # Skip middleware for docs and openapi.json
        if request.url.path in ["/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)
        
        # Check for RapidAPI headers
        rapidapi_proxy_secret = request.headers.get("X-RapidAPI-Proxy-Secret")
        rapidapi_user = request.headers.get("X-RapidAPI-User")
        
        # If this is a request through RapidAPI
        if rapidapi_proxy_secret and rapidapi_user:
            # Validate the proxy secret if configured
            if self.rapidapi_proxy_secret and rapidapi_proxy_secret != self.rapidapi_proxy_secret:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid RapidAPI proxy secret"
                )
            
            # Set the user from RapidAPI headers
            request.state.rapidapi_user = rapidapi_user
            
            # If using RapidAPI's API key validation
            if self.api_key_header and self.api_key_header not in request.headers:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=f"Missing {self.api_key_header} header"
                )
        
        # Call the next middleware/route
        response = await call_next(request)
        
        # Add RapidAPI headers to the response
        response.headers["X-RapidAPI"] = "Keyword Rank Checker API"
        response.headers["X-RapidAPI-Version"] = "1.0.0"
        
        return response

def get_rapidapi_user(request: Request) -> Optional[str]:
    """
    Get the RapidAPI user from the request state.
    Returns None if the request is not from RapidAPI.
    """
    return getattr(request.state, "rapidapi_user", None)

from fastapi import FastAPI, HTTPException, Depends, Request, status, Security, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, Dict, Any, List
import os
import asyncio
from dotenv import load_dotenv
from fastapi.responses import JSONResponse
from fastapi import FastAPI, HTTPException
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded

# Import services and security
from app.services.google_search import google_search, GoogleSearchError
from app.security import get_api_key
from app.rapidapi import RapidAPIMiddleware, get_rapidapi_user

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Keyword Rank Checker API",
    description="API to check website ranking on Google search results",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    servers=[
        {"url": "https://keyword-rank-checker.p.rapidapi.com", "description": "RapidAPI Production"},
        {"url": "http://localhost:8000", "description": "Local Development"}
    ]
)

# Rate limiting - more permissive for RapidAPI
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add middlewares
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(RapidAPIMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request models
class RankCheckRequest(BaseModel):
    keyword: str = Field(..., min_length=2, max_length=100, description="Search keyword to check ranking for")
    website: str = Field(..., min_length=4, description="Website URL to check ranking for")
    country: Optional[str] = Field("us", min_length=2, max_length=2, description="Country code (e.g., 'us', 'uk')")
    language: Optional[str] = Field("en", min_length=2, max_length=5, description="Language code (e.g., 'en', 'es')")

# Response model
class RankCheckResponse(BaseModel):
    keyword: str
    website: str
    position: int
    status: str

# Health check endpoint
@app.get("/")
async def root():
    return {"message": "Keyword Rank Checker API is running"}

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    pass

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    await google_search.close()

# Check ranking endpoint
@app.post(
    "/check-rank",
    response_model=RankCheckResponse,
    summary="Check website ranking for a keyword",
    description="""
    Check the ranking of a website for a given keyword on Google search results.
    
    - **keyword**: The search term to check
    - **website**: The website URL to find in search results
    - **country**: (Optional) Two-letter country code (default: "us")
    - **language**: (Optional) Language code (default: "en")
    
    Returns the position (1-10) if found on the first page, otherwise returns 0.
    """,
    response_description="Ranking information",
    dependencies=[Security(get_api_key)] if os.getenv("ENABLE_API_KEY_AUTH", "true").lower() == "true" else None,
    tags=["Ranking"]
)
@limiter.limit("60/minute")  # Higher rate limit for RapidAPI
async def check_rank(
    request: Request,  # This is required by the rate limiter
    rank_request: RankCheckRequest,
):
    """
    Check the ranking of a website for a given keyword on Google search results.
    Returns the position (1-10) if found on the first page, otherwise returns 0.
    """
    try:
        # Clean and validate input
        website = rank_request.website.strip()
        if not (website.startswith('http://') or website.startswith('https://')):
            website = f'https://{website}'
        
        # Get ranking
        position = await google_search.get_ranking(
            keyword=rank_request.keyword,
            website=website,
            country=rank_request.country.lower(),
            language=rank_request.language.lower()
        )
        
        return {
            "keyword": rank_request.keyword,
            "website": rank_request.website,
            "position": position,
            "status": "success"
        }
        
    except GoogleSearchError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Search service error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )

# Error handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

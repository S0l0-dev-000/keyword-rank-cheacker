#!/usr/bin/env python3
"""
Run the Keyword Rank Checker API server.

This script starts the FastAPI server with Uvicorn, with proper logging configuration.
"""
import os
import uvicorn
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)

# Suppress noisy loggers
for logger_name in [
    "uvicorn.error",
    "uvicorn.access",
    "httpcore.http11",
    "httpx",
    "httpcore.connection"
]:
    logging.getLogger(logger_name).setLevel(logging.WARNING)

if __name__ == "__main__":
    # Configure Uvicorn
    config = uvicorn.Config(
        app="app.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("RELOAD", "true").lower() == "true",
        log_level=os.getenv("LOG_LEVEL", "info").lower(),
        workers=int(os.getenv("WORKERS", "1")),
    )
    
    # Create and run the server
    server = uvicorn.Server(config)
    server.run()

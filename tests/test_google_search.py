import pytest
import asyncio
from app.services.google_search import GoogleSearch, GoogleSearchError

@pytest.fixture
def google_search():
    gs = GoogleSearch()
    yield gs
    asyncio.run(gs.close())

@pytest.mark.asyncio
async def test_extract_domain(google_search):
    """Test domain extraction from URLs"""
    assert google_search._extract_domain("https://example.com/page") == "example.com"
    assert google_search._extract_domain("http://www.example.com/page") == "example.com"
    assert google_search._extract_domain("https://sub.example.com/page") == "sub.example.com"

@pytest.mark.asyncio
async def test_get_ranking(google_search):
    """Test getting ranking for a known website and keyword"""
    # Test with a popular website and keyword
    position = await google_search.get_ranking(
        keyword="python programming",
        website="python.org",
        country="us",
        language="en"
    )
    
    # We can't predict the exact position, but it should be between 0 and 10
    assert isinstance(position, int)
    assert 0 <= position <= 10

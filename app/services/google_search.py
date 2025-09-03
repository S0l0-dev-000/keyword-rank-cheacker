from typing import List, Optional
from urllib.parse import urlparse
import asyncio
from requests_html import AsyncHTMLSession
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GoogleSearchError(Exception):
    """Custom exception for Google search related errors"""
    pass

class GoogleSearch:
    def __init__(self):
        self.session = AsyncHTMLSession()
        self.base_url = "https://www.google.com/search"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
        }

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        parsed_uri = urlparse(url)
        domain = f"{parsed_uri.netloc}"
        return domain.replace('www.', '').lower()

    async def _get_search_results(self, keyword: str, country: str = 'us', language: str = 'en') -> List[str]:
        """Get search results from Google"""
        try:
            params = {
                'q': keyword,
                'hl': language,
                'gl': country,
                'num': 10  # Get top 10 results (first page)
            }
            
            logger.info(f"Searching Google for: {keyword}")
            
            resp = await self.session.get(
                self.base_url,
                headers=self.headers,
                params=params,
                timeout=10
            )
            
            # Wait for JavaScript to execute (if needed)
            await resp.html.arender(timeout=20, sleep=2)
            
            # Extract all search result links
            results = []
            for link in resp.html.find('div.g'):
                try:
                    url = link.find('a', first=True).attrs.get('href', '')
                    if url.startswith('http') and 'google.com' not in url:
                        results.append(url)
                except Exception as e:
                    logger.warning(f"Error processing search result: {e}")
                    continue
                    
            return results
            
        except asyncio.TimeoutError:
            logger.error("Google search request timed out")
            raise GoogleSearchError("Request to Google timed out")
            
        except Exception as e:
            logger.error(f"Error during Google search: {str(e)}")
            raise GoogleSearchError(f"Failed to perform search: {str(e)}")

    async def get_ranking(self, keyword: str, website: str, country: str = 'us', language: str = 'en') -> int:
        """
        Get the ranking position of a website for a given keyword
        
        Args:
            keyword: Search term
            website: Website URL to check ranking for
            country: Country code (default: 'us')
            language: Language code (default: 'en')
            
        Returns:
            int: Position (1-10) if found, 0 if not on first page
        """
        try:
            target_domain = self._extract_domain(website)
            results = await self._get_search_results(keyword, country, language)
            
            logger.info(f"Found {len(results)} search results for '{keyword}'")
            
            # Check each result for the target domain
            for position, url in enumerate(results, 1):
                result_domain = self._extract_domain(url)
                if result_domain == target_domain:
                    logger.info(f"Found {website} at position {position} for keyword '{keyword}'")
                    return position
            
            logger.info(f"{website} not found in top 10 results for '{keyword}'")
            return 0
            
        except Exception as e:
            logger.error(f"Error getting ranking: {str(e)}")
            raise

    async def close(self):
        """Close the session"""
        await self.session.close()

# Singleton instance
google_search = GoogleSearch()

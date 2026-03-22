import requests
import urllib.parse
from typing import List, Dict
import time
from .exchange_scraper import ExchangeScraper

class NSEAnnouncementScraper(ExchangeScraper):
    """Scraper for NSE India Corporate Announcements."""
    
    def __init__(self):
        self.base_url = "https://www.nseindia.com"
        self.api_url = "https://www.nseindia.com/api/corporate-announcements"
        self.session = requests.Session()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": "https://www.nseindia.com/companies-listing/corporate-filings-announcements"
        }
        self.session.headers.update(self.headers)
        self._initialize_session()

    def _initialize_session(self):
        """Initializes the session by visiting the homepage to get the required cookies."""
        try:
            # The NSE API requires cookies obtained from visiting the main site first
            self.session.get(self.base_url, timeout=10)
        except Exception as e:
            print(f"Warning: Failed to initialize NSE session: {e}")

    def fetch_announcements(self, symbol: str, from_date: str, to_date: str) -> List[Dict]:
        """
        Fetches announcements for a given symbol.
        Note: NSE API requires dates in format 'DD-MM-YYYY'
        """
        if symbol:
            symbol = urllib.parse.quote(symbol.upper())
            
        params = {
            "index": "equities",
            "symbol": symbol,
            "from_date": from_date,
            "to_date": to_date
        }
        
        try:
            response = self.session.get(self.api_url, params=params, timeout=15)
            
            if response.status_code == 401:
                # Cookie might have expired, re-initialize and retry once
                self._initialize_session()
                response = self.session.get(self.api_url, params=params, timeout=15)
                
            response.raise_for_status()
            data = response.json()
            
            # Extract standard fields
            announcements = []
            for item in data:
                attachment_url = item.get("attchmntFile")
                
                parsed_item = {
                    "symbol": item.get("symbol"),
                    "exchange": "NSE",
                    "date": item.get("an_dt"),  # '24-Jan-2024 16:30:00' format
                    "title": item.get("desc"),
                    "description": item.get("attchmntText"),
                    "attachment_url": attachment_url,
                    "raw_data": item  # Keep raw data for further processing if needed
                }
                announcements.append(parsed_item)
                
            return announcements
            
        except requests.exceptions.HTTPError as e:
            print(f"HTTP Error fetching NSE announcements for {symbol}: {e}")
            return []
        except Exception as e:
            print(f"Error fetching NSE announcements for {symbol}: {e}")
            return []

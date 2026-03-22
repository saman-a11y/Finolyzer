from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime

class ExchangeScraper(ABC):
    """Abstract base class for exchange-specific scrapers."""
    
    @abstractmethod
    def fetch_announcements(self, symbol: str, from_date: str, to_date: str) -> List[Dict]:
        """
        Fetch corporate announcements for a given symbol within a date range.
        
        Args:
            symbol: The stock symbol (e.g., 'RELIANCE')
            from_date: Start date in 'DD-MM-YYYY' format
            to_date: End date in 'DD-MM-YYYY' format
            
        Returns:
            A list of dictionaries representing the announcements.
            Each dictionary should include keys like 'symbol', 'date', 'title', 'description', 'attachment_url'.
        """
        pass

from datetime import datetime
from dateutil import parser
from typing import Optional

def parse_exchange_date(date_str: str) -> Optional[datetime]:
    """
    Safely parses an exchange date string into a datetime object.
    
    NSE API dates format is typically '24-Jan-2024 16:30:00'
    or standard strings. We use dateutil parser for robustness.
    """
    if not date_str:
        return None
        
    try:
        return parser.parse(date_str)
    except Exception:
        pass
        
    return None

def format_date_for_nse(dt: datetime) -> str:
    """
    Formats a datetime object to the format required by NSE API 'DD-MM-YYYY'.
    """
    return dt.strftime("%d-%m-%Y")

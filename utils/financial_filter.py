import re
from typing import List, Dict

# Financial keywords that indicate a document is relevant
FINANCIAL_KEYWORDS = [
    r"financial results?",
    r"quarterly results?",
    r"earnings call",
    r"investor presentation",
    r"transcript",
    r"board meeting",
    r"analyst meet",
    r"earnings presentation",
    r"financial statements?"
]

def is_financial_announcement(announcement: Dict) -> bool:
    """
    Determines if an announcement is related to financial performance,
    results, presentations, or transcripts.
    
    Args:
        announcement: Dictionary containing 'title' and 'description'
        
    Returns:
        True if financial, False otherwise.
    """
    title = announcement.get('title') or ''
    desc = announcement.get('description') or ''
    text_to_search = (title + " " + desc).lower()
    
    for keyword in FINANCIAL_KEYWORDS:
        if re.search(keyword, text_to_search, re.IGNORECASE):
            return True
            
    return False

def filter_financial_announcements(announcements: List[Dict]) -> List[Dict]:
    """
    Filters a list of announcements, keeping only those that are financially relevant
    and have a PDF attachment.
    """
    return [
        ann
        for ann in announcements
        if is_financial_announcement(ann) and ann.get("attachment_url")
    ]

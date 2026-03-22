import re
from typing import Dict

def classify_announcement(title: str, description: str, pdf_text: str = "") -> str:
    """
    Classify into:
    - quarterly_results
    - quarterly_transcripts
    - investor_presentations
    - earnings_call_recordings
    - board_meetings
    - other_financials
    """
    full_text = f"{title} {description} {pdf_text}".lower()
    
    # 1. Quarterly Transcripts (Transcripts usually have "transcript" strongly)
    if re.search(r'transcript|call transcript|earnings transcript', full_text):
        return "quarterly_transcripts"
        
    # 2. Earnings Call Recordings (Audio link or recording phrase)
    if re.search(r'audio recording|audio link|weblink.+audio', full_text):
         return "earnings_call_recordings"
         
    # 3. Investor Presentations
    if re.search(r'investor presentation|earnings presentation|corporate presentation', full_text):
         return "investor_presentations"
         
    # 4. Quarterly Results / Financial Results
    if re.search(r'financial result|quarterly result|half yearly result|annual result', full_text) or \
       re.search(r'unaudited financial results|audited financial results', full_text):
         return "quarterly_results"
         
    # 5. Board Meetings
    if re.search(r'board meeting|meeting of the board', full_text):
         return "board_meetings"
         
    # Fallback
    return "other_financials"

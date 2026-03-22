import re
from datetime import datetime
from typing import Optional, Tuple

class QuarterReader:
    """
    Core Engine for detecting the Financial Year and Quarter.
    Indian FY starts April 1st and ends March 31st of the next year.
    E.g. FY2026 is April 2025 to March 2026.
    Months mapping to Quarters:
    Apr-Jun: Q1
    Jul-Sep: Q2
    Oct-Dec: Q3
    Jan-Mar: Q4
    """

    @staticmethod
    def _normalize_year(year_str: str) -> str:
        """Converts '25' to '2025' or keeps '2025'."""
        if len(year_str) == 2:
            return f"20{year_str}"
        return year_str

    @classmethod
    def process(cls, text: str, filename: str, announcement_date_str: str) -> str:
        """
        Executes the 6 priority rules. Returns folded string e.g. 'FY2026_Q3'.
        1. FY Range
        2. Period Ended
        3. Quarter Phrase
        4. Filename
        5. Setup window inference
        6. Fallback
        """
        text_lower = text.lower()
        filename_lower = filename.lower()
        
        # Priority 1: FY Range Detection + Quarter Phrase
        # Look for things like "Q3 FY25-26", "Q3 FY2025-26", "third quarter FY25-26"
        range_match = cls._check_fy_range(text_lower)
        if range_match:
            return range_match
            
        # Priority 2: Period Ended Detection
        # e.g., "quarter ended december 31, 2025"
        period_match = cls._check_period_ended(text_lower)
        if period_match:
            return period_match
            
        # Priority 3: Quarter Phrase Detection
        # e.g. "q3 fy26" or "third quarter fy2026"
        phrase_match = cls._check_quarter_phrase(text_lower)
        if phrase_match:
            return phrase_match
            
        # Priority 4: Filename Detection
        fname_match = cls._check_quarter_phrase(filename_lower)
        if fname_match:
            return fname_match
            
        # Priority 5 & 6: Announcement Window Inference / Fallback
        return cls._infer_from_date(announcement_date_str)

    @classmethod
    def _check_fy_range(cls, text: str) -> Optional[str]:
        # matching "q3 fy 25-26", "q3 fy2025-26", "q3 2025-26"
        q_pattern = r'(q[1-4]|first quarter|second quarter|third quarter|fourth quarter)'
        yr_pattern = r'(?:fy\s*)?(\d{2,4})\s*-\s*(\d{2,4})'
        
        # Find all matches
        for match in re.finditer(f'{q_pattern}.{{0,20}}{yr_pattern}', text):
            q_str = match.group(1)
            # The ending year defines the FY
            end_yr = match.group(3)
            
            q_num = cls._parse_q(q_str)
            fy = cls._normalize_year(end_yr)
            return f"FY{fy}_Q{q_num}"
            
        return None

    @classmethod
    def _check_period_ended(cls, text: str) -> Optional[str]:
        # "quarter ended december 31, 2025" or "period ended 31st dec 2025"
        pattern = r'(?:quarter|period|nine months|half year)\s*(?:ended|ending).{0,15}(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s*\d{1,2}.{0,5}(\d{4}|\d{2})'
        match = re.search(pattern, text)
        if match:
            month_str = match.group(1)
            year_str = match.group(2)
            
            year_num = int(cls._normalize_year(year_str))
            
            # Map month to quarter based on standard FY (Apr to Mar)
            if month_str.startswith('jun'):
                q = 1
                fy = year_num + 1 if year_num >= 2000 else year_num  # Technically FY starts in same year, but ends next year. If Jun 2025, it's FY2026.
            elif month_str.startswith('sep'):
                q = 2
                fy = year_num + 1
            elif month_str.startswith('dec'):
                q = 3
                fy = year_num + 1
            elif month_str.startswith('mar'):
                q = 4
                fy = year_num
            else:
                return None
                
            return f"FY{fy}_Q{q}"
        return None

    @classmethod
    def _check_quarter_phrase(cls, text: str) -> Optional[str]:
        # "q3 fy26", "q3 fy 2026"
        q_pattern = r'(q[1-4]|first quarter|second quarter|third quarter|fourth quarter)'
        yr_pattern = r'(?:fy|financial year)\s*(\d{2,4})'
        
        match = re.search(f'{q_pattern}.{{0,10}}{yr_pattern}', text)
        if match:
             q_num = cls._parse_q(match.group(1))
             fy = cls._normalize_year(match.group(2))
             return f"FY{fy}_Q{q_num}"
             
        # Reverse order: "fy26 q3"
        match = re.search(f'{yr_pattern}.{{0,10}}{q_pattern}', text)
        if match:
             fy = cls._normalize_year(match.group(1))
             q_num = cls._parse_q(match.group(2))
             return f"FY{fy}_Q{q_num}"
             
        return None

    @classmethod
    def _parse_q(cls, q_str: str) -> int:
        """Helper to parse 'q3' or 'third quarter' to 3"""
        if '1' in q_str or 'first' in q_str: return 1
        if '2' in q_str or 'second' in q_str: return 2
        if '3' in q_str or 'third' in q_str: return 3
        if '4' in q_str or 'fourth' in q_str: return 4
        return 0

    @classmethod
    def _infer_from_date(cls, announcement_date_str: str) -> str:
        """
        Jan-Feb -> Q3 (for previous year e.g. Jan 2026 -> FY2026_Q3)
        Apr-May -> Q4 (e.g. Apr 2026 -> FY2026_Q4)
        Jul-Aug -> Q1 (e.g. Jul 2026 -> FY2027_Q1)
        Oct-Nov -> Q2 (e.g. Oct 2026 -> FY2027_Q2)
        """
        try:
            # Assuming format '24-Jan-2024 16:30:00' or similar
            from utils.date_filter import parse_exchange_date
            dt = parse_exchange_date(announcement_date_str)
            if not dt:
                return "FY_UNKNOWN_Q_UNKNOWN"
                
            month = dt.month
            year = dt.year
            
            if month in [1, 2, 3]:
                # Declaring results for Oct-Dec of previous calendar year
                # So Jan-Feb 2026 is declaring Q3 of FY2026 (Apr 2025 - Mar 2026)
                return f"FY{year}_Q3"
            elif month in [4, 5, 6]:
                # Declaring results for Jan-Mar
                # Apr-May 2026 is declaring Q4 of FY2026
                return f"FY{year}_Q4"
            elif month in [7, 8, 9]:
                # Declaring results for Apr-Jun
                # Jul-Aug 2026 is declaring Q1 of FY2027
                return f"FY{year+1}_Q1"
            else:
                # Declaring results for Jul-Sep
                # Oct-Nov 2026 is declaring Q2 of FY2027
                return f"FY{year+1}_Q2"
                
        except Exception:
            return "FY_UNKNOWN_Q_UNKNOWN"
